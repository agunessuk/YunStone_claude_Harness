"""개념서 원고 → 06안 양식 미리보기 HTML/PDF/펼침면 PNG.

사용: python3 tools/build.py U1
- 원고: manuscript/<단원>/unit.txt (첫 줄: 대단원명, 둘째 줄: 시작 쪽 번호) + *.html (파일 이름 순서)
- 꼭지 파일: <meta kind="topic" num="01" title="" sub="" ref=""> + <div class="L">…</div> + <div class="R">…</div>
- 자유 쪽 파일: <meta kind="free" foot="쪽 아래 글"> + <div class="P">…</div> 여러 개
- 수식: $...$ (본문 안), $$...$$ (가운데 줄). 지원 명령은 아래 CMDS, \\frac, \\sqrt, \\mat, \\cases, \\text, _, ^
출력: output/preview/<단원>.html, output/<단원>_미리보기.pdf, output/preview/<단원>_펼침_XX.png
"""
import re, sys, os, shutil, subprocess, pathlib, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _find_chrome():
    """크롬(없으면 엣지·크로미움). 환경 변수 CHROME 이 있으면 그것을 쓴다."""
    cands = [os.environ.get('CHROME', ''),
             '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
             '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
             r'C:\Program Files\Google\Chrome\Application\chrome.exe',
             r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
             os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
             r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
             r'C:\Program Files\Microsoft\Edge\Application\msedge.exe']
    cands += [shutil.which(n) or '' for n in ('google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge')]
    return next((c for c in cands if c and os.path.isfile(c)), None)

CHROME = _find_chrome()


def rd(p):
    with open(p, encoding='utf-8') as f: return f.read()


def wr(p, s):
    with open(p, 'w', encoding='utf-8') as f: f.write(s)


def url(p):
    return pathlib.Path(p).resolve().as_uri()

# ---------- 수식 ----------
CMDS = {
    'ge': '≥', 'le': '≤', 'ne': '≠', 'times': '×', 'cdots': '⋯', 'ldots': '…', 'lor': '∨', 'land': '∧',
    'oplus': '⊕', 'sim': '∼', 'supset': '⊃', 'subset': '⊂', 'to': '→', 'leftarrow': '←', 'cdot': '·',
    'pm': '±', 'infty': '∞', 'in': '∈', 'cup': '∪', 'cap': '∩', 'therefore': '∴', 'quad': '&emsp;',
    ',': '&thinsp;', ' ': '&nbsp;', 'lt': '&lt;', 'gt': '&gt;', 'alpha': '<i>α</i>', 'neq': '≠',
    '{': '{', '}': '}', 'Rightarrow': '⇒', 'circ': '∘', 'prime': '′', 'emptyset': '∅', 'sum': '∑',
    'log': '<span class="tx">log</span>&thinsp;', 'lvert': '|', 'rvert': '|', 'mid': ' | ', '|': '‖',
    'circledast': '⊛', 'approx': '≈', 'varepsilon': '<i>ε</i>', 'epsilon': '<i>ε</i>', 'eta': '<i>η</i>',
    'theta': '<i>θ</i>', 'Delta': 'Δ', 'sigma': '<i>σ</i>', 'mu': '<i>μ</i>', 'lambda': '<i>λ</i>',
    'beta': '<i>β</i>', 'vdots': '⋮', 'ddots': '⋱', 'dots': '…', 'leftrightarrow': '↔', 'div': '÷',
    'left': '', 'right': '', 'neg': '¬', 'cong': '≅', 'perp': '⊥', 'angle': '∠', 'triangle': '△',
}

def _group(s, i):
    """s[i]=='{' 이면 짝 맞는 } 까지 내용과 다음 위치."""
    assert s[i] == '{', s[i:i+20]
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return s[i+1:j], j + 1
    raise ValueError('괄호 짝 없음: ' + s[i:i+40])

def _arg(s, i):
    while i < len(s) and s[i] == ' ': i += 1
    if s[i] == '{': return _group(s, i)
    if s[i] == '\\':
        m = re.match(r'\\([A-Za-z]+|.)', s[i:]); return s[i:i+m.end()], i + m.end()
    return s[i], i + 1

