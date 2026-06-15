# -*- coding: utf-8 -*-
"""
attendance_scan.py — 스캔 출석부 PDF → 격자 검출 → 마킹 칸 추출 → 검증 이미지.
범용 엔진. 과목별로 CONFIG만 수정.

출력:
  _att/grid.json        페이지별 검출된 열·행 좌표 + 플래그 칸
  _att/FG{p}.png        페이지별 전체 격자(날짜 라벨·열음영) — 전수 검증용
  _att/STU{p}.png       페이지별 학번/성명 — 학생 식별용
의존: PyMuPDF(fitz), numpy, Pillow

사용: python attendance_scan.py <출석부.pdf>
판독은 사람이 FG 이미지로 수행(자동검출은 위치만 신뢰). 핵심 gotcha는 SKILL.md 모듈③ 참조.
"""
import sys, os, json, math
import numpy as np
import fitz
from PIL import Image, ImageDraw

# ── CONFIG (과목별 수정) ─────────────────────────────────
DATES = ['3/2','3/4','3/9','3/11','3/16','3/18','3/23','3/25','3/30','4/1','4/8',
         '4/13','4/15','4/20','4/22','4/27','4/29','5/4','5/6','5/11','5/18','5/20',
         '5/25','5/27','6/1']        # 수업일(공휴일 빈칸 포함). 헤더로 검증할 것
TA_DATES = {'4/1','4/8','6/1'}        # 조교 수업일(빨강 표시) — 기호 의미 다름
NAME_X = (0.189, 0.310)               # 학번~성명 영역 (페이지 폭 비율). 양식따라 조정
DPI = 3.0
# ────────────────────────────────────────────────────────

def detect_cols(gray):
    a = np.array(gray); H, W = a.shape
    dark = (a < 160).astype(np.uint8)
    cs = dark[int(H*0.30):int(H*0.95), :].sum(0).astype(float) / (H*0.65)
    for thr in [0.55,0.5,0.45,0.4,0.35,0.3,0.25,0.22,0.2,0.18]:
        peaks = [x for x in range(int(W*0.34), int(W*0.92)) if cs[x] > thr]
        g = []
        for x in peaks:
            if g and x - g[-1][-1] <= 5: g[-1].append(x)
            else: g.append([x])
        cols = [int(np.mean(t)) for t in g]
        if len(cols) >= len(DATES)+1:
            d = np.diff(cols)
            if 28 <= np.median(d) <= 33: return cols
    return cols

def detect_rows(gray, cols):
    a = np.array(gray); H, W = a.shape
    dark = (a < 155).astype(np.uint8)
    x0, x1 = cols[-7], cols[-1]            # 항상 비는 트레일링 칸
    rs = dark[:, x0:x1].sum(1).astype(float) / (x1-x0)
    for thr in [0.4,0.35,0.3,0.25]:
        ys = [y for y in range(int(H*0.20), int(H*0.99)) if rs[y] > thr]
        g = []
        for y in ys:
            if g and y - g[-1][-1] <= 4: g[-1].append(y)
            else: g.append([y])
        lines = [int(np.mean(t)) for t in g]
        best = []; cur = [lines[0]] if lines else []
        for i in range(1, len(lines)):
            if 70 <= lines[i]-cur[-1] <= 92: cur.append(lines[i])
            else:
                if len(cur) > len(best): best = cur
                cur = [lines[i]]
        if len(cur) > len(best): best = cur
        if len(best) >= 4: return best
    return best

def flag_marks(gray, cols, rows):
    """전체 칸 검출 + 행별 배경 차감 (어두운 스캔 대응). 위치만 신뢰."""
    dark = (np.array(gray) < 130).astype(np.uint8)
    flags = []
    for r in range(len(rows)-1):
        dens = []
        for c in range(min(len(DATES), len(cols)-1)):
            x0,x1 = cols[c]+6, cols[c+1]-6; y0,y1 = rows[r]+7, rows[r+1]-7
            dens.append(dark[y0:y1, x0:x1].mean())
        bg = np.median(dens)
        for c, d in enumerate(dens):
            if d > max(0.06, bg+0.05):
                flags.append([r, c])
    return flags

def main(pdf):
    out = '_att'; os.makedirs(out, exist_ok=True)
    doc = fitz.open(pdf); grid = {}
    for pi in range(len(doc)):
        pix = doc[pi].get_pixmap(matrix=fitz.Matrix(DPI, DPI))
        im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        gray = im.convert('L')
        cols = detect_cols(gray); rows = detect_rows(gray, cols)
        if len(rows) < 2:
            print(f'page{pi+1}: ROW DETECT FAIL'); continue
        flags = flag_marks(gray, cols, rows)
        grid[pi] = {'cols': cols, 'rows': rows, 'flags': flags, 'nstu': len(rows)-1}
        _student_montage(im, rows, pi, out)
        _fullgrid(im, cols, rows, pi, out)
        print(f'page{pi+1}: 학생 {len(rows)-1} · 마킹후보 {len(flags)} · 열 {len(cols)-1}')
    json.dump(grid, open(f'{out}/grid.json','w'))
    print(f'\n저장: {out}/grid.json + FG/STU 이미지. ※ 기호 판독은 FG 이미지로 사람이 검증.')

def _student_montage(im, rows, pi, out):
    W = im.width; sx0, sx1 = int(W*NAME_X[0]), int(W*NAME_X[1])
    nr = len(rows)-1; cw, ch = 320, 64
    m = Image.new('RGB', (cw, ch*nr), 'white'); dr = ImageDraw.Draw(m)
    for r in range(nr):
        c = im.crop((sx0, rows[r], sx1, rows[r+1])).resize((cw-32, ch), Image.LANCZOS)
        m.paste(c, (32, r*ch)); dr.text((2, r*ch+22), str(r), fill='red')
    m.save(f'{out}/STU{pi+1}.png')

def _fullgrid(im, cols, rows, pi, out):
    ncol = len(DATES); x0, x1 = cols[0], cols[ncol]; nr = len(rows)-1
    SCALE = 2.4; lab = 30; LX = 46; rh = int((rows[1]-rows[0])*SCALE)
    W = int((x1-x0)*SCALE)
    o = Image.new('RGB', (W+LX, lab+nr*rh), 'white'); dr = ImageDraw.Draw(o)
    for c in range(ncol):
        lx0 = LX+int((cols[c]-x0)*SCALE); lx1 = LX+int((cols[c+1]-x0)*SCALE)
        if c % 2 == 0: dr.rectangle([lx0, lab, lx1, o.height], fill=(238,244,255))
        dr.line([(lx0, lab),(lx0, o.height)], fill=(150,150,200), width=1)
        col = 'red' if DATES[c] in TA_DATES else 'blue'
        dr.text((lx0+1, 2), DATES[c], fill=col)
    for r in range(nr):
        crop = im.crop((x0, rows[r], x1, rows[r+1])).resize((W, rh), Image.LANCZOS)
        yy = lab+r*rh; o.paste(crop, (LX, yy))
        dr.line([(0, yy),(o.width, yy)], fill=(120,120,120), width=1)
        dr.text((2, yy+rh//2-6), str(r), fill=(200,0,0))
    o.save(f'{out}/FG{pi+1}.png')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('사용: python attendance_scan.py <출석부.pdf>'); sys.exit(1)
    main(sys.argv[1])
