"""개념서 전체 미리보기 한 권 만들기.

사용: python3 -E tools/book.py
1. 각 단원 원고(manuscript/U1~U5)에서 꼭지 제목·쪽 번호를 모아 차례(manuscript/F0/02_차례.html)를 자동으로 만든다.
2. 앞부분(F0)과 각 단원을 build.py로 조판한다(넘침 검사 결과를 모두 출력).
3. 각 단원 정답.md(| 꼭지 | 문항 | 정답 | 풀이 요지 |)로 '정답과 풀이'를 만든다. 쪽 나눔은 브라우저에서 자동(2단).
4. 모두 이어 붙여 output/<book.json out_pdf> 를 만든다.
5. 속표지(F0/01_속표지.html)의 <!--AUTO-->…<!--/AUTO--> 사이 '범위·구성' 줄을 단원 정보로 채운다.
"""
import os, re, sys, subprocess
import fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

ROOT = build.ROOT
# 책마다 다른 값은 ROOT/book.json 에 둔다.
import json
rd, wr = build.rd, build.wr
_CFG = json.loads(rd(os.path.join(ROOT, 'book.json'))) if os.path.exists(os.path.join(ROOT, 'book.json')) else {}
UNITS = _CFG.get('units', ['U1'])
OUT_PDF = os.path.join(ROOT, 'output', _CFG.get('out_pdf', '개념서_전체_미리보기.pdf'))
FIRST_PAGE = _CFG.get('first_unit_page', 5)


def unit_info(u):
    d = os.path.join(ROOT, 'manuscript', u)
    name, start = rd(os.path.join(d, 'unit.txt')).split('\n')[:2]
    p = int(start); topics, extra = [], []
    for fn in sorted(f for f in os.listdir(d) if f.endswith('.html')):
        src = rd(os.path.join(d, fn)); mt = build.meta(src)
        if mt['kind'] == 'topic':
            topics.append(dict(num=mt['num'], title=mt['title'], ref=mt.get('ref', ''), page=p)); p += 2
        else:
            n = len(build.block(src, 'P'))
            if not fn.startswith('00'):
                label = re.sub(r'^\d+_|\.html$', '', fn).replace('개념지도', '개념 지도').replace('탐구정리', '탐구 정리').replace('마무리', '단원 마무리')
                extra.append((label, p))
            p += n
    return dict(id=u, name=name, start=int(start), end=p - 1, topics=topics, extra=extra)


def make_toc(infos, ans_start):
    rows = []
    for inf in infos:
        roman, title = inf['name'].split(' ', 1)
        rows.append(f'<div class="tu"><span class="tr">{roman}</span><span class="tn">{title}</span><span class="tp">{inf["start"]}</span></div>')
        for t in inf['topics']:
            ref = t['ref'].replace('교과서 ', '')
            rows.append(f'<div class="tt2"><b>{t["num"]}</b><span class="tn">{t["title"]}</span><span class="tref">{ref}</span><span class="tp">{t["page"]}</span></div>')
        if inf['extra']:
            lab = ' · '.join(f'{l} {p}' for l, p in inf['extra'])
            rows.append(f'<div class="tt2 sub"><b></b><span class="tn">{lab}</span><span class="tref"></span><span class="tp"></span></div>')
    rows.append(f'<div class="tu"><span class="tr"></span><span class="tn">정답과 풀이</span><span class="tp">{ans_start}</span></div>')
    # 대단원 경계에서 두 쪽으로 나눈다(Ⅰ~Ⅱ / Ⅲ~)
    sp = _CFG.get('toc_split', {'unit': 'Ⅲ', 'extra': 5})  # 차례 2쪽 나눔: 이 대단원 머리줄 + extra줄까지 첫 쪽
    cut = next((i for i, r in enumerate(rows) if r.startswith('<div class="tu">') and sp['unit'] in r), len(rows))
    cut = min(cut + sp['extra'], len(rows))
    style = '''<style>
.toc2 .tu{display:flex;align-items:baseline;gap:3mm;margin:4.5mm 0 1mm;padding-bottom:1mm;border-bottom:1.5px solid #111}
.toc2 .tu:first-child{margin-top:2mm}
.toc2 .tu .tr{font-family:"Times New Roman",serif;font-size:17pt;font-weight:700;width:9mm}
.toc2 .tu .tn{font-family:"Gmarket Sans";font-weight:700;font-size:12pt;flex:1}
.toc2 .tu .tp{font-family:"Gmarket Sans";font-weight:700;font-size:11pt}
.toc2 .tt2{display:flex;align-items:baseline;gap:3mm;padding:.55mm 0;border-bottom:.5px solid #ddd;font-size:9pt}
.toc2 .tt2 b{font-family:"Gmarket Sans";width:9mm;text-align:right;color:#111}
.toc2 .tt2 .tn{flex:1}
.toc2 .tt2 .tref{font-size:7.8pt;color:#888}
.toc2 .tt2 .tp{width:8mm;text-align:right;font-weight:700}
.toc2 .tt2.sub .tn{color:#666;font-size:8.3pt}
</style>'''
    head = '<div class="ptitle"><span>차례</span></div>'
    html = ('<meta kind="free" foot="차례">\n<!-- 자동 생성(tools/book.py). 직접 고치지 말 것 -->\n'
            f'<div class="P">{style}{head}<div class="toc2">{"".join(rows[:cut])}</div></div>\n'
            f'<div class="P"><div class="toc2" style="margin-top:2mm">{"".join(rows[cut:])}</div></div>\n')
    wr(os.path.join(ROOT, 'manuscript', 'F0', '02_차례.html'), html)


