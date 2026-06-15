---
name: assignment-design
description: |
  과제(HW)·프로젝트 출제 + 정답표/Rubric + (옵션) 인터랙티브 HTML 제작.
  교재 연계 문제 설계 → 출제본(docx/HTML) → 정답표+감점기준 rubric(허용오차·표절규정 포함) → 풀이 검증.
  계산 문항은 Python solution 동반, 개념 문항은 단계별 유도. (기본 예시: 통계열역학/McQuarrie.)
  Triggers (한/영): 과제 만들기, HW 출제, 숙제 출제, 과제 설계, 프로젝트 만들기, Prj 출제, 정답표, rubric,
  채점 기준, 감점 기준, 인터랙티브 과제, 과제 HTML, homework design, assignment design, project design,
  problem set, 문제 출제, 배점, 풀이 코드, solution code.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Skill
---

# assignment-design — 과제·프로젝트 출제 + Rubric

문제 출제부터 정답표·채점기준까지 한 사이클. **출제본과 정답표는 짝**으로 만들고, 계산값은 검증 후 throw.

## 0. 철칙

- **Task scope 본질 판단** (feedback_task_scope_judgment): phase list 그대로 따르지 말고 과제 본질 한 줄 정의 후 direct 항목만.
- **교재/필기 연계**: 문제는 교재 예제·강의 전개식과 연결. 교수 피드백 반영(예: "partition function 연결" — project_statthermo_prj_design).
- **표시 반올림값 산술 일치** (feedback_derived_value_arithmetic_consistency): 정답표의 파생값은 표 셀 반올림값으로 재계산. 내부 고정밀 직접보고 금지.

## 1. 워크플로우

1. **문제 설계**: 배점·난이도·교재 연계. 계산/유도/코드 문항 구분. 4축 균형(개념·유도·수치·해석).
2. **출제본**: 수식 많으면 docx (`docx-scientific-formatting` 스킬), 인터랙티브면 HTML.
3. **정답표 + Rubric** (아래 형식 고정).
4. **풀이 검증**: 계산 문항은 Python으로 재계산, 코드 cross-validation (`feedback_fitting_crossvalidation`).
5. (옵션) **인터랙티브 HTML**: 개념 시각화·결과 탐색용 (예: EOS/ML/partition function 데모).

## 2. Rubric 형식 (고정)

```markdown
# {과제} 정답표 & Rubric
**출처**: {강의 HTML/대본 교차확인}  **제출현황**: {N명}  **동명이인**: {학번 구분}
**총점 = Q1(..) + Q2(..) + ...**

## Q{n} ({pts} pts) — {제목}
### 정답
{유도/최종값. 동치 표현 인정 범위 명시}
### 감점 기준
| 오류 유형 | 감점 |
| ... | −n |
### 대표값 검증 허용범위   ← 수치/코드 문항
| 지표 | 기준 | 허용 |

## 공통 규정
- 표절: 수동 판정. 확정 시 Python 문항 50% 감점. 지각(−20)과 독립 합산.
- 미제출·동명이인·스캔 PDF 처리
```

## 3. 검증 게이트 (throw 전, feedback_fit_constraint_self_audit)

1. 모든 계산 정답을 **독립 재계산**으로 확인 (표 반올림값 산술 일치)
2. 코드 solution: raw/fit scale 일치, tool cross-validation
3. 허용오차 명시 (손시산 정밀도 차이 인정 범위)
4. 출제본 ↔ 정답표 문항·배점 1:1 일치

## 4. 범용화 CONFIG

```yaml
course: "통계열역학"
textbook: "McQuarrie & Simon, Molecular Thermodynamics"   # 문제 출처
hw_dir: ".../Homework/"                  # HW docx/pdf
rubric_dir: ".../과제 채점/"             # *_정답표_rubric.md
project_builders: ".../Project/build_*.py, problem*.py"   # solution 코드·docx 빌더
interactive_examples: ".../Project/*.html"               # 인터랙티브 HTML 패턴
grading_policy: {지각: -20, 표절_python: 0.5}
```

## 5. 연계 스킬
- 수식 docx 출제본 → `docx-scientific-formatting`
- 분석/figure 동반 → `analysis-protocol`
- 인터랙티브 HTML → `html-minimal` (NanumSquare 폰트 규정)
- 채점 집계·표절 검사 → `grading-toolkit`
