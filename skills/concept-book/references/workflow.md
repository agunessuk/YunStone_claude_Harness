# 제작 흐름 — 교과서 PDF에서 개념서 한 권까지

세 권(인공지능 수학 110쪽, 정보 126쪽, 인공지능 기초 124쪽)을 이 흐름으로 만들었다. 한 권에 대단원 4~5개, 꼭지 40~48개.

## 0. 틀
1. `new-project` 스킬로 표준 폴더(input·work·output·docs·보호 목록).
2. 교과서 PDF를 `input/`에 **복사**(원본 폴더의 PDF는 그대로).
3. `python3 <스킬>/scripts/new_book.py "<프로젝트>" --title … --unit "Ⅰ …" … [--logo …] [--motif …]`
4. `python3 -E tools/prep_textbook.py input/<교과서>.pdf` → `work/pages/p###.jpg`, `work/text/p###.txt`
   - 펼침 2쪽짜리 PDF면 `--two-up --first <첫 장 왼쪽 인쇄 쪽>` → `work/tb_img/t###.jpg`(인쇄 쪽 단위)
   - 스캔본이면 글자 인식: Mac `swiftc -O tools/ocr.swift -o work/ocr_bin && work/ocr_bin <jpg> > <txt>`(Vision, 한국어 양호), Windows `math-textbook`의 `pdf_render.ps1 -Ocr`
   - PDF 쪽과 인쇄 쪽 대응(예: PDF = 인쇄 + 2)을 프로젝트 CLAUDE.md에 적는다.

## A단계 — 교과서 검토와 상세 목차 (작업자 1명, 원고 안 씀)
- 지시문: [../templates/brief_review.md](../templates/brief_review.md) (PROJ와 견본 경로만 채움)
- 결과: `review/교과서_검토.md`, `docs/개념서_목차.md`, `book.json`(tb·toc_split·unit_names), `manuscript/U*/unit.txt`(시작 쪽)
- 총괄이 확인: 쪽 범위가 이어지는지, 도입 쪽이 홀수인지, 꼭지 수(대단원 22꼭지면 나눠 쓸 준비), 교과서 오류 후보 중 몇 개는 쪽 이미지를 직접 열어 재확인.
- 꼭지 나누기 기본값: 개념 1~2개 + 대표 예제 1 + 확인 문제 2~3이 펼침 2쪽. 본문 약 100~120쪽.

## B단계 — 대단원 원고 (대단원마다 작업자 1명, 동시에)
- 지시문: [../templates/brief_unit.md](../templates/brief_unit.md) + 과목 공통 메모(코드 표기, 실행 못 하는 라이브러리, 쪽 대응).
- 작업자 수: 꼭지 12개 안팎까지 1명. 그보다 크면 둘로 나눈다:
  - 앞쪽: `U3/`에 00_도입 + 01~11 (도입 차례에는 21꼭지 전부와 '개념 지도 · 단원 마무리 쪽')
  - 뒤쪽: `U3b/`(unit.txt 시작 쪽 = 앞쪽 마지막 쪽 + 1, 짝수)에 12~21 + 90_개념지도(대단원 전체) + 91_마무리(대단원 전체)
  - 작은 대단원 둘(5꼭지씩)은 한 작업자에게 차례로.
- 작업자 보고마다 총괄이 할 일: CHECK 줄 확인, 사용자 확인 후보를 PROGRESS.md에 모으기, 다른 단원을 가리키는 번호(Ⅱ-11 등) 메모.

## 합치기 (나눠 쓴 대단원)
1. 꼭지 전용 클래스·SVG id 겹침 검사(두 폴더 `<style>` 클래스 중 style06.css에 없는 것의 교집합 = 0, `id="…"` 교집합 = 0).
2. `cp U3b/*.html U3/`, U3b/정답.md의 표 행(머리줄 제외)을 U3/정답.md 뒤에 이어 붙임 → 행 수 = 앞 + 뒤.
3. `mv U3b manuscript/_보관/U3b_합치기전` (지우지 않음). `python3 tools/build.py U3` → CHECK:OK.

## 한 권
1. `python3 -E tools/cover.py --motif <grid|bits|path>` → 겉표지, `design/표지/cover.png`를 열어 본다.
2. `python3 -E tools/book.py > work/book.log` (파이프로 grep하다 실패하면 빌드가 끊기므로 로그 파일로)
   - 단원마다 `[U1] CHECK:OK FREE:…`, `[F0]` 차례, `[A] 넘친 단 수: 0`, `BOOK … N 쪽`
   - `!! U3 시작 쪽 … (기대 …)` 가 나오면 unit.txt 시작 쪽이 어긋난 것
3. 직접 보기: 차례 3~4, 나눠 쓴 대단원의 이음매 펼침면, 개념 지도·마무리, 정답 첫 펼침면, 대표 예제 한두 개 손계산.
4. 다른 단원을 가리키는 번호가 실제 꼭지 제목과 맞는지(`grep -oh 'Ⅱ-[0-9]*' manuscript/U*/*.html`).
5. PDF를 사용자에게 보내고(Remote Control이면 SendUserFile), 사용자 확인 목록을 번호로 묻는다.

## 하지 말 것
- 작업자가 `tools/`·`docs/`·다른 단원을 고치게 하지 않는다(수식 명령 추가 등은 총괄이).
- 교과서 문제·그림·코드를 옮기지 않는다(숫자·상황·변수를 바꿔 새로 만든다).
- 실행하지 않은 코드의 결과, 확인하지 않은 교과서 오류를 싣지 않는다.