TB = _CFG.get('tb', {})


def make_unit_table(infos, ans_start, ans_n=None):
    rows = ''.join(f'<tr><td style="text-align:left">{i["name"]}</td><td>{len(i["topics"])}</td><td>{i["start"]}~{i["end"]}</td><td>{TB.get(i["id"], "")}</td></tr>' for i in infos)
    tbl = ('<table class="tt" style="width:100%;margin:1mm 0 0"><thead><tr><th>대단원</th><th>꼭지 수</th><th>이 책 쪽</th><th>교과서 쪽</th></tr></thead>'
           f'<tbody>{rows}</tbody></table>')
    p = os.path.join(ROOT, 'manuscript', 'F0', '01_구성.html')
    if not os.path.exists(p): return  # '이 책의 구성' 쪽을 뺀 판
    s = rd(p)
    s = re.sub(r'<!--AUTO-->.*?<!--/AUTO-->', '<!--AUTO-->' + tbl + '<!--/AUTO-->', s, flags=re.S)
    wr(p, s)


def fill_title_page(infos):
    """속표지의 <!--AUTO-->…<!--/AUTO--> 를 '범위·구성' 두 줄로 채운다."""
    p = os.path.join(ROOT, 'manuscript', 'F0', '01_속표지.html')
    if not os.path.exists(p): return
    s = rd(p)
    if '<!--AUTO-->' not in s: return
    n = sum(len(i['topics']) for i in infos)
    rng = infos[0]['name'] if len(infos) == 1 else f"{infos[0]['name']} ~ {infos[-1]['name']}"
    auto = (f'<div><b>범위</b>{rng}</div>'
            f'<div><b>구성</b>{n}꼭지 · 꼭지마다 펼침 2쪽 (개념 → 대표 예제 → 확인 문제)</div>')
    wr(p, re.sub(r'<!--AUTO-->.*?<!--/AUTO-->', '<!--AUTO-->' + auto + '<!--/AUTO-->', s, flags=re.S))


def split_row(line):
    """| a | b | 를 칸으로. $...$ 안의 | 는 칸 구분으로 보지 않는다."""
    cells, cur, inm = [], '', False
    for ch in line.strip().strip('|'):
        if ch == '$': inm = not inm
        if ch == '|' and not inm:
            cells.append(cur.strip()); cur = ''
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


