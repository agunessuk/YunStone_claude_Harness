"""미리보기 PDF → 펼침면 PNG. 사용: python3 -E tools/spreads.py U1 [시작쪽번호] [dpi]
왼쪽(짝수) 쪽과 오른쪽(홀수) 쪽을 나란히 붙인다. 첫 쪽이 홀수 쪽이면 왼쪽을 비워 둔다."""
import sys, os, fitz
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
unit = sys.argv[1]
start = int(open(os.path.join(ROOT, 'manuscript', unit, 'unit.txt'), encoding='utf-8').read().split('\n')[1])
dpi = int(sys.argv[2]) if len(sys.argv) > 2 else 110
doc = fitz.open(os.path.join(ROOT, 'output', f'{unit}_미리보기.pdf'))
imgs = []
for p in doc:
    pm = p.get_pixmap(dpi=dpi)
    imgs.append(Image.frombytes('RGB', (pm.width, pm.height), pm.samples))
w, h = imgs[0].size
out = os.path.join(ROOT, 'output', 'preview'); os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.startswith(f'{unit}_펼침_'): os.remove(os.path.join(out, f))
pages = ([None] if start % 2 else []) + imgs
for k in range(0, len(pages), 2):
    pair = pages[k:k+2] + [None] * (2 - len(pages[k:k+2]))
    sp = Image.new('RGB', (2 * w + 6, h), '#d8d8d8')
    for i, im in enumerate(pair):
        if im: sp.paste(im, (i * (w + 6), 0))
    left_no = start - (start % 2) + k
    sp.save(os.path.join(out, f'{unit}_펼침_{left_no:03d}-{left_no+1:03d}.png'))
print(len(doc), '쪽 →', (len(pages) + 1) // 2, '펼침면')
