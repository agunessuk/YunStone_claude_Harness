"""concept-book 스킬 시험. 실행: python tests/test_concept_book.py [--chrome]

붙잡아 두는 규칙:
- new_book.py: 빈 폴더에 도구·book.json·속표지·단원 unit.txt·양식 규칙·품질 기준을 만들고, 두 번 돌려도 덮어쓰지 않음
  (품질 기준 블록도 한 번만 붙음). 대단원 이름이 "Ⅰ 이름" 꼴이 아니면 멈춤. 예시 단원(--sample)은 U1 하나로 설정.
- build.py 수식: \\frac·\\mat·첨자·부등호가 HTML로 바뀌고, 모르는 명령은 오류로 멈춤.
- 예시 단원: 꼭지 meta(kind·num·title·ref), 정답.md 칸 수 4, 정답 행의 꼭지 번호가 꼭지 파일에 있음.
- --chrome 을 주면 크롬(엣지)으로 예시 단원을 실제로 조판해 CHECK:OK 인지 본다(PyMuPDF 불필요).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "skills", "concept-book")
NEW = os.path.join(SKILL, "scripts", "new_book.py")
sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

fails = 0


def check(cond, msg):
    global fails
    print(("OK  " if cond else "X   ") + msg)
    fails += not cond


def run(*args):
    return subprocess.run([sys.executable, NEW, *args], capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


# 1. 새 책 틀
T = tempfile.mkdtemp()
r = run(T, "--title", "정보", "--unit", "Ⅰ 컴퓨팅 시스템", "--unit", "Ⅱ 데이터", "--unit", "Ⅲ 알고리즘", "--brand", "OO학원")
check(r.returncode == 0, "new_book.py 실행 성공")
for rel in ["tools/build.py", "tools/book.py", "tools/spreads.py", "tools/cover.py", "tools/prep_textbook.py", "tools/style06.css",
            "book.json", "manuscript/F0/01_속표지.html", "manuscript/F0/unit.txt", "manuscript/U3/unit.txt",
            "docs/양식규칙.md", "docs/QUALITY_BAR.md"]:
    check(os.path.isfile(os.path.join(T, rel)), f"만든 파일: {rel}")
cfg = json.loads(rd(os.path.join(T, "book.json")))
check(cfg["units"] == ["U1", "U2", "U3"] and cfg["toc_split"]["unit"] == "Ⅱ", "book.json: 단원 3개, 차례 나눔은 가운데 대단원")
tp = rd(os.path.join(T, "manuscript", "F0", "01_속표지.html"))
check("{{" not in tp and "정보" in tp and "OO학원" in tp and "<!--AUTO-->" in tp, "속표지: 자리표시 채움, 범위 자동 칸 남김")
check(rd(os.path.join(T, "manuscript", "U2", "unit.txt")).startswith("Ⅱ 데이터\n"), "unit.txt: 대단원 이름")
# 다시 돌려도 덮어쓰지 않음
open(os.path.join(T, "book.json"), "a", encoding="utf-8").write(" ")
r2 = run(T, "--title", "다른 제목", "--unit", "Ⅰ 가")
check(rd(os.path.join(T, "book.json")).endswith(" ") and "건너뜀" in r2.stdout, "두 번째 실행: 있는 파일은 건너뜀")
check(rd(os.path.join(T, "docs", "QUALITY_BAR.md")).count("<!-- concept-book -->") == 1, "품질 기준 블록은 한 번만")
check(run(T, "--title", "x", "--unit", "컴퓨팅").returncode != 0, "대단원 이름 꼴이 틀리면 멈춤")

# 2. 수식
sys.path.insert(0, os.path.join(T, "tools"))
import build  # noqa: E402
h = build.math(r"$\frac{a}{b}+x_1\le \mat{1 & 2 \\ 3 & 4}$")
check('class="fr"' in h and "<sub>" in h and "≤" in h and 'class="mat"' in h, "수식: 분수·첨자·부등호·행렬")
try:
    build.math(r"$\nosuchcmd$"); check(False, "모르는 수식 명령은 오류")
except ValueError:
    check(True, "모르는 수식 명령은 오류")

# 3. 예시 단원
S = tempfile.mkdtemp()
check(run(S, "--title", "인공지능 수학", "--sample").returncode == 0, "--sample 실행 성공")
U = os.path.join(S, "manuscript", "U1")
nums = set()
for fn in sorted(os.listdir(U)):
    if fn.endswith(".html"):
        mt = build.meta(rd(os.path.join(U, fn)))
        if mt["kind"] == "topic":
            nums.add(mt["num"])
            check(all(k in mt for k in ("num", "title", "sub", "ref")), f"예시 {fn}: 꼭지 meta")
rows = [l for l in rd(os.path.join(U, "정답.md")).splitlines() if l.startswith("|")][2:]
check(rows and all(len(re.split(r"(?<!\\)\|", l.strip().strip("|"))) >= 4 for l in rows), "예시 정답.md: 4칸")
check({l.split("|")[1].strip() for l in rows} <= nums | {"마무리"}, "예시 정답.md: 꼭지 번호가 꼭지 파일과 맞음")

# 4. 실제 조판(선택)
if "--chrome" in sys.argv:
    b = subprocess.run([sys.executable, os.path.join(S, "tools", "build.py"), "U1"], capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    check(b.stdout.startswith("CHECK:OK"), "크롬 조판: 예시 단원 CHECK:OK — " + (b.stdout.splitlines() or [b.stderr[-200:]])[0][:60])

for d in (T, S):
    shutil.rmtree(d, ignore_errors=True)
print()
print("모두 통과" if not fails else f"실패 {fails}개")
sys.exit(1 if fails else 0)
