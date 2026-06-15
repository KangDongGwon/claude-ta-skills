---
name: lecture-deck
description: |
  강의자료 슬라이드 덱(PPTX) 신규 제작·기존 수정. 과목 MASTER_GUIDE를 최우선 SSOT로 강제하고,
  OMML 수식(진짜 첨자·단일색)·레이아웃·전개식 전수 포함 규칙을 따라 챕터 PPT를 만든다.
  교재 예제 + 교수 필기노트 전개식을 1차 소스로 사용. self-audit loop + slide-audit로 검수.
  (기본 예시: 통계열역학 / McQuarrie & Simon. 과목은 CONFIG의 가이드·교재·빌더 경로만 교체.)
  Triggers (한/영): 강의자료, 수업자료, 강의 PPT, 챕터 PPT, lecture ppt, lecture deck, 슬라이드 제작,
  Ch 슬라이드, OMML 수식, 수식 슬라이드, 강의 슬라이드 수정, ppt 수정, 전개식, 필기노트 반영,
  교재 예제 슬라이드, 강의자료 신규 제작, lecture slide, 통계열역학 강의.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Skill
---

# lecture-deck — 강의자료 슬라이드 덱 제작/수정

강의 PPT는 **과목 MASTER_GUIDE 하나가 최종 기준(SSOT)**. 이 스킬은 가이드를 강제로 읽히고, 신규/수정 플로우와 검증 게이트만 고정한다. **규격·코드는 가이드와 빌더를 참조**(중복 금지).

## 0. 철칙 (feedback_master_guide_priority)

- **MASTER_GUIDE가 최우선.** 다른 문서(design spec 등)와 충돌 시 가이드 우선. 시작 전 가이드 §0 필독순서대로 Read.
- **양식 추출만으로 의도 추론 금지.** 가이드 §6-2 "압축 금지·슬라이드 수 무제한" 등 명시 규칙을 그대로 따른다.
- **수식 전개식 전수 포함**: 필기노트의 전개 단계를 생략·압축하지 않는다(가이드 §6).
- **사용자 미편집 = 승인 아님** (feedback_user_edits_interpretation): 검토 현황 확인 후 진행.

## 1. 작업 시작 시 Read (순서대로)

1. **CONFIG의 `course_guide`** (MASTER_GUIDE) — §0 필독순서·§1 색상·§2 폰트·§3 OMML·§5 레이아웃·§11 절대원칙
2. `design_spec` (색/폰트 상세, 가이드와 충돌 시 가이드 우선)
3. `omml_builder` (OMML 빌더 함수 구현)
4. 신규 제작 = `new_pattern` / 기존 수정 = `fix_pattern` (최근 검증된 패턴)
5. 교수 **필기노트 스캔** = 전개식·섹션 구분의 1차 소스 / **교재 PDF** = 예제 원문·solution 추출 전용
6. 직전 완성 챕터 .pptx (양식 참고)

## 2. 흡수한 불변 규칙 (가이드 + feedback)

- 수식 **단일색 #000000**, 캡션 금지, 최소 10cm, 요소 겹침 금지, **OMML 빈공간 버그** 주의, generic 제목 금지 (feedback_pptx_recurring)
- **진짜 첨자**: Unicode 첨자문자 금지 → `font.size 65% + baseline -25000(sub)/+30000(sup)` XML (feedback_pptx_real_subscript). reviewer AI flag 해소.
- 대제목 가운데 정렬, 결과박스 제목 양식 (feedback_ch3_pptx_style, feedback_ppt_ch5_rules)
- 번호 체계 **A)B)C)** 로 Phase 통일 (feedback_pptx_phase_numbering)
- 발표자료 문헌 = **별표 금지·숫자 인덱스**, 중요도는 분량으로 (feedback_pptx_reference_style)
- δ기호·이미지 긴변 12cm·image-only 지양·OMML 단계 세분화·필기 원문 라벨 (feedback_pptx_stat_thermo_editing_patterns)

## 3. 플로우

- **신규 제작**: 가이드 §8 + §8-A self-audit loop. 빌더(`new_pattern`)로 슬라이드 생성 → 전개식 필기노트 대조 → §10 양식 체크리스트 → §10-A 내용 체크리스트.
- **기존 수정**: 가이드 §9 (fix 스크립트 방식). 헤드리스라 PowerPoint 검증 루프가 없음 → **기존 shape `run.text`만 교체(Option B)** 가 안전. 신규 shape 대량 생성 시 PowerPoint 복구창 반복 위험 (feedback_pptx_python_gen_corruption).

## 4. 검증 게이트 (throw 전)

1. **전개식 전수 대조**: 필기노트 원본 단계와 1:1 (생략 0)
2. **OMML 렌더 확인**: 빈공간 버그·첨자 baseline·단일색 확인 (PowerPoint에서 실제 렌더, 추정 금지)
3. **slide-audit 스킬**로 글자 겹침·clipping·overflow 스크린샷 검수
4. **양식 통일**: 가이드 §10 체크리스트 전 항목

## 5. 범용화 CONFIG (과목 바꿀 때 이 경로만 교체)

```yaml
course: "통계열역학"
course_guide: ".../<과목>/MASTER_GUIDE_LECTURE_PPT.md"   # 최우선 SSOT
design_spec:  ".../<과목>/.../design5.md"
omml_builder: ".../<과목>/.../template_modify.py"        # OMML 빌더 함수
new_pattern:  ".../generate_ch8_1.py, generate_ch8_2.py" # 신규 제작 검증 패턴
fix_pattern:  ".../fix_ch4_2_v6.py"                       # 수정 검증 패턴
textbook: "McQuarrie & Simon, Molecular Thermodynamics"   # 예제 추출 전용
notes:    "교수 필기노트 스캔 PDF"                          # 전개식 1차 소스
```

> 다른 과목 적용 시: 그 과목의 master guide·교재·필기노트·빌더로 경로 교체. 가이드가 없으면 먼저 §0~§15 골격으로 가이드부터 작성(이 스킬이 강제하는 것은 "가이드를 SSOT로 둔다"는 구조).
