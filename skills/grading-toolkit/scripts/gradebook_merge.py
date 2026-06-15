# -*- coding: utf-8 -*-
"""
gradebook_merge.py — 과제별 채점 CSV → 종합 gradebook xlsx.
(이름, 학번) outer merge. 동명이인=학번 구분, 미제출=문자열 보존.
각 CSV는 '이름','학번','최종'(지각·감점 반영값) 열을 가진다고 가정.

CONFIG 수정 후: python gradebook_merge.py
"""
import os, pandas as pd

# ── CONFIG ──
BASE = r"./"                                   # CSV 폴더
ASSIGNMENTS = ["HW2","HW3","HW6","HW7","HW9","Prj2","Prj3"]
CSV_FMT = "{a}_final_grades.csv"               # 과제별 파일명 패턴
SCORE_COL = "최종"                              # 사용할 점수 열
OUT = "성적_종합.xlsx"
# ────────────

def main():
    frames = {}
    for a in ASSIGNMENTS:
        df = pd.read_csv(os.path.join(BASE, CSV_FMT.format(a=a)), dtype=str).fillna("")
        frames[a] = df[["이름","학번",SCORE_COL]].rename(columns={SCORE_COL: a})
    merged = None
    for a in ASSIGNMENTS:
        merged = frames[a] if merged is None else merged.merge(frames[a], on=["이름","학번"], how="outer")
    merged = merged.fillna("").sort_values(["이름","학번"], kind="stable").reset_index(drop=True)
    merged = merged[["이름","학번"] + ASSIGNMENTS]

    with pd.ExcelWriter(os.path.join(BASE, OUT), engine="openpyxl") as w:
        merged.to_excel(w, index=False, sheet_name="성적종합")
        ws = w.sheets["성적종합"]
        from openpyxl.styles import Font, Alignment
        for cell in ws[1]:
            cell.font = Font(bold=True); cell.alignment = Alignment(horizontal="center")
        for row in ws.iter_rows(min_row=2, min_col=3, max_col=2+len(ASSIGNMENTS)):
            for c in row: c.alignment = Alignment(horizontal="center")
        ws.column_dimensions["A"].width = 12; ws.column_dimensions["B"].width = 14
        ws.freeze_panes = "C2"
    print(f"학생 {len(merged)}명 · 과제 {len(ASSIGNMENTS)}개 → {OUT}")

if __name__ == "__main__":
    main()
