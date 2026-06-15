# -*- coding: utf-8 -*-
"""
grading_dashboard.py — 채점 대조 대시보드: 학생행 + 원본 제출물 클릭링크 + 점수/채점근거.
과제별 탭, 가나다순, 코드(.ipynb/.py)는 읽기 쉬운 .txt 코드뷰 변환, 동명이인 학번끝3자리 매칭,
상태 색상(만점/감점/검토/표절/미제출), 체크박스 입력완료(localStorage). 출력: 채점입력_대시보드.html
※ 정답 HTML(answer_html.py)과 두 창 나란히 놓고 대조 채점하는 게 핵심.
CONFIG 수정 후: python grading_dashboard.py
"""
import os, csv, re, io, sys, html, json
from urllib.parse import quote
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── CONFIG ──
ROOT = os.path.dirname(os.path.abspath(__file__))   # 보통 '과제 채점' 폴더로 교체
COURSE_TITLE = "채점 입력 대시보드"
ASSIGN = ['HW2', 'HW3', 'HW6', 'HW7', 'HW9', 'Prj2', 'Prj3']
META = {'이름', '학번', 'raw', '지각(-20)', '최종', 'flags', '비고'}   # 나머지 = Q컬럼
SUBMISSION_SUBDIR = 'submissions'                    # 없으면 {과제}/ 평면 폴더
NAME_ALIASES = {}                                    # 예: {'이지원': ['Jiwon','Lee']}
DEFAULT_TAB = ASSIGN[0]
# ────────────

CODEVIEW = os.path.join(ROOT, '_codeview')
def file_url(path): return 'file:///' + quote(path.replace('\\', '/'), safe='/:')

def ipynb_to_txt(raw):
    try: nb = json.loads(raw)
    except Exception: return raw
    out = []
    for c in nb.get('cells', []):
        src = ''.join(c.get('source', []))
        if c.get('cell_type') == 'code':
            out.append('# ====== CODE ======\n' + src)
            for o in c.get('outputs', []):
                t = o.get('text') or (o.get('data', {}) or {}).get('text/plain')
                if t: out.append('# --- output ---\n' + (''.join(t) if isinstance(t, list) else str(t)))
                if (o.get('data', {}) or {}).get('image/png'): out.append('# [그래프 출력 — PDF에서 확인]')
        elif c.get('cell_type') == 'markdown' and src.strip():
            out.append('# ====== 설명(markdown) ======\n' + src)
    return '\n\n'.join(out)

def code_target(fn, full, a):
    low = fn.lower()
    if not (low.endswith('.ipynb') or low.endswith('.py')): return full
    d = os.path.join(CODEVIEW, a); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, fn + '.txt')
    try:
        raw = open(full, 'rb').read(); txt = None
        for enc in ('utf-8', 'cp949', 'latin-1'):
            try: txt = raw.decode(enc); break
            except: pass
        if txt is None: return full
        open(out, 'w', encoding='utf-8').write(ipynb_to_txt(txt) if low.endswith('.ipynb') else txt)
        return out
    except Exception: return full

def icon(fn):
    l = fn.lower()
    if l.endswith('.pdf'): return '📄'
    if l.endswith(('.png', '.jpg', '.jpeg')): return '🖼️'
    if l.endswith(('.ipynb', '.py')): return '💻'
    if l.endswith(('.xlsx', '.csv')): return '📊'
    if l.endswith('.zip'): return '🗜️'
    return '📎'

def scan_files(a):
    by_name = {}
    sub = os.path.join(ROOT, a, SUBMISSION_SUBDIR)
    if not os.path.isdir(sub): sub = os.path.join(ROOT, a)
    if os.path.isdir(sub):
        for f in os.listdir(sub):
            full = os.path.join(sub, f)
            if os.path.isdir(full): continue
            m = re.match(r'^([가-힣A-Za-z]+)(\d{6})_', f)
            nm, sid6 = (m.group(1), m.group(2)) if m else ((re.findall(r'[가-힣]{2,4}', f) or ['?'])[0], None)
            by_name.setdefault(nm, []).append((f, full, sid6))
    # 지각 폴더
    for d in (os.listdir(os.path.join(ROOT, a)) if os.path.isdir(os.path.join(ROOT, a)) else []):
        if '지각' not in d: continue
        for dp, _, files in os.walk(os.path.join(ROOT, a, d)):
            for f in files:
                nm = (re.findall(r'[가-힣]{2,4}', f) or ['지각'])[0]
                by_name.setdefault(nm, []).append((f, os.path.join(dp, f), 'LATE'))
    return by_name

