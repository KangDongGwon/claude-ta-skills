# -*- coding: utf-8 -*-
"""
answer_html.py — 정답·풀이 전용 HTML (채점 대시보드와 같은 양식, 나란히 대조용).
과제별 탭: 풀이강의 링크 + 정답표(rubric md→html) + 정답코드. 출력: 정답풀이_모음.html
CONFIG의 ANSWER_MAP 수정 후: python answer_html.py
"""
import os, re, io, sys, html, json
from urllib.parse import quote
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── CONFIG ──
ROOT = os.path.dirname(os.path.abspath(__file__))   # 보통 '과제 채점' 폴더로 교체
COURSE_TITLE = "정답·풀이 모음"
# 과제 → {rubric: md경로, code: [코드경로...], lecture: 풀이강의 html경로}
ANSWER_MAP = {
    'HW2': {'rubric': 'HW2_정답표_rubric.md', 'code': ['.../HW2_Prob4_solution.py'], 'lecture': '.../HW2_solution_lecture.html'},
    # ... 과제별로 채움
}
# ────────────

def file_url(p): return 'file:///' + quote(p.replace('\\', '/'), safe='/:')

def read_text(path):
    if not path or not os.path.exists(path): return None
    raw = open(path, 'rb').read()
    for enc in ('utf-8', 'cp949', 'latin-1'):
        try: return raw.decode(enc)
        except Exception: pass
    return None

def ipynb_code(raw):
    try: nb = json.loads(raw)
    except Exception: return raw
    out = []
    for c in nb.get('cells', []):
        src = ''.join(c.get('source', []))
        if c.get('cell_type') == 'code' and src.strip():
            out.append(src)
        elif c.get('cell_type') == 'markdown' and src.strip():
            out.append('# ===== ' + src.strip().split('\n')[0][:80] + ' =====')
    return '\n\n'.join(out)

def md_to_html(md):
    """경량 markdown → html (헤더·볼드·코드·표·리스트·코드펜스)."""
    lines = md.split('\n'); out = []; i = 0
    def inline(s):
        s = html.escape(s)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
        return s
    while i < len(lines):
        ln = lines[i]
        if re.match(r'^\s*```', ln):
            i += 1; buf = []
            while i < len(lines) and not re.match(r'^\s*```', lines[i]): buf.append(lines[i]); i += 1
            out.append('<pre class="code">' + html.escape('\n'.join(buf)) + '</pre>'); i += 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)', ln)
        if m: out.append(f'<h{len(m.group(1))+1}>{inline(m.group(2))}</h{len(m.group(1))+1}>'); i += 1; continue
        if ln.strip().startswith('|') and '|' in ln:   # 표
            tbl = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                tbl.append(lines[i]); i += 1
            rows = [r.strip().strip('|').split('|') for r in tbl if not re.match(r'^\s*\|[\s:|-]+\|\s*$', r)]
            if rows:
                th = ''.join(f'<th>{inline(c.strip())}</th>' for c in rows[0])
                tr = ''.join('<tr>' + ''.join(f'<td>{inline(c.strip())}</td>' for c in r) + '</tr>' for r in rows[1:])
                out.append(f'<table class="md"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>')
            continue
        if re.match(r'^\s*[-*]\s+', ln):
            items = []
            while i < len(lines) and re.match(r'^\s*[-*]\s+', lines[i]):
                items.append('<li>' + inline(re.sub(r'^\s*[-*]\s+', '', lines[i])) + '</li>'); i += 1
            out.append('<ul>' + ''.join(items) + '</ul>'); continue
        if ln.strip(): out.append('<p>' + inline(ln) + '</p>')
        i += 1
    return '\n'.join(out)

ASSIGN = list(ANSWER_MAP.keys())
tabs = ''.join(f'<button class="tab" onclick="showTab(\'{a}\')" id="tab-{a}">{a}</button>' for a in ASSIGN)
sections = ''
for a in ASSIGN:
    cfg = ANSWER_MAP[a]
    body = ''
    if cfg.get('lecture') and os.path.exists(cfg['lecture']):
        body += f'<p class="lec">🎓 <a href="{file_url(cfg["lecture"])}" target="_blank">풀이강의 HTML 열기</a></p>'
    rub = read_text(os.path.join(ROOT, cfg['rubric'])) if cfg.get('rubric') else None
    if rub: body += '<div class="rubric">' + md_to_html(rub) + '</div>'
    for cp in cfg.get('code', []):
        raw = read_text(cp)
        if raw is None: continue
        code = ipynb_code(raw) if cp.lower().endswith('.ipynb') else raw
        body += f'<h3>💻 정답코드 · {html.escape(os.path.basename(cp))}</h3><pre class="code">{html.escape(code)}</pre>'
    sections += f'<div class="sec" id="sec-{a}">{body}</div>'

HTML = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{COURSE_TITLE}</title>
<link href="https://cdn.jsdelivr.net/gh/moonspam/NanumSquare@2.0/nanumsquare.css" rel="stylesheet"><style>
*{{box-sizing:border-box}} body{{font-family:'NanumSquare',sans-serif;font-weight:700;margin:0;background:#f4f5f7;color:#1a1a2e}}
header{{position:sticky;top:0;z-index:10;background:#143d2b;color:#fff;padding:14px 20px}}
header h1{{margin:0 0 8px;font-size:18px}} .tabs{{display:flex;gap:6px;flex-wrap:wrap}}
.tab{{font-family:inherit;font-weight:800;border:0;padding:7px 16px;border-radius:7px 7px 0 0;background:#2f5e47;color:#cfe9da;cursor:pointer;font-size:14px}}
.tab.active{{background:#fff;color:#143d2b}}
.sec{{display:none;padding:18px 26px 60px;max-width:1000px}} .sec.active{{display:block}}
.lec a{{color:#1b6b46;font-weight:800}} h2{{font-size:16px;border-bottom:2px solid #143d2b;padding-bottom:4px}}
h3{{font-size:14px;color:#2f5e47;margin-top:18px}} .rubric{{font-size:13px;line-height:1.7}}
.code{{background:#1e1e2e;color:#e0e0f0;padding:14px;border-radius:8px;font-size:12px;overflow-x:auto;white-space:pre;font-family:Consolas,monospace;font-weight:400}}
code{{background:#eef;padding:1px 4px;border-radius:3px;font-size:12px}}
table.md{{border-collapse:collapse;margin:8px 0;font-size:12px}} table.md th{{background:#2f5e47;color:#fff;padding:5px 8px}} table.md td{{border:1px solid #ddd;padding:4px 8px}}
ul{{font-size:13px}} p{{font-size:13px}}
</style></head><body>
<header><h1>📗 {COURSE_TITLE} <span style="font-size:12px;font-weight:400;color:#bcd">— 채점 대시보드와 나란히 대조</span></h1>
<div class="tabs">{tabs}</div></header>
{sections}
<script>
function showTab(a){{document.querySelectorAll('.sec').forEach(s=>s.classList.remove('active'));document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.getElementById('sec-'+a).classList.add('active');document.getElementById('tab-'+a).classList.add('active');}}
showTab('{ASSIGN[0] if ASSIGN else ""}');
</script></body></html>'''

out = os.path.join(ROOT, '정답풀이_모음.html')
open(out, 'w', encoding='utf-8').write(HTML)
print('WROTE', out, '| 과제', len(ASSIGN))