def make_answers(infos, start):
    blocks = []
    for inf in infos:
        md = os.path.join(ROOT, 'manuscript', inf['id'], '정답.md')
        titles = {t['num']: t['title'] for t in inf['topics']}
        rows = [split_row(l) for l in rd(md).splitlines() if l.startswith('|')][2:]
        first_unit = True; last_grp = None
        for r in rows:
            r += [''] * (4 - len(r))
            grp, q, ans, sol = r[:4]
            head = ''
            if first_unit:
                head += f'<div class="au">{inf["name"]}</div>'; first_unit = False
            if grp != last_grp:
                gt = f'<b>{grp}</b> {titles[grp]}' if grp in titles else f'<b>{"단원 마무리" if grp == "마무리" else grp}</b>'
                head += f'<div class="ag">{gt}</div>'; last_grp = grp
            qn = q.replace('확인 ', '')
            ex = ' ex' if ans.startswith('(예시)') else ''
            body = f'<span class="aq">{qn}</span><span class="aa{ex}">{ans}</span>'
            if sol: body += f'<span class="as">{sol}</span>'
            blocks.append(f'<div class="ab">{head}<div class="ai">{body}</div></div>')
    css = rd(os.path.join(ROOT, 'tools', 'style06.css'))
    extra = '''
.apage{display:flex;flex-direction:column}
.acols{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;column-gap:7mm;margin-bottom:3mm}
.acol{overflow:hidden;font-size:8.2pt;line-height:1.55}
.acol + .acol{border-left:.5px solid #ccc;padding-left:7mm;margin-left:-3.5mm}
.au{font-family:"Gmarket Sans";font-weight:700;font-size:10.5pt;margin:0 0 1.5mm;padding:1mm 0 1mm;border-bottom:1.5px solid #111}
.ab:not(:first-child) .au{margin-top:4mm}
.ag{font-weight:700;font-size:8.6pt;margin:2.6mm 0 1mm}
.ag b{display:inline-block;background:#111;color:#fff;font-family:"Gmarket Sans";font-size:7.4pt;padding:.2mm 1.3mm;margin-right:1.2mm}
.ai{display:grid;grid-template-columns:5.5mm 1fr;padding:.7mm 0;border-bottom:.4px dotted #ccc}
.aq{font-weight:700}
.aa{font-weight:700}
.aa.ex{font-weight:400}
.as{grid-column:2;color:#444}
'''
    src = ''.join(build.math(b) for b in blocks)
    js = '''<script>
const SRC=[...document.querySelectorAll('#src > .ab')];let pno=%d;
function newPage(){const s=document.createElement('section');const side=pno%%2?'right':'left';
s.className='page apage '+side;s.innerHTML=(pno===%d?'<div class="ptitle"><span>정답과 풀이</span></div>':'')+
'<div class="acols"><div class="acol"></div><div class="acol"></div></div>'+
'<footer class="pf">'+(side==='left'?'<span class="pn">'+pno+'</span><span class="pu">정답과 풀이</span>':'<span class="pu">정답과 풀이</span><span class="pn">'+pno+'</span>')+'</footer>';
document.getElementById('book').appendChild(s);pno++;return [...s.querySelectorAll('.acol')];}
let cols=newPage(),ci=0;
for(const b of SRC){cols[ci].appendChild(b);
 if(cols[ci].scrollHeight>cols[ci].clientHeight+1){
  if(cols[ci].children.length===1){continue;}
  ci++; if(ci>1){cols=newPage();ci=0;} cols[ci].appendChild(b);}}
document.getElementById('src').remove();
const ov=[...document.querySelectorAll('.acol')].filter(c=>c.scrollHeight>c.clientHeight+1).length;
document.title='ANSWER_PAGES:'+document.querySelectorAll('.page').length+' OVERFLOW_COLS:'+ov;
</script>''' % (start, start)
    path = os.path.join(ROOT, 'output', 'preview', 'A.html')
    wr(path, f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>A</title><style>{css}{extra}</style></head>'
                          f'<body><div id="book"></div><div id="src" style="width:68mm;font-size:8.2pt">{src}</div>{js}</body></html>')
    u = build.url(path)
    dom = build.chrome('--virtual-time-budget=3000', '--window-size=711,972', '--dump-dom', u).stdout
    n = int(re.search(r'ANSWER_PAGES:(\d+)', dom).group(1))
    print('[A] 넘친 단 수:', re.search(r'OVERFLOW_COLS:(\d+)', dom).group(1))
    pdf = os.path.join(ROOT, 'output', 'A_미리보기.pdf')
    build.chrome('--virtual-time-budget=3000', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', u)
    return pdf, n


def run_build(u):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build.py'), u], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    line = (r.stdout.splitlines() or [r.stderr.strip()[-300:]])[0]
    print(f'[{u}]', line[:400])
    if r.returncode: raise SystemExit(r.stderr)
    return os.path.join(ROOT, 'output', f'{u}_미리보기.pdf')


if __name__ == '__main__':
    units = sys.argv[1:] or UNITS  # 시험용: python3 -E tools/book.py U1
    infos = [unit_info(u) for u in units]
    # 쪽 번호 이어짐 검사
    exp = FIRST_PAGE
    for inf in infos:
        if inf['start'] != exp: print(f'!! {inf["id"]} 시작 쪽 {inf["start"]} (기대 {exp})')
        exp = inf['end'] + 1
    ans_start = exp
    make_toc(infos, ans_start)
    make_unit_table(infos, ans_start)
    fill_title_page(infos)
    pdfs = [run_build('F0')] + [run_build(i['id']) for i in infos]
    apdf, an = make_answers(infos, ans_start)
    print(f'[A] 정답과 풀이 {ans_start}~{ans_start + an - 1}쪽 ({an}쪽)')
    book = fitz.open()
    for p in pdfs + [apdf]:
        book.insert_pdf(fitz.open(p))
    if len(book) % 2:
        r = book[-1].rect; book.new_page(width=r.width, height=r.height)
        print('끝에 빈 쪽 1쪽 추가(짝수 맞춤)')
    book.save(OUT_PDF)
    print('BOOK', OUT_PDF, len(book), '쪽')