def match_files(by_name, name, masked_sid, csv_names):
    tail = masked_sid[-3:] if masked_sid and masked_sid[-3:].isdigit() else None
    same = list(by_name.get(name, []))
    cnt = sum(1 for r in csv_names if r == name)   # 동명이인 수
    out = []
    for fn, full, sid in same:
        if cnt > 1 and tail and sid and sid != 'LATE' and sid[-3:] != tail: continue
        out.append((fn, full))
    for alias in NAME_ALIASES.get(name, []):
        for fn, full, sid in by_name.get(alias, []):
            if alias.lower() in fn.lower() or name in fn: out.append((fn, full))
    return out

def status_class(r):
    f = r.get('flags', ''); fin = r['최종']
    if fin == '미제출': return 'st-none'
    if 'PLAGIARISM' in f or '표절' in f: return 'st-plag'
    if 'manual_review' in f or '검증적발' in f or 'PNG' in f: return 'st-review'
    try:
        if float(fin) < 100: return 'st-ded'
    except Exception: pass
    return 'st-full'

def cell_links(ml):
    if not ml: return '<span class="nofile">— 파일없음/미제출</span>'
    return ' '.join(f'<a href="{file_url(full)}" target="_blank" title="{html.escape(fn)}">{icon(fn)}</a>' for fn, full in ml)

# ── 빌드 ──
data = {}; QC = {}; csv_names = []
for a in ASSIGN:
    rd = csv.DictReader(open(os.path.join(ROOT, f'{a}_final_grades.csv'), encoding='utf-8-sig'))
    rows = list(rd)
    QC[a] = [c for c in rd.fieldnames if c not in META]
    csv_names = [r['이름'] for r in rows]
    files = scan_files(a)
    enriched = []
    for r in rows:
        mf = [] if r['최종'] == '미제출' else match_files(files, r['이름'], r['학번'], csv_names)
        seen = set(); ml = []
        for fn, full in mf:
            if fn in seen: continue
            seen.add(fn); ml.append((fn, code_target(fn, full, a)))
        enriched.append((r, ml))
    data[a] = enriched

tabs = ''.join(f'<button class="tab" onclick="showTab(\'{a}\')" id="tab-{a}">{a}</button>' for a in ASSIGN)
sections = ''
for a in ASSIGN:
    head = ''.join(f'<th>{q}</th>' for q in QC[a])
    trs = ''
    for i, (r, ml) in enumerate(data[a], 1):
        qtds = ''.join(f'<td class="q">{r[q]}</td>' for q in QC[a])
        late = '🕒' if r.get('지각(-20)') == 'Y' else ''
        flag = html.escape(r.get('flags', ''))
        badge = f'<span class="flag">{flag}</span>' if flag else ''
        trs += (f'<tr class="{status_class(r)}"><td class="chk"><input type="checkbox" '
                f'data-key="{a}-{r["이름"]}-{r["학번"]}"></td><td class="idx">{i}</td>'
                f'<td class="nm">{html.escape(r["이름"])} {late}</td><td class="sid">{html.escape(r["학번"])}</td>'
                f'{qtds}<td class="fin">{r["최종"]}</td><td class="note">{badge}{html.escape(r.get("비고",""))}</td>'
                f'<td class="files">{cell_links(ml)}</td></tr>')
    sections += (f'<div class="sec" id="sec-{a}"><table><thead><tr><th>✓</th><th>#</th><th>이름</th>'
                 f'<th>학번</th>{head}<th>최종</th><th>채점 근거</th><th>제출물</th></tr></thead><tbody>{trs}</tbody></table></div>')

