# -*- coding: utf-8 -*-
"""
solution_pdf.py — 채점답안(Answer Key) HTML에서 선택 문항만 뽑아 인쇄용 PDF.
사용: python solution_pdf.py <answer_key.html> <문항번호,쉼표구분>   예) ... 2,3,5,8
의존: playwright(+chromium 설치), PyMuPDF(선택, 페이지 검증)

핵심 gotcha (이번 세션 실전):
  - Playwright file:// 내비게이션은 한글 경로/일부 응답에서 "Download is starting"으로 실패
    → page.set_content(html, wait_until='networkidle') 로 직접 주입.
  - MathJax 렌더 대기는 startup.state() 대신 wait_for_selector('mjx-container') + typesetPromise().
  - 문항 분할은 <!-- ===== 문제 N ===== --> 주석 기준 (없으면 <h2>문제 N 로 fallback).
"""
import sys, re, os
from playwright.sync_api import sync_playwright

PRINT_CSS = """
<style>
@page { size: A4; margin: 16mm 15mm; }
body { padding:0 !important; max-width:none !important; }
.qblk { break-inside: avoid; }
.qblk + .qblk { page-break-before: always; }
.ans, .rub { break-inside: avoid; }
.hdr { border-bottom:2px solid #16223b; margin-bottom:1.4rem; padding-bottom:.6rem; }
</style>"""

def extract(html, picks):
    style = re.search(r"<style>.*?</style>", html, re.S)
    style = style.group(0) if style else ""
    mj = re.search(r"(<script>\s*MathJax.*?</script>\s*<script src=.*?MathJax-script.*?</script>)", html, re.S)
    mj = mj.group(1) if mj else '<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>'
    font = '<link href="https://cdn.jsdelivr.net/gh/moonspam/NanumSquare@2.0/nanumsquare.css" rel="stylesheet">'
    # 문항 분할: 주석 우선, 없으면 <h2>문제 N
    blocks = re.split(r"<!--\s*=+\s*문제\s*(\d+)\s*=+\s*-->", html)
    sec = {}
    if len(blocks) > 1:
        for i in range(1, len(blocks)-1, 2):
            body = re.split(r"<!--\s*=+\s*(?:채점 총괄|문제)", blocks[i+1])[0]
            sec[int(blocks[i])] = body.strip()
    else:  # fallback: <h2>문제 N ...</h2> ~ 다음 <h2> 전까지
        parts = re.split(r"(<h2[^>]*>\s*문제\s*(\d+))", html)
        for i in range(1, len(parts)-1, 3):
            num = int(parts[i+1]); nxt = parts[i+2]
            body = parts[i] + re.split(r"<h2", nxt)[0]
            sec[num] = body
    picked = "\n".join(f'<section class="qblk">{sec[n]}</section>' for n in picks if n in sec)
    print("추출 문항:", [n for n in picks if n in sec], "/ 요청:", picks)
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
{font}{mj}{style}{PRINT_CSS}</head><body>
<div class="hdr"><h1>풀이 — 문제 {' · '.join(map(str,picks))}</h1></div>
{picked}</body></html>"""

def main(html_path, picks):
    html = open(html_path, encoding="utf-8").read()
    out_html = extract(html, picks)
    out_pdf = os.path.splitext(html_path)[0] + f"_풀이_{''.join(map(str,picks))}.pdf"
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.set_content(out_html, wait_until="networkidle", timeout=60000)
        try: pg.wait_for_selector("mjx-container", timeout=30000)
        except Exception: pass
        try: pg.evaluate("() => (window.MathJax && MathJax.typesetPromise) ? MathJax.typesetPromise() : null")
        except Exception: pass
        pg.wait_for_timeout(1500)
        pg.pdf(path=out_pdf, format="A4",
               margin={"top":"16mm","bottom":"16mm","left":"15mm","right":"15mm"}, print_background=True)
        b.close()
    print("저장:", out_pdf)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("사용: python solution_pdf.py <answer_key.html> <2,3,5,8>"); sys.exit(1)
    main(sys.argv[1], [int(x) for x in sys.argv[2].split(",")])
