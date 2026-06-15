---
name: exam-design
description: |
  중간/기말 시험 출제 + 풀이 검증 + 채점답안(Answer Key) HTML + 선택 문항 풀이 PDF 추출.
  출제(배점·난이도·단일정답 수렴) → 모든 풀이를 출제본 기준 재유도·재계산 검증 → 채점답안 HTML
  (채점 포인트·허용오차·동치표현 인정) → 풀이 PDF(문항 골라 인쇄용). (기본 예시: 통계열역학/McQuarrie.)
  Triggers (한/영): 시험 출제, 기말 출제, 중간고사, 기말고사, 시험 문제, exam design, final exam, midterm,
  채점답안, answer key, 풀이 검증, 풀이 PDF, solution pdf, 채점 기준 시험, 시험 난이도, 배점 설계,
  대체시험, replacement exam.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Skill
---

# exam-design — 시험 출제 · 풀이 검증 · 채점답안 · 풀이 PDF

시험은 **단일·유일 정답으로 수렴**해야 하고, 채점답안은 모든 풀이를 **출제본 기준 재계산**해 검증한 것이어야 한다.

## 0. 철칙

- **출제본이 기준**: 모든 풀이는 최종 출제본(docx)을 기준으로 재유도·재계산. 출제 후 문제 수정 시 풀이 전수 재검증.
- **단일정답 수렴**: 문항이 동치 표현/허용오차를 빼면 유일 정답(또는 한정 유도식)으로 수렴하는지 확인. 다중근·모호성은 출제 단계에서 제거하거나 명시.
- **표시 반올림값 산술 일치** (feedback_derived_value_arithmetic_consistency): 채점답안 파생값은 표 반올림값으로 재계산.
- **양식 실측** (feedback_format_verification): 페이지수·배점합 추정 금지, 실측.

## 1. 워크플로우

1. **출제**: 배점 분배(총 100), 난이도 곡선, 교재·강의 범위 매핑. 대체시험은 후보 문항 풀(Midterm_Replacement_Candidates 형식).
2. **풀이 검증**: 각 문항 손유도 + Python 재계산. 동치 표현·허용오차 범위 결정. "채점 시 주의할 곳"(허용오차·동치 인정) 사전 명시.
3. **채점답안 HTML** (아래 형식): 문항별 풀이 + 최종답 + 채점 포인트 + 허용오차. MathJax 렌더.
4. **풀이 PDF 추출**: `scripts/solution_pdf.py` — 채점답안 HTML에서 **선택 문항만** 뽑아 인쇄용 PDF(Playwright/MathJax).

## 2. 채점답안 HTML 형식 (고정)

```html
<!-- 문항별 -->
<h2>문제 {n} · {제목} ({pts}점)</h2>
<p class="prob">{문제 요약}</p>
{유도 단계 (MathJax \[ \])}
<div class="ans"><span class="lab">최종답</span> {값} (단일·유일 정답 / 동치 인정 범위)</div>
<div class="rub"><h3>채점 포인트</h3><ul>
  <li><span class="pts">{단계} {n}점</span> — {기준}</li>
  ...   <!-- 허용오차·동치표현 인정 명시 -->
</ul></div>
<!-- 끝: 채점 총괄 table (문제|최종답|채점주의) -->
```

## 3. 풀이 PDF 추출 — `scripts/solution_pdf.py`

채점답안 HTML + 추출할 문항 번호 리스트 → 인쇄용 PDF.
- 문항 블록을 `<!-- 문제 N -->` 주석 또는 `<h2>문제 N` 으로 분할.
- **Playwright `set_content`** (file:// 내비게이션은 다운로드로 처리되어 실패) + `mjx-container` 렌더 대기 + `MathJax.typesetPromise()`.
- 문항당 page-break, 박스 break-inside:avoid. A4.

## 4. 검증 게이트 (throw 전)

1. 모든 문항 정답 **독립 재계산** 일치 (반올림값 산술 포함)
2. 배점 합 = 총점, 페이지수 실측(PyPDF2)
3. 채점답안 PDF **시각 검증** (수식 렌더·overflow) 후 throw
4. 풀이 PDF 추출 시 문항 번호 ↔ 실제 추출 일치 로그 확인

## 5. 범용화 CONFIG

```yaml
course: "통계열역학"
exam_docx: ".../기말고사/최종/Final Exam.docx"        # 출제본(기준)
solution: ".../Final Exam_Solution.docx"
answer_key_html: ".../<시험>_채점답안.html"          # 채점답안 (스타일 SSOT)
textbook: "McQuarrie & Simon, Molecular Thermodynamics"
total_points: 100
```

## 6. 연계 스킬
- 출제본 docx → `docx-scientific-formatting`
- 채점답안 HTML 스타일 → `html-minimal` (NanumSquare)
- 채점 집계·표절 → `grading-toolkit`
