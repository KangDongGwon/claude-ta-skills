# -*- coding: utf-8 -*-
"""
plagiarism_difflib.py — 두 코드 제출물 유사도 비교 (.py / .ipynb).
사용: python plagiarism_difflib.py <fileA> <fileB>
raw + 정규화(공백·소문자) 유사도. 0.9+ 공유 의심. 주석·함수명 verbatim 일치가 강한 근거.
보고서(PDF) 비교 한계: 타이핑 vs 손글씨/이미지 PDF는 텍스트 추출 불가 → 시각 비교로 전환.
"""
import sys, re, json, difflib

def code_of(path):
    if path.endswith('.ipynb'):
        nb = json.load(open(path, encoding='utf-8', errors='replace'))
        return '\n'.join(''.join(c.get('source', [])) for c in nb.get('cells', [])
                         if c.get('cell_type') == 'code')
    return open(path, encoding='utf-8', errors='replace').read()

def norm(s):
    return re.sub(r'\s+', ' ', s.lower()).strip()

def main(a, b):
    ca, cb = code_of(a), code_of(b)
    raw = difflib.SequenceMatcher(None, ca, cb).ratio()
    nrm = difflib.SequenceMatcher(None, norm(ca), norm(cb)).ratio()
    print(f'A: {a} ({len(ca)}자)')
    print(f'B: {b} ({len(cb)}자)')
    print(f'raw difflib 유사도   : {raw:.3f}')
    print(f'정규화 difflib 유사도: {nrm:.3f}')
    print('판정:', '★ 공유/복사 의심 (verbatim 주석·함수명 대조 권장)' if nrm >= 0.9
          else '유사' if nrm >= 0.6 else '독립 가능')
    # 동일 라인 샘플
    sm = difflib.SequenceMatcher(None, ca.splitlines(), cb.splitlines())
    same = [ca.splitlines()[i] for blk in sm.get_matching_blocks() for i in range(blk.a, blk.a+blk.size)]
    print(f'\n완전 동일 라인 {len(same)}개 (앞 8):')
    for l in [s for s in same if s.strip()][:8]:
        print('  |', l)

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('사용: python plagiarism_difflib.py <fileA> <fileB>'); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
