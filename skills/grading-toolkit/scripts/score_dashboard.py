# -*- coding: utf-8 -*-
"""
score_dashboard.py — 점수 → 인터랙티브 HTML 대시보드 (등급별 + 점수별 히스토그램).
입력: students JSON (final_merge.py 출력) [{n,s,r,...}]  또는  CSV.
상대평가(누적 % 컷) 기본. 막대 클릭 → 명단 패널. NanumSquare/네이비.

gotcha: 하이픈 id는 JS 전역 자동변수 안 됨 → getElementById 사용(아래 준수).
CONFIG 수정 후: python score_dashboard.py
"""
import json

# ── CONFIG ──
SRC_JSON = "final_scores.json"      # [{n,s,r}] (없으면 CSV 로더로 교체)
OUT = "성적_대시보드.html"
TITLE = "최종 점수 대시보드"
SUBTITLE = "막대 클릭 시 명단 · 상대평가"
SCHEME = [  # 상대평가 누적 % 상한. A이상 = A+ ~ A- 합 (예 40%)
    {"g":"A+","cum":10,"c":"a"}, {"g":"A0","cum":25,"c":"a"}, {"g":"A-","cum":40,"c":"a"},
    {"g":"B+","cum":55,"c":"b"}, {"g":"B0","cum":70,"c":"b"}, {"g":"B-","cum":82,"c":"b"},
    {"g":"C+","cum":92,"c":"c"}, {"g":"C0","cum":100,"c":"c"},
]
BIN_W = 5
# ────────────

students = json.load(open(SRC_JSON, encoding="utf-8"))
students.sort(key=lambda x: -x["s"])
for i, s in enumerate(students): s.setdefault("r", i+1)
DATA = json.dumps(students, ensure_ascii=False)
SCH = json.dumps(SCHEME, ensure_ascii=False)