def _rows(body):
    return [[c.strip() for c in r.split('&')] for r in re.split(r'\\\\', body) if r.strip()]

def tex(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            m = re.match(r'\\([A-Za-z]+|.)', s[i:]); name = m.group(1); i += m.end()
            if name == 'frac':
                a, i = _arg(s, i); b, i = _arg(s, i)
                out.append(f'<span class="fr"><span>{tex(a)}</span><span>{tex(b)}</span></span>')
            elif name == 'sqrt':
                a, i = _arg(s, i); out.append(f'√<span class="sq">{tex(a)}</span>')
            elif name == 'text':
                a, i = _arg(s, i); out.append(f'<span class="tx">{a}</span>')
            elif name == 'mat':
                a, i = _arg(s, i); rows = _rows(a); n = max(len(r) for r in rows)
                cells = ''.join(f'<span>{tex(x)}</span>' for r in rows for x in r)
                out.append(f'<span class="mat"><span class="mg" style="grid-template-columns:repeat({n},auto)">{cells}</span></span>')
            elif name == 'cases':
                a, i = _arg(s, i); rows = _rows(a)
                cells = ''.join(f'<span>{tex(r[0])}</span><span class="cc">{tex(r[1]) if len(r) > 1 else ""}</span>' for r in rows)
                out.append(f'<span class="cases"><span class="cg">{cells}</span></span>')
            elif name == 'mathrm':
                a, i = _arg(s, i); out.append(f'<span class="tx">{a}</span>')
            elif name == 'vec':
                a, i = _arg(s, i); out.append(f'<span class="vec">{tex(a)}</span>')
            elif name in ('bar', 'overline'):
                a, i = _arg(s, i); out.append(f'<span class="ovl">{tex(a)}</span>')
            elif name == 'hat':
                a, i = _arg(s, i); out.append(f'<span class="hat">{tex(a)}</span>')
            elif name == 'lim':
                if i < len(s) and s[i] == '_':
                    a, i = _arg(s, i + 1)
                    out.append(f'<span class="lim"><span class="tx">lim</span><span class="lu">{tex(a)}</span></span>')
                else:
                    out.append('<span class="tx">lim</span>')
            elif name == 'hl':
                a, i = _arg(s, i); out.append(f'<span class="hlv">{tex(a)}</span>')
            elif name in CMDS:
                out.append(CMDS[name])
            else:
                raise ValueError('모르는 수식 명령: \\' + name)
        elif c in '_^':
            a, i = _arg(s, i + 1); tag = 'sub' if c == '_' else 'sup'
            out.append(f'<{tag}>{tex(a)}</{tag}>')
        elif c == '{':
            a, i = _group(s, i); out.append(tex(a))
        elif c.isalpha() and c.isascii():
            out.append(f'<i>{c}</i>'); i += 1
        elif c == '-':
            out.append('−'); i += 1
        elif c in '=<>+':
            sym = {'=': '=', '<': '&lt;', '>': '&gt;', '+': '+'}[c]
            out.append(f'<span class="op">{sym}</span>'); i += 1
        else:
            out.append(c); i += 1
    return ''.join(out)

def math(text):
    text = re.sub(r'\$\$(.+?)\$\$', lambda m: f'<div class="eq"><span class="mx">{tex(m.group(1))}</span></div>', text, flags=re.S)
    text = re.sub(r'\$(.+?)\$', lambda m: f'<span class="mx">{tex(m.group(1))}</span>', text, flags=re.S)
    return text

# ---------- 쪽 조립 ----------
def meta(src):
    m = re.search(r'<meta\s+([^>]*)>', src)
    return dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))

def block(src, cls):
    """<div class="cls"> ... </div> 최상위 블록들(중첩 div 처리)."""
    res, pos = [], 0
    opener = f'<div class="{cls}">'
    while True:
        i = src.find(opener, pos)
        if i < 0: return res
        d, j = 0, i
        for m in re.finditer(r'<div\b|</div>', src[i:]):
            d += 1 if m.group(0).startswith('<div') else -1
            if d == 0:
                j = i + m.end(); break
        res.append(src[i + len(opener):j - 6]); pos = j

