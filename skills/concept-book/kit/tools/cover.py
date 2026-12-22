"""겉표지 만들기 — 위쪽 격자 그림 + 큰 제목(형광펜) + 대단원 목록 + 로고.

사용: python3 -E tools/cover.py [--motif grid|bits|path]
- 제목·대단원·로고·윗줄 문구는 book.json(title, unit_names, logo, kicker, brand)에서 읽는다.
- 결과: manuscript/F0/00_겉표지.html (책에 들어가는 1쪽), design/표지/cover.png (확인용 그림)
- 그림은 과목에 맞게 고른다: grid(밝기 격자 + 3×3 창), bits(0·1 격자 + 1바이트 창), path(격자 위 탐색 경로).
  새 그림이 필요하면 MOTIFS에 함수를 하나 더 만든다. 노랑은 한 칸만, 나머지는 회색 단계.
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

ROOT = build.ROOT
CFG = json.loads(build.rd(os.path.join(ROOT, 'book.json')))
TITLE = CFG['title']
KICK = CFG.get('kicker', f'고등학교 {TITLE} · 내신 대비 개념서')
UNITS = [u.split(' ', 1) for u in CFG.get('unit_names', [])]
COLS, ROWS, C = 14, 10, 30


def logo_html(h_mm):
    lg = CFG.get('logo')
    if lg:
        return f'<img src="../../{lg}" style="height:{h_mm}mm;display:block" alt="">'
    return f'<span style="font-family:\'Gmarket Sans\';font-weight:700;font-size:14pt">{CFG.get("brand", "")}</span>'


def _cells(fn):
    s = []
    for r in range(ROWS):
        for k in range(COLS):
            g = int(238 - fn(k, r) * 205)
            s.append(f'<rect x="{k*C+1}" y="{r*C+1}" width="{C}" height="{C}" fill="rgb({g},{g},{g})" stroke="#fff" stroke-width="1.2"/>')
    return s


def motif_grid():
    """밝기 격자 + 3×3 창(합성곱·이미지 과목)."""
    s = _cells(lambda k, r: 0.5 + 0.5 * math.sin(k / 2.6 + r / 3.1) * math.cos(r / 2.9 - k / 5.2))
    s.append(f'<rect x="{8*C+1}" y="{3*C+1}" width="{3*C}" height="{3*C}" fill="none" stroke="#111" stroke-width="3"/>')
    s.append(f'<rect x="{9*C+1}" y="{4*C+1}" width="{C}" height="{C}" fill="#fff176" stroke="#111" stroke-width="1.5"/>')
    return s


def motif_bits():
    """0·1 격자 + 1바이트 창(정보·컴퓨터 과목)."""
    fn = lambda k, r: 0.5 + 0.5 * math.sin(k / 2.4 - r / 3.3) * math.cos(r / 3.7 + k / 6.0)
    s = _cells(fn)
    for r in range(ROWS):
        for k in range(COLS):
            g = int(238 - fn(k, r) * 205); bit = (k * 7 + r * 3 + (k * r) % 5) % 2
            s.append(f'<text x="{k*C+1+C/2}" y="{r*C+1+C*0.7}" font-family="Times New Roman" font-size="15" text-anchor="middle" fill="{"#fff" if g < 130 else "#111"}" opacity=".55">{bit}</text>')
    s.append(f'<rect x="{4*C+1}" y="{4*C+1}" width="{8*C}" height="{C}" fill="none" stroke="#111" stroke-width="3"/>')
    s.append(f'<rect x="{7*C+1}" y="{4*C+1}" width="{C}" height="{C}" fill="#fff176" stroke="#111" stroke-width="1.5"/>')
    s.append(f'<text x="{7*C+1+C/2}" y="{4*C+1+C*0.7}" font-family="Times New Roman" font-size="15" text-anchor="middle" fill="#111">1</text>')
    return s


def motif_path():
    """격자 위 탐색 경로, 목표 칸 노랑(탐색·알고리즘 과목)."""
    s = _cells(lambda k, r: 0.5 + 0.5 * math.cos(k / 3.0 + r / 2.2) * math.sin(r / 3.4 - k / 5.5))
    path = [(1, 1), (1, 2), (2, 2), (3, 2), (3, 3), (3, 4), (4, 4), (5, 4), (6, 4), (6, 5), (6, 6), (7, 6), (8, 6), (9, 6), (9, 5), (10, 5), (11, 5)]
    gx, gy = path[-1]
    s.append(f'<rect x="{gx*C+1}" y="{gy*C+1}" width="{C}" height="{C}" fill="#fff176" stroke="#111" stroke-width="1.5"/>')
    s.append('<polyline points="' + ' '.join(f'{x*C+1+C/2},{y*C+1+C/2}' for x, y in path) + '" fill="none" stroke="#111" stroke-width="3" stroke-linejoin="round"/>')
    for x, y in path[:-1]:
        s.append(f'<circle cx="{x*C+1+C/2}" cy="{y*C+1+C/2}" r="4.5" fill="#fff" stroke="#111" stroke-width="2"/>')
    s.append(f'<circle cx="{path[0][0]*C+1+C/2}" cy="{path[0][1]*C+1+C/2}" r="7" fill="#111"/>')
    return s


MOTIFS = {'grid': motif_grid, 'bits': motif_bits, 'path': motif_path}

COMMON = '''
.fullbleed{position:absolute;inset:0;overflow:hidden}
.cv-kick{font-size:10.5pt;letter-spacing:.02em}
.cv-t{font-family:"Gmarket Sans";font-weight:700;line-height:1.16;letter-spacing:-.02em}
.cv-t span{background:linear-gradient(transparent 58%,#fff176 58%);padding:0 1mm}
.cv-units{font-size:9pt;line-height:1.95}
.cv-units b{font-family:"Times New Roman",serif;display:inline-block;width:8mm;font-size:10.5pt}
'''


def fragment(motif):
    svg = f'<svg width="100%" viewBox="0 0 {COLS*C+2} {ROWS*C+2}">' + ''.join(MOTIFS[motif]()) + '</svg>'
    units = '<div class="cv-units">' + ''.join(f'<div><b>{r}</b>{t}</div>' for r, t in UNITS) + '</div>'
    return f'''<div class="fullbleed c3"><style>
.c3{{background:#fff}}
.c3 .grid{{position:absolute;left:0;right:0;top:0;height:132mm;overflow:hidden}}
.c3 .grid svg{{display:block;width:100%}}
.c3 .txt{{position:absolute;left:20mm;right:20mm;top:146mm}}
.c3 .cv-kick{{color:#444}}
.c3 .cv-t{{font-size:40pt;margin-top:4mm}}
.c3 .bot{{position:absolute;left:20mm;right:20mm;bottom:18mm;display:flex;justify-content:space-between;align-items:flex-end;border-top:1.5px solid #111;padding-top:4mm}}
.c3 .cv-units{{columns:2;column-gap:8mm;width:112mm}}
</style>
<div class="grid">{svg}</div>
<div class="txt"><div class="cv-kick">{KICK}</div>
<div class="cv-t"><span>{TITLE}</span><br><span>개념 정리</span></div></div>
<div class="bot">{units}{logo_html(12)}</div>
</div>'''


if __name__ == '__main__':
    motif = sys.argv[sys.argv.index('--motif') + 1] if '--motif' in sys.argv else CFG.get('cover_motif', 'grid')
    frag = fragment(motif)
    out = os.path.join(ROOT, 'manuscript', 'F0', '00_겉표지.html')
    build.wr(out, '<meta kind="free" foot="">\n<!-- 겉표지: tools/cover.py 로 생성. 직접 고치지 말고 다시 생성 -->\n'
             f'<div class="P"><style>.k-00_겉표지 .pf{{visibility:hidden}}{COMMON}</style>{frag}</div>\n')
    d = os.path.join(ROOT, 'design', '표지'); os.makedirs(d, exist_ok=True)
    css = build.rd(os.path.join(ROOT, 'tools', 'style06.css'))
    # 확인용 그림은 output/preview 와 같은 깊이(design/표지)에 두어 로고 상대 경로가 맞게 한다
    h = os.path.join(d, 'cover.html')
    build.wr(h, f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{css}{COMMON}</style></head>'
             f'<body><section class="page right" style="padding:0">{frag}</section></body></html>')
    pdf = os.path.join(d, 'cover.pdf')
    build.chrome('--no-pdf-header-footer', f'--print-to-pdf={pdf}', build.url(h))
    try:
        import fitz
        fitz.open(pdf)[0].get_pixmap(dpi=100).save(os.path.join(d, 'cover.png')); os.remove(pdf)
        print('겉표지 →', out, '/ 확인 그림 →', os.path.join(d, 'cover.png'))
    except ImportError:
        print('겉표지 →', out, '/ 확인 PDF →', pdf, '(PyMuPDF가 없어 PNG는 생략)')