HTML = r"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0"><title>__TITLE__</title>
<style>
@import url('https://cdn.jsdelivr.net/gh/moonspam/NanumSquare@2.0/nanumsquare.css');
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'NanumSquare',sans-serif;font-weight:700;background:#f4f6fa;color:#1c2536;padding:32px 20px}
.wrap{max-width:1320px;margin:0 auto}h1{font-weight:800;font-size:26px;color:#16223b;margin-bottom:4px}
.sub{font-size:13px;color:#6b7791;margin-bottom:22px}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:18px}
.stat{background:#fff;border:1px solid #e4e8f0;border-radius:12px;padding:12px 18px;flex:1;min-width:110px}
.stat .lab{font-size:12px;color:#8893a8}.stat .val{font-size:22px;font-weight:800;color:#1f3a6e}
.legend{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:16px}
.gchip{font-size:12px;padding:4px 10px;border-radius:7px;border:1px solid;background:#fff}
.g-a{color:#157347;border-color:#a9d7bf}.g-b{color:#1c52a8;border-color:#a9c2e8}.g-c{color:#b5651d;border-color:#e8cba9}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:20px}@media(max-width:980px){.charts{grid-template-columns:1fr}}
.chart-card{background:#fff;border:1px solid #e4e8f0;border-radius:16px;padding:24px 24px 16px}
.chart-card h3{font-size:16px;font-weight:800;color:#23314e;margin-bottom:2px}
.chart-card .cs{font-size:12px;color:#9aa4ba;margin-bottom:20px}
.chart{display:flex;align-items:flex-end;gap:8px;height:400px;border-bottom:2px solid #d3dae8}
.chart.score{gap:0}
.col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;cursor:pointer}
.bar{border-radius:7px 7px 0 0;transition:all .16s;min-height:3px}
.chart.grade .bar{width:72%}.chart.score .bar{width:82%;background:linear-gradient(180deg,#3f6bc4,#27498c)}
.bar.a{background:linear-gradient(180deg,#46c08a,#1f9d63)}.bar.b{background:linear-gradient(180deg,#5a92e0,#2f63b8)}.bar.c{background:linear-gradient(180deg,#e8a85a,#cf8014)}
.col.active .bar{outline:3px solid #16223b;outline-offset:2px}
.cnt{font-size:14px;font-weight:800;color:#23314e;margin-bottom:6px}.cnt.zero{color:#c2cad8}
.glab{font-size:15px;font-weight:800;margin-top:8px}.glab.a{color:#157347}.glab.b{color:#1c52a8}.glab.c{color:#b5651d}
.xlab{font-size:11.5px;color:#6b7791;margin-top:8px}.rng{font-size:11px;color:#9aa4ba;margin-top:3px}
.panel{margin-top:20px;background:#fff;border:1px solid #e4e8f0;border-radius:16px;padding:24px 26px;min-height:90px}
.panel h2{font-size:18px;font-weight:800;color:#16223b}.panel .meta{font-size:12px;color:#8893a8;margin-bottom:16px}
.namelist{display:grid;grid-template-columns:repeat(auto-fill,minmax(225px,1fr));gap:8px}
.namecard{display:flex;justify-content:space-between;align-items:center;background:#f6f8fc;border:1px solid #e9edf5;border-radius:9px;padding:9px 13px;font-size:13px}
.gr{font-weight:800;font-size:11px;padding:1px 6px;border-radius:5px;margin-right:7px}
.gr.a{background:#e3f3ea;color:#157347}.gr.b{background:#e4edfa;color:#1c52a8}.gr.c{background:#f8ecdd;color:#b5651d}
.sc{font-weight:800;color:#cf7314}.rk{font-size:11px;color:#9aa4ba;margin-left:6px}.empty{color:#9aa4ba;font-size:13px}
</style></head><body><div class="wrap">
<h1>__TITLE__</h1><div class="sub">__SUBTITLE__</div>
<div class="stats">
<div class="stat"><div class="lab">학생 수</div><div class="val" id="s-n">–</div></div>
<div class="stat"><div class="lab">평균</div><div class="val" id="s-mean">–</div></div>
<div class="stat"><div class="lab">중앙값</div><div class="val" id="s-med">–</div></div>
<div class="stat"><div class="lab">최고</div><div class="val" id="s-max">–</div></div>
<div class="stat"><div class="lab">최저</div><div class="val" id="s-min">–</div></div></div>
<div class="legend" id="legend"></div>
<div class="charts">
<div class="chart-card"><h3>등급별 히스토그램</h3><div class="cs">상대평가 · 막대=학점, 아래=점수범위</div><div class="chart grade" id="cg"></div></div>
<div class="chart-card"><h3>점수별 히스토그램</h3><div class="cs">__BINW__점 구간</div><div class="chart score" id="cs"></div></div></div>
<div class="panel" id="panel"><div class="empty">막대를 클릭하면 명단이 표시됩니다.</div></div></div>
<script>
const STUDENTS=__DATA__, SCHEME=__SCHEME__, binW=__BINW__; let active=null;
const N=STUDENTS.length, maxpos=SCHEME.map(b=>Math.round(b.cum/100*N));
for(let i=0;i<N;i++){let g=SCHEME[SCHEME.length-1];for(let k=0;k<SCHEME.length;k++){if(i+1<=maxpos[k]){g=SCHEME[k];break;}}
 if(i>0&&STUDENTS[i].s===STUDENTS[i-1].s)g=SCHEME.find(x=>x.g===STUDENTS[i-1].g);STUDENTS[i].g=g.g;STUDENTS[i].gc=g.c;}
const median=a=>{const x=[...a].sort((p,q)=>p-q),m=Math.floor(x.length/2);return x.length%2?x[m]:(x[m-1]+x[m])/2;};
function stats(){const sc=STUDENTS.map(s=>s.s),$=id=>document.getElementById(id);
 $('s-n').textContent=N;$('s-mean').textContent=(sc.reduce((a,b)=>a+b,0)/N).toFixed(2);
 $('s-med').textContent=median(sc).toFixed(2);$('s-max').textContent=Math.max(...sc).toFixed(2);$('s-min').textContent=Math.min(...sc).toFixed(2);}
const groups=()=>[...SCHEME].reverse().map(b=>({g:b.g,c:b.c,items:STUDENTS.filter(s=>s.g===b.g)})).filter(x=>x.items.length);
function bins(){const sc=STUDENTS.map(s=>s.s),lo=Math.floor(Math.min(...sc)/binW)*binW,hi=Math.ceil(Math.max(...sc)/binW)*binW,b=[];
 for(let x=lo;x<hi;x+=binW)b.push({lo:x,hi:x+binW,items:[]});for(const s of STUDENTS){let i=Math.floor((s.s-lo)/binW);if(i>=b.length)i=b.length-1;b[i].items.push(s);}return b;}
function legend(){document.getElementById('legend').innerHTML=[...groups()].reverse().map(g=>'<span class="gchip g-'+g.c+'"><b>'+g.g+'</b> · '+g.items.length+'명 ('+(g.items.length/N*100).toFixed(0)+'%)</span>').join('');}
function grade(){const G=groups(),mx=Math.max(...G.map(g=>g.items.length),1),c=document.getElementById('cg');c.innerHTML='';
 G.forEach(g=>{const lo=Math.min(...g.items.map(s=>s.s)),hi=Math.max(...g.items.map(s=>s.s)),d=document.createElement('div');
 d.className='col'+(active&&active.k==='g'+g.g?' active':'');
 d.innerHTML='<div class="cnt">'+g.items.length+'</div><div class="bar '+g.c+'" style="height:'+(g.items.length/mx*330)+'px"></div><div class="glab '+g.c+'">'+g.g+'</div><div class="rng">'+lo.toFixed(1)+'–'+hi.toFixed(1)+'</div>';
 d.onclick=()=>{active={k:'g'+g.g};all();panel(g.g+' · '+g.items.length+'명','점수 내림차순',g.items);};c.appendChild(d);});}
function score(){const B=bins(),mx=Math.max(...B.map(b=>b.items.length),1),c=document.getElementById('cs');c.innerHTML='';
 B.forEach((b,i)=>{const d=document.createElement('div');d.className='col'+(active&&active.k==='s'+i?' active':'');
 d.innerHTML='<div class="cnt'+(b.items.length?'':' zero')+'">'+b.items.length+'</div><div class="bar" style="height:'+(b.items.length/mx*330)+'px"></div><div class="xlab">'+b.lo+'–'+b.hi+'</div>';
 d.onclick=()=>{active={k:'s'+i};all();panel(b.lo+'–'+b.hi+'점 · '+b.items.length+'명','점수 내림차순',b.items);};c.appendChild(d);});}
function panel(t,m,items){const p=document.getElementById('panel');if(!items.length){p.innerHTML='<h2>'+t+'</h2>';return;}
 const cards=[...items].sort((a,b)=>b.s-a.s).map(s=>'<div class="namecard"><span><span class="gr '+s.gc+'">'+s.g+'</span>'+s.n+'</span><span><span class="sc">'+s.s.toFixed(2)+'</span><span class="rk">#'+s.r+'</span></span></div>').join('');
 p.innerHTML='<h2>'+t+'</h2><div class="meta">'+m+'</div><div class="namelist">'+cards+'</div>';}
function all(){grade();score();}stats();legend();all();
</script></body></html>"""

HTML = (HTML.replace("__DATA__", DATA).replace("__SCHEME__", SCH)
        .replace("__BINW__", str(BIN_W)).replace("__TITLE__", TITLE).replace("__SUBTITLE__", SUBTITLE))
open(OUT, "w", encoding="utf-8").write(HTML)
print(f"학생 {len(students)}명 → {OUT}")
