# -*- coding: utf-8 -*-
"""
final_merge.py — 과목 점수 + 출석점수 → 최종점수, 학번 뒷자리로 매칭.
출석점수 = max(0, ATT_MAX - 감점). 감점은 출석부 마킹에서 계산(또는 '점수'열 참조).
합산 후 등수·상대등급 재산정 데이터를 출력(JSON) → score_dashboard.py로 시각화.

CONFIG 수정 후: python final_merge.py
"""
import csv, re, json, openpyxl

# ── CONFIG ──
SCORE_CSV = "성적.csv"            # 과목 점수 CSV (이름 필드에 학번 마스킹 포함 가정)
SCORE_FIELD_IDX = 17              # '최종 총점'(과목, 예 90점) 열 인덱스 (0-base)
NAME_FIELD_IDX = 0               # '이름(학번)' 필드
ATT_XLSX = "출석부.xlsx"
ATT_NAME_COL = 3                 # 성명 열
ATT_HAK_COL = 2                  # 학번 열
ATT_DATES = ['3/11','3/16','3/18','3/23','3/25','3/30','4/1','4/8','4/13','4/15',
             '4/20','4/22','4/27','4/29','5/4','5/6','5/11','5/18','5/20','5/27','6/1']  # 감점 대상(수강변경기간 제외)
ATT_ONLINE_PREFIX = "온라인"
ATT_MAX = 10.0
PENALTY = {'결': 1.0, '지': 0.5}   # 출석부 마킹 코드 → 감점
DROP_FLAG = "수강철회"
OUT = "final_scores.json"
# ────────────

def att_penalty():
    wb = openpyxl.load_workbook(ATT_XLSX); ws = wb.active
    head = [c.value for c in ws[1]]; H = {h: i+1 for i, h in enumerate(head) if h}
    bigo = next((H[h] for h in head if h == '비고'), None)
    online = [H[h] for h in head if h and str(h).startswith(ATT_ONLINE_PREFIX)]
    out = {}
    for r in range(2, ws.max_row+1):
        if bigo and (ws.cell(r, bigo).value or '') == DROP_FLAG: continue
        name = ws.cell(r, ATT_NAME_COL).value
        last3 = re.sub(r'\D', '', str(ws.cell(r, ATT_HAK_COL).value))[-3:]
        gam = 0.0
        for d in ATT_DATES:
            if d in H: gam += PENALTY.get(str(ws.cell(r, H[d]).value).strip(), 0)
        for oc in online:
            gam += PENALTY.get(str(ws.cell(r, oc).value).strip(), 0)  # 온라인 결석=결
        out[(name, last3)] = round(max(0, ATT_MAX - gam), 1)
    return out

def main():
    att = att_penalty()
    students = []
    for r in list(csv.reader(open(SCORE_CSV, encoding='utf-8-sig')))[3:]:
        if not r or not r[NAME_FIELD_IDX].strip(): continue
        raw = r[NAME_FIELD_IDX].strip()
        m = re.match(r'(.+?)\(.*?(\d{3})\)', raw)
        try: base = round(float(r[SCORE_FIELD_IDX]), 2)
        except (ValueError, IndexError): continue
        nm, l3 = (m.group(1), m.group(2)) if m else (raw, None)
        a = att.get((nm, l3), ATT_MAX)
        students.append({"n": raw, "b": base, "a": a, "s": round(base + a, 2)})
    students.sort(key=lambda x: -x["s"])
    for i, s in enumerate(students): s["r"] = i+1
    json.dump(students, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(students)}명 합산 → {OUT}  (최고 {students[0]['s']} / 최저 {students[-1]['s']})")
    miss = [s['n'] for s in students if s['a'] == ATT_MAX]  # 매칭 실패시 만점 처리됨 → 확인용
    print(f"※ 출석 만점 {len(miss)}명 (매칭 실패 포함 가능 — 학번 형식 확인)")

if __name__ == "__main__":
    main()