def build(unit):
    mdir = os.path.join(ROOT, 'manuscript', unit)
    unit_name, start = rd(os.path.join(mdir, 'unit.txt')).split('\n')[:2]
    pno = int(start)
    pages = []
    for fn in sorted(f for f in os.listdir(mdir) if f.endswith('.html')):
        src = rd(os.path.join(mdir, fn))
        mt = meta(src)
        if mt['kind'] == 'topic':
            L, R = block(src, 'L')[0], block(src, 'R')[0]
            assert pno % 2 == 0, f'{fn}: 꼭지가 홀수 쪽({pno})에서 시작함'
            head = f'''<header class="khead"><div class="unit">{unit_name}</div><div class="tbref">{mt["ref"]}</div>
<div class="knum">{mt["num"]}</div><div class="ttl"><h1>{math(mt["title"])}</h1></div><p class="ksub">{math(mt["sub"])}</p></header>'''
            pages.append(('left', head + math(L), f'<span class="pn">{pno}</span><span class="pu">{unit_name}</span>', fn))
            pages.append(('right', math(R), f'<span class="pu">{math(mt["title"])}</span><span class="pn">{pno+1}</span>', fn))
            pno += 2
        else:
            for P in block(src, 'P'):
                side = 'left' if pno % 2 == 0 else 'right'
                foot = mt.get('foot', unit_name)
                pf = f'<span class="pn">{pno}</span><span class="pu">{foot}</span>' if side == 'left' else f'<span class="pu">{foot}</span><span class="pn">{pno}</span>'
                pages.append((side, math(P), pf, fn)); pno += 1
    css = rd(os.path.join(ROOT, 'tools', 'style06.css'))
    body = ''.join(f'<section class="page {s} {"k-"+f.split(".")[0]}" data-src="{f}">{c}<footer class="pf">{pf}</footer></section>' for s, c, pf, f in pages)
    check = '''<script>
window.addEventListener('load',()=>{const bad=[];document.querySelectorAll('.page').forEach(p=>{
if(p.querySelector('.fullbleed')){p.dataset.free='표지';return;}
const pb=p.getBoundingClientRect(); const f=p.querySelector('.pf').getBoundingClientRect();
let mx=0; p.querySelectorAll(':scope > *:not(.pf)').forEach(e=>{mx=Math.max(mx,e.getBoundingClientRect().bottom)});
p.querySelectorAll('*').forEach(e=>{if(e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflow==='hidden')bad.push(p.dataset.src+':가로넘침')});
if(mx>f.top-4)bad.push(p.querySelector('.pf .pn').textContent+'쪽('+p.dataset.src+') 넘침 '+Math.round((mx-f.top)/3.78)+'mm');
else p.dataset.free=Math.round((f.top-mx)/3.78);});
document.title='CHECK:'+(bad.join(' | ')||'OK')+' FREE:'+[...document.querySelectorAll('.page')].map(p=>p.querySelector('.pf .pn').textContent+'='+(p.dataset.free||'X')).join(',');});
</script>'''
    out_html = os.path.join(ROOT, 'output', 'preview', f'{unit}.html')
    os.makedirs(os.path.dirname(out_html), exist_ok=True)
    wr(out_html, f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{unit}</title><style>{css}</style></head><body>{body}{check}</body></html>')
    return out_html, len(pages)

def chrome(*args):
    if not CHROME: raise SystemExit('크롬(또는 엣지)을 찾지 못했습니다. 환경 변수 CHROME 에 실행 파일 경로를 넣어 주세요.')
    return subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', *args],
                          capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)

if __name__ == '__main__':
    unit = sys.argv[1]
    out_html, n = build(unit)
    u = url(out_html)
    dom = chrome('--virtual-time-budget=3000', '--window-size=711,972', '--dump-dom', u).stdout
    print(re.search(r'<title>(.*?)</title>', dom, re.S).group(1))
    pdf = os.path.join(ROOT, 'output', f'{unit}_미리보기.pdf')
    chrome('--no-pdf-header-footer', f'--print-to-pdf={pdf}', u)
    print('PDF', pdf, n, '쪽')
