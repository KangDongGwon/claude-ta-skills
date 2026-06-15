# Claude Code TA Skills — 조교 업무 자동화 스킬 모음

대학원 조교(TA) 한 학기 업무를 정형화한 **[Claude Code](https://claude.com/claude-code) 스킬 5종**.
강의자료 제작부터 과제 출제·채점, 시험, 성적·출석 집계까지 한 파이프라인으로 묶었습니다.

> 기본 예시는 **통계열역학**(McQuarrie & Simon)이지만, 각 스킬·스크립트의 **CONFIG 블록**(과목·배점·날짜·경로)만 바꾸면 어느 과목에도 적용됩니다.

## 🔒 개인정보 정책 (먼저 읽어주세요)

- 이 저장소에는 **학생 데이터가 없습니다** (명단·점수·제출물·출석부·gradebook 전부 제외). 전수 스캔 클린.
- **절대 커밋 금지**: 실제 과제 제출물, 성적 CSV/xlsx, 출석부, 채점 결과. `.gitignore`로 차단되어 있으니 유지하세요.
- 스킬은 *워크플로우와 도구*만 담고, *데이터*는 각자 로컬에서 다룹니다.

## 📦 스킬 5종

| 단계 | 스킬 | 한 줄 설명 |
|------|------|-----------|
| 강의자료 | **lecture-deck** | 과목 MASTER_GUIDE를 기준으로 OMML 수식(진짜 첨자)·전개식 포함 강의 PPT 제작/수정 |
| 과제 출제 | **assignment-design** | 교재 연계 출제 + 정답표/rubric(허용오차·표절규정) + 인터랙티브 HTML |
| 과제 채점 | **assignment-grading** | 제출물 채점: **채점 대시보드(원본 클릭링크) + 정답 HTML 나란히 대조** → 감점·표절·지각 → 점수표 |
| 시험 | **exam-design** | 출제 + 풀이 재계산 검증 + 채점답안 HTML + 선택 문항 풀이 PDF 추출 |
| 집계 | **grading-toolkit** | 점수 집계·성적 분포 대시보드(절대/상대)·**출석부 스캔 디지털화**·difflib 표절·최종점수 합산 |

### 파이프라인

```
lecture-deck → assignment-design(출제) → assignment-grading(채점) → grading-toolkit(집계)
                                          시험: exam-design
```

## 🚀 설치

각 스킬 폴더를 Claude Code 스킬 디렉토리에 복사:

```bash
cp -r skills/* ~/.claude/skills/
```

이후 Claude Code에서 `/lecture-deck`, `/grading-toolkit` 등으로 호출하거나, 트리거 키워드("강의자료 만들어", "과제 채점", "출석부 스캔" 등)로 자동 인식됩니다.

### 의존성 (스크립트 실행 시)

```bash
pip install pandas openpyxl pymupdf pillow numpy playwright
playwright install chromium     # exam-design 풀이 PDF용
```

## ⚙️ 사용법 요약

각 `SKILL.md` 상단에 워크플로우·검증 게이트가, 각 `scripts/*.py` 상단에 **CONFIG 블록**이 있습니다. 과목 바꿀 때:

- 과목명·교재·배점
- 수업 날짜·조교 수업일·출석 규칙
- 파일 경로(MASTER_GUIDE, rubric, 제출물 폴더)

만 수정하면 됩니다.

## 📁 구조

```
skills/
├── lecture-deck/          SKILL.md
├── assignment-design/     SKILL.md
├── assignment-grading/    SKILL.md + scripts/ (grading_dashboard, answer_html)
├── exam-design/           SKILL.md + scripts/ (solution_pdf)
└── grading-toolkit/       SKILL.md + scripts/ (gradebook_merge, score_dashboard,
                                                attendance_scan, plagiarism_difflib, final_merge)
```

## 설계 원칙

- **얇은 오케스트레이터**: SKILL.md는 워크플로우·규칙·검증 게이트만. 무거운 자산(가이드·rubric·빌더)은 *참조*(복제 안 함).
- **실전 검증된 gotcha 박제**: openpyxl 수식 캐시·출석 자동검출 한계(위치만 신뢰)·Playwright `set_content`·OMML 진짜 첨자 등.
- **CONFIG 파라미터화**: 과목 무관 재사용.

---

한 학기 실제 운영에서 다듬어진 워크플로우입니다. 자유롭게 포크해서 본인 과목에 맞춰 쓰세요.
