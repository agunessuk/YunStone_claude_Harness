---
name: concept-book
description: 교과서 PDF를 바탕으로 고등 내신 대비 개념서(꼭지마다 2쪽 펼침, 흑백 미니멀·형광펜 디자인)를 한 권 만드는 절차와 도구. 교과서 검토·상세 목차 → 대단원별 원고(HTML 조각) → 넘침 검사·펼침면 확인 → 겉표지·속표지·자동 차례·정답과 풀이까지 한 권 PDF. "개념서 만들어", "교과서 기반 교재", "이 교과서로 개념 정리 책", "같은 디자인으로 다른 과목도", "정보·인공지능·수학 개념서", "흑백 형광펜 디자인", "06안 디자인", "개념서 디자인 그대로". 인디자인 자동화는 math-textbook, 표지 인쇄 규격은 print-cover를 함께 쓴다.
---

# 개념서 제작 (06안 흑백 미니멀 · 형광펜)

『인공지능 수학』(110쪽)·『정보』(126쪽)·『인공지능 기초』(124쪽) 개념서를 만든 방식 그대로다.
사용자가 이 디자인을 "너무 맘에 든다"고 확정했다 — **디자인은 바꾸지 않고**, 내용만 과목에 맞게 채운다.

## 한눈에
| 쪽 | 내용 |
|---|---|
| 1 | 겉표지: 위 격자 그림(과목별) + 큰 제목 형광펜 + 대단원 목록 + 로고 |
| 2 | 속표지: 꺾쇠 + 제목 + 범위·구성(자동) + 로고 |
| 3~4 | 차례(자동): 대단원·꼭지·교과서 쪽·이 책 쪽 |
| 대단원 | 도입 1쪽(홀수) → 꼭지 펼침면(왼쪽 개념·핵심 정리 / 오른쪽 대표 예제·확인 문제·교과서 체크·더 알아보기) → 개념 지도 1쪽 → 단원 마무리 2쪽 |
| 책 뒤 | 정답과 풀이(각 단원 정답.md에서 2단 자동) |

미리보기는 HTML → 크롬 PDF다. 최종 인쇄본을 인디자인으로 옮길 때는 `math-textbook`.

## 순서
1. **틀**: `new-project` 스킬로 표준 폴더 → 교과서 PDF를 `input/`에 복사 →
   `python3 ~/.claude/skills/concept-book/scripts/new_book.py "<프로젝트>" --title "정보" --unit "Ⅰ …" --unit "Ⅱ …" [--logo 로고.png | --brand "학원명"] [--motif grid|bits|path]`
   (`--dry-run`으로 먼저 보기. 있는 파일은 덮어쓰지 않음)
2. **교과서 준비**: `python3 -E tools/prep_textbook.py input/<교과서>.pdf` (펼침 2쪽 PDF면 `--two-up --first N`, 스캔본이면 글자 인식)
3. **A단계 검토·목차**(작업자 1명): [templates/brief_review.md](templates/brief_review.md) → `review/교과서_검토.md`, `docs/개념서_목차.md`, `book.json`, `unit.txt`
4. **B단계 원고**(대단원마다 작업자 1명, 동시에 백그라운드): [templates/brief_unit.md](templates/brief_unit.md). 꼭지가 12개를 넘는 대단원은 앞·뒤 둘로 나누고 끝나면 합친다.
5. **한 권**: `python3 -E tools/cover.py` → `python3 -E tools/book.py > work/book.log` → 직접 보기 → PDF 보내기 → 사용자 확인 목록을 번호로.
자세한 흐름·나누기·합치기: [references/workflow.md](references/workflow.md)

## 참고 문서
| 문서 | 내용 |
|---|---|
| [references/design.md](references/design.md) | 디자인 규칙: 판형 188×257mm, 노랑 #fff176 하나, 꺾쇠 박스, 글꼴·크기, 펼침면 배치, 쪽 홀짝 |
| [references/manuscript.md](references/manuscript.md) | 원고 마크업(꼭지·자유 쪽·박스 클래스), 수식 문법, 코드, 정답.md, book.json |
| [references/workflow.md](references/workflow.md) | 0~A~B~합치기~한 권, 작업자 나누는 기준 |
| [references/qa.md](references/qa.md) | 자동 검사·눈 검사·내용 검사, 보고에 적을 것 |
| [templates/QUALITY_BAR_개념서.md](templates/QUALITY_BAR_개념서.md) | 프로젝트 품질 기준에 붙는 7개 규칙(new_book.py가 자동 추가) |
| `examples/unit_U1/` | 완성 대단원 하나(도입·7꼭지·개념 지도·마무리·정답.md) — 작업자의 형식 견본 |
| `examples/extra/` | 표, 반복 계산, 파이썬 코드, 정렬 추적표 꼭지 견본 |

## 도구 (`kit/tools/` → 프로젝트 `tools/`로 복사됨)
| 파일 | 하는 일 |
|---|---|
| `build.py U1` | 대단원 원고 → `output/U1_미리보기.pdf`. 첫 줄 `CHECK:OK FREE:쪽=남는mm,…` (넘침 검사) |
| `spreads.py U1` | 미리보기 PDF → `output/preview/U1_펼침_*.png` |
| `book.py` | 차례·속표지 자동 채움 → F0·모든 단원 조판 → 정답과 풀이(2단, 넘친 단 검사) → 한 권 PDF(짝수 쪽 맞춤) |
| `cover.py [--motif]` | book.json으로 겉표지. 그림: grid(이미지·합성곱), bits(정보·0과 1), path(탐색·알고리즘) |
| `prep_textbook.py` | 교과서 PDF → 쪽 그림·글자(PDF 쪽·인쇄 쪽 단위) |
| `ocr.swift` | Mac 글자 인식(Vision). `swiftc -O tools/ocr.swift -o work/ocr_bin` |
| `style06.css` | 디자인 정본(쪽·박스·수식·코드) |

필요: Python 3 + PyMuPDF(`fitz`)·Pillow, 크롬 또는 엣지(경로가 다르면 환경 변수 `CHROME`), G마켓 산스 글꼴. Mac에서 `python3 -E`로 돌린다(시스템 파이썬 사용자 패키지).

## 지킬 것 (사용자가 직접 지적한 것)
- 학생 지면에 제작 과정·출처·버전 표기 금지 — "AI로 만든 티가 너무 난다".
- 보고는 한국어, 볼 수 있는 쪽 번호로. 끝에 바꾼 것·확인한 곳·미확인.
- 차례 구성은 승인됨("너무 좋음") — 형식을 바꾸지 않는다.
- 원본(교과서 PDF, 로고 원본, 확정본)은 고치지 않는다. 나눠 쓴 폴더·예전 쪽은 지우지 않고 `_보관/`으로.
- 작업자가 기본값으로 정한 것(코드 표기, 탐색 규약, 반올림 시점 등)은 모아서 사용자에게 번호로 묻는다.
