---
name: assignment-grading
description: |
  과제(HW)·프로젝트 제출물 채점 실행. 출제(assignment-design)와 집계(grading-toolkit) 사이를 잇는다.
  핵심 = 두 HTML 나란히 대조 채점: ① 채점 대시보드(학생행 + 원본 제출물 클릭링크 + 점수/근거, 코드는 .txt 코드뷰)
  ② 정답 HTML(정답표 rubric + 정답코드 + 풀이강의 링크). 두 창 대조하며 rubric 적용 → 감점·표절·지각·미제출.
  산출: {과제}_final_grades.csv + {과제}_채점결과.md. (시험 채점 아님 — 시험은 exam-design 채점답안으로.)
  Triggers (한/영): 과제 채점, HW 채점, 숙제 채점, 프로젝트 채점, 제출물 채점, 채점 실행, 채점 대시보드,
  채점 입력, 채점 근거, 정답 대조, final_grades, 채점결과, 감점 매기기, rubric 적용, grade submissions,
  homework grading, assignment grading, 제출물 점수.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Skill
---

# assignment-grading — 과제 제출물 채점 실행

출제·집계 사이의 빈 칸: **"학생 제출물 × rubric → 점수"**. 핵심은 **두 HTML 대조 채점**(실제로 제일 편했던 방식).

## 0. 철칙

- **표절은 수동 판정** (difflib는 후보 표시용). 0.9+ 라도 코드 verbatim·주석 대조 후 확정. 대칭 쌍이면 양쪽 동일 처분. ([[grading-toolkit]] `plagiarism_difflib.py` 연계)
- **self-audit 전 throw 금지** (feedback_fit_constraint_self_audit): 감점 합·peak·envelope·narrative 숫자 출처 자가검증.
- **표시 반올림값 산술 일치** (feedback_derived_value_arithmetic_consistency): 파생 점수는 표 셀 반올림값으로.
- **사용자 검증 전제**: 채점 초안은 사용자가 대시보드로 재확인. 자동 점수는 제안.

## 1. 핵심 워크플로우 — 두 HTML 대조 채점

1. **출제·정답 준비**: rubric은 `assignment-design` 산출(`*_정답표_rubric.md`). 정답코드·풀이강의 HTML 준비.
2. **채점 대시보드 생성** — `scripts/grading_dashboard.py`:
   - 과제별 탭, 학생행(가나다순), **제출물 원본 파일 클릭 링크**(file:/// 새창), 코드(.ipynb/.py)는 읽기 쉬운 **.txt 코드뷰**로 변환.
   - 학번 끝3자리로 **동명이인 매칭**, 지각 폴더 포함, 상태 색상(만점/감점/검토/표절/미제출), 체크박스(입력완료 localStorage 저장).
3. **정답 HTML 생성** — `scripts/answer_html.py`: 같은 양식, 과제별 **정답표(rubric md→html) + 정답코드 + 풀이강의 링크**.
4. **대조 채점**: 두 HTML을 **나란히** 놓고 학생 제출물 ↔ 정답 대조하며 rubric 적용. 감점·이유 기록.
5. **산출**: `{과제}_final_grades.csv` + `{과제}_채점결과.md` → 이후 `grading-toolkit` 집계.

## 2. 채점 규칙

- **rubric 적용**: 문항별 감점 기준표 그대로. 동치 표현·허용오차 인정.
- **표절**: difflib(raw+정규화) → 후보 → 수동 확정 → Python 문항 50% 감점 (rubric 공통규정).
- **지각**: −20 (제출 시점 무관, 보라색/지각 폴더 기준). 표절과 독립 합산.
- **미제출**: 점수 공란/`미제출`, 채점 대상 제외.
- **동명이인**: 학번 끝자리로 제출물 매칭. 이름만으로 묶지 말 것.
- **코드 채점**: .ipynb는 code 셀+output 추출 .txt로 봐야 빠름. 그래프 출력은 "PDF에서 확인" 표시.

## 3. 산출물 형식

- **`{과제}_final_grades.csv`**: `이름, 학번, {Q1..}, raw, 지각(-20), 최종, flags, 비고`
  - flags: `PLAGIARISM`·`manual_review`·`검증적발`·`late` 등
- **`{과제}_채점결과.md`**: 감점 분석 + 학번별 상황 + 이상점(검토 필요) + batch 통계

## 4. 검증 게이트 (throw 전)

1. 모든 감점에 **근거 문항·이유** 기록 (대시보드 채점근거 열)
2. 표절 후보는 **verbatim 대조** 후에만 PLAGIARISM 플래그
3. 최종점수 = raw − 지각 산술 일치, 미제출/동명이인 처리 확인
4. 대시보드 **파일 매칭 실패(제출했으나 링크 없음)** 0건 — 매칭 누락 시 점수 0 오판 위험 (실제 사례)

## 5. 파이프라인 위치

```
assignment-design (출제·rubric)  →  ★assignment-grading (제출물 채점)  →  grading-toolkit (집계·대시보드·표절·최종합산)
```

## 6. 범용화 CONFIG (각 script 상단 + 아래)

```yaml
course_title: "통계열역학 채점"
root: ".../Homework/과제 채점/"          # *_final_grades.csv, 제출물 폴더
assignments: [HW2, HW3, HW6, HW7, HW9, Prj2, Prj3]
submission_subdir: "submissions"          # 없으면 {과제}/ 평면 폴더
name_aliases: { "이지원": ["Jiwon","Lee"] }  # 영문/별칭 제출 매칭
answer_map:                                # 정답 HTML용 (과제 → rubric·코드·풀이강의)
  HW2: { rubric: "HW2_정답표_rubric.md", code: [".../HW2_Prob4_solution.py"], lecture: ".../HW2_solution_lecture.html" }
late_penalty: -20
```

## 7. 연계 스킬
- 출제·rubric → `assignment-design`
- 표절 difflib·집계·최종 → `grading-toolkit`
- 코드 정답 cross-validation → `analysis-protocol`(fitting), 일반 Python 재계산