N = len(csv_names)
HTML = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{COURSE_TITLE}</title>
<link href="https://cdn.jsdelivr.net/gh/moonspam/NanumSquare@2.0/nanumsquare.css" rel="stylesheet"><style>
*{{box-sizing:border-box}} body{{font-family:'NanumSquare',sans-serif;font-weight:700;margin:0;background:#f4f5f7;color:#1a1a2e}}
header{{position:sticky;top:0;z-index:10;background:#1a2238;color:#fff;padding:14px 20px}}
header h1{{margin:0 0 8px;font-size:18px}} .tabs{{display:flex;gap:6px;flex-wrap:wrap}}
.tab{{font-family:inherit;font-weight:800;border:0;padding:7px 16px;border-radius:7px 7px 0 0;background:#39406b;color:#cdd3f0;cursor:pointer;font-size:14px}}
.tab.active{{background:#fff;color:#1a2238}}
.bar{{padding:8px 20px;background:#fff;border-bottom:1px solid #ddd;font-size:13px}}
.bar input[type=text]{{font-family:inherit;padding:5px 10px;border:1px solid #ccc;border-radius:6px;width:180px}}
.prog{{float:right;color:#555}} .sec{{display:none;padding:0 14px 60px}} .sec.active{{display:block}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:13px}}
th{{position:sticky;top:96px;background:#2b3a67;color:#fff;padding:8px 6px;font-size:12px;z-index:5}}
td{{padding:5px 6px;border-bottom:1px solid #eee;vertical-align:middle}}
td.q{{text-align:center;color:#555;width:46px}} td.fin{{text-align:center;font-weight:800;font-size:16px;width:54px}}
td.idx{{color:#aaa;width:28px;text-align:center}} td.chk{{width:26px;text-align:center}}
td.nm{{font-weight:800;white-space:nowrap}} td.sid{{color:#888;font-size:11px;white-space:nowrap;font-weight:400}}
td.note{{font-size:12px;color:#444;font-weight:400;max-width:430px}} td.files{{white-space:nowrap;font-size:17px}}
td.files a{{text-decoration:none;margin-right:3px}}
.flag{{display:inline-block;background:#ffe0e0;color:#b00;font-size:10px;padding:1px 5px;border-radius:4px;margin-right:5px;font-weight:800}}
.nofile{{color:#bbb;font-size:11px;font-weight:400}}
tr.st-full td.fin{{color:#1a7a3a}} tr.st-ded td.fin{{color:#c47f00}} tr.st-ded{{background:#fffdf3}}
tr.st-review{{background:#fff4f4}} tr.st-review td.fin{{color:#cc5500}}
tr.st-plag{{background:#ffecec}} tr.st-plag td.fin{{color:#c00}} tr.st-plag .flag{{background:#c00;color:#fff}}
tr.st-none{{background:#f3f3f3;color:#999}} tr.st-none td.fin{{color:#999}}
tr.done{{opacity:.4}} tr.done td.nm{{text-decoration:line-through}}
.legend span{{display:inline-block;margin-right:12px;padding:1px 7px;border-radius:4px;font-size:11px;font-weight:400}}
</style></head><body>
<header><h1>📋 {COURSE_TITLE} <span style="font-size:12px;font-weight:400;color:#9aa">— {N}명, 가나다순. 제출물 클릭→새창 / ✓=입력완료(자동저장)</span></h1>
<div class="tabs">{tabs}</div></header>
<div class="bar"><input type="text" id="q" placeholder="이름 검색…" onkeyup="filt()">
<span class="legend"><span style="background:#eafbee">만점</span><span style="background:#fffdf3">감점</span><span style="background:#fff4f4">검토</span><span style="background:#ffecec">표절</span><span style="background:#f3f3f3">미제출</span></span>
<span class="prog" id="prog"></span></div>
{sections}
<script>
function showTab(a){{document.querySelectorAll('.sec').forEach(s=>s.classList.remove('active'));document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.getElementById('sec-'+a).classList.add('active');document.getElementById('tab-'+a).classList.add('active');filt();prog();}}
function filt(){{var q=document.getElementById('q').value.trim();document.querySelectorAll('.sec.active tbody tr').forEach(function(tr){{tr.style.display=(!q||tr.querySelector('.nm').textContent.includes(q))?'':'none';}});}}
function prog(){{var sec=document.querySelector('.sec.active');if(!sec)return;var t=sec.querySelectorAll('tbody tr').length,d=sec.querySelectorAll('input:checked').length;document.getElementById('prog').textContent='입력 '+d+' / '+t;}}
document.querySelectorAll('input[type=checkbox]').forEach(function(c){{var k=c.dataset.key;if(localStorage.getItem('grade-'+k)=='1'){{c.checked=true;c.closest('tr').classList.add('done');}}c.addEventListener('change',function(){{localStorage.setItem('grade-'+k,c.checked?'1':'0');c.closest('tr').classList.toggle('done',c.checked);prog();}});}});
showTab('{DEFAULT_TAB}');
</script></body></html>'''

out = os.path.join(ROOT, '채점입력_대시보드.html')
open(out, 'w', encoding='utf-8').write(HTML)
for a in ASSIGN:
    nofile = [r['이름'] for r, ml in data[a] if not ml and r['최종'] != '미제출']
    print(f'{a}: 행 {len(data[a])} | 파일 매칭실패(제출했으나 링크없음): {nofile}')
print('WROTE', out)
