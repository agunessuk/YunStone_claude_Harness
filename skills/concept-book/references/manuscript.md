# 원고 형식 (manuscript/ 아래 HTML 조각)

견본: [../examples/unit_U1/](../examples/unit_U1/) (한 대단원 전체), [../examples/extra/](../examples/extra/) (표·반복 계산·코드·추적표).
새 작업자는 견본을 먼저 열어 보고 같은 꼴로 쓴다.

## 폴더
```
book.json                  제목·단원 목록·출력 이름·차례 나눔·교과서 쪽·로고·표지 그림
manuscript/F0/             앞부분: 00_겉표지.html(cover.py가 만듦) 01_속표지.html 02_차례.html(book.py가 만듦) unit.txt("앞부분\n1")
manuscript/U1/ … Un/       unit.txt + 00_도입.html + 01.html … NN.html + 90_개념지도.html + 91_마무리.html + 정답.md
```
- `unit.txt`: 첫 줄 `Ⅰ 대단원명`, 둘째 줄 도입 쪽 번호(홀수). 파일 이름 순서대로 쪽이 이어진다.
- 큰 대단원을 두 작업자가 나눌 때: 뒤쪽은 `manuscript/U2b/`(unit.txt 둘째 줄 = 뒤쪽 첫 꼭지 쪽, 짝수)에 꼭지 번호를 이어서(`13.html`…) 쓰고, 끝나면 U2로 복사·정답.md 행을 이어 붙인 뒤 U2b는 `_보관/`으로 옮긴다([workflow.md](workflow.md)).

## book.json
```json
{"title": "정보", "kicker": "고등학교 정보 · 내신 대비 개념서", "brand": "", "logo": "assets/logo/로고.png",
 "cover_motif": "bits", "units": ["U1","U2","U3","U4","U5"], "out_pdf": "정보_개념서_전체_미리보기.pdf",
 "first_unit_page": 5, "tb": {"U1": "8~35"}, "toc_split": {"unit": "Ⅲ", "extra": 11},
 "unit_names": ["Ⅰ 컴퓨팅 시스템", "Ⅱ 데이터"]}
```
- `toc_split`: 차례 첫 쪽에 이 대단원 머리줄 + extra줄까지. 3쪽 아래가 꽉 차면(FREE 0~2mm) extra를 1 줄인다.

## 꼭지 파일 (2쪽)
```html
<meta kind="topic" num="04" title="퍼셉트론으로 논리 연산 만들기" sub="한 줄 부제" ref="교과서 22~23쪽">
<div class="L"> …왼쪽 쪽… </div>
<div class="R"> …오른쪽 쪽… </div>
```
- `num` 두 자리. `ref`는 교과서 **인쇄** 쪽 번호. 꼭지는 반드시 짝수 쪽에서 시작(build.py가 검사).
- 꼭지 전용 CSS는 파일 안 `<style>`에, 클래스·SVG id는 단원 접두어로 고유하게(`.u3-…`, `id="u2-07a"`). 나눠 쓴 반쪽끼리 겹치지 않게.

## 자유 쪽 파일 (도입·개념 지도·마무리·앞부분)
```html
<meta kind="free" foot="쪽 아래 글(생략하면 대단원명)">
<div class="P"> …한 쪽… </div>  <div class="P"> …다음 쪽… </div>
```
- 도입: `<div class="intro"><div class="ino">Ⅰ</div><h1 class="ut">…</h1><p class="lead">…</p><div class="toc">…</div><div class="pre box">…</div></div>`
- 쪽 제목(개념 지도·단원 마무리): `<div class="ptitle"><span>개념 지도</span></div>`
- 마무리 문항: `<div class="review"><div class="lv">기본</div><ol>…</ol></div>`
- 쪽 머리·번호를 숨길 쪽(표지): `.k-<파일이름> .pf{visibility:hidden}` + `<div class="fullbleed">`

## 블록
| 쓰임 | 마크업 |
|---|---|
| 개념 소제목 | `<h2 class="sh"><b>개념</b> 한 줄 요지</h2>` |
| 형광펜 강조 | `<em>…</em>` |
| 표 | `<table class="tt">` (결론 칸 `<td class="y">`) |
| 그림 | `<figure><svg …>…</svg><figcaption>…</figcaption></figure>` — SVG는 직접 그린다 |
| 핵심 정리 | `<div class="keybox box"><div class="bt">핵심 정리</div>…</div>` |
| 대표 예제 | `<div class="example box"><div class="bt">대표 예제</div><p>문제</p><div class="sol"><div class="solt">풀이</div>…</div></div>` |
| 확인 문제 | `<div class="check box"><div class="bt">확인 문제</div><ol><li>…<div class="space" style="--s:10mm"></div></li></ol></div>` |
| 서술형 칩 | `<span class="tag">서술형</span>` (꼭지당 많아야 1개) |
| 보기 | `<div class="choices">…</div>`, 두 단 `<div class="cols">` |
| 교과서 체크 | `<div class="tbcheck box"><div class="bt">교과서 체크</div>…</div>` |
| 더 알아보기 | `<div class="more box"><div class="bt">더 알아보기</div>…</div>` |
| 공학 도구 활동 | `<div class="more box"><div class="bt">공학 도구 활동</div>…</div>` |

## 수식 (build.py가 HTML로 바꿈)
- `$…$` 본문, `$$…$$` 가운데 줄. `\frac{}{}`, `\sqrt{}`, `\mat{a & b \\ c & d}`, `\cases{…}`, `\text{}`, `\mathrm{}`, `\vec{}`, `\bar{}`, `\hat{}`, `\lim_{}`, `\hl{}`(노랑), `_`, `^`.
- 기호: `\ge \le \ne \times \cdot \cdots \to \in \cup \cap \sum \log \approx \pm \infty \theta \sigma \mu \lambda` 등(build.py CMDS).
- 모르는 명령은 빌드가 멈춘다. tools/를 고치지 말고 유니코드·HTML로 대신 쓰고 보고한다(총괄이 CMDS에 추가).

## 코드
- `<pre class="code">…</pre>` 코드, `<pre class="out">…</pre>` 실행 결과, `<code>…</code>` 본문 속 짧은 코드.
- `<` `>` `&` 는 `&lt;` `&gt;` `&amp;`. **코드 안에 `$` 금지**(수식으로 읽힘) → `&#36;`.
- 주석 `<span class="c"># …</span>`, 줄 번호 `<span class="ln">01</span>`.
- 한 블록 15줄 안팎. 들여쓰기 4칸, 콜론 앞 띄우지 않음(PEP 8) — 교과서와 다르면 첫 꼭지 교과서 체크로 한 번 안내하고, 띄어쓰기 자체를 답으로 삼는 '오류 찾기'는 만들지 않는다.
- 실행할 수 없는 라이브러리 코드(pandas·tensorflow 등)는 실어도 되지만 **실행 결과를 지어내지 않는다**(출력 블록 없이 구조 설명만).

## 정답.md
```
| 꼭지 | 문항 | 정답 | 풀이 요지 |
|---|---|---|---|
| 01 | 확인 1 | 23 | 입력이 1 늘 때 출력이 2씩 … |
| 마무리 | 01 | ③ | … |
```
- `|`로 시작하는 줄만 읽는다(앞의 머리줄 2개 제외). 표 칸 안에 `|` 금지($…$ 안은 괜찮음).
- 서술형 답은 `(예시)`로 시작(굵게 찍지 않음). 꼭지 번호가 meta num과 같아야 꼭지 제목이 붙는다.
