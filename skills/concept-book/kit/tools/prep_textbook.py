"""교과서 PDF → 쪽 그림·글자 (검토·원고 작업용). 원본 PDF는 읽기만 한다.

사용: python3 -E tools/prep_textbook.py input/교과서.pdf [--dpi 150] [--two-up --first 2] [--offset 0]
- 기본: PDF 한 쪽 = 교과서 한 쪽.  work/pages/p###.jpg, work/text/p###.txt  (### = PDF 쪽 번호)
- --offset N : 인쇄 쪽 = PDF 쪽 - N 일 때, 파일 이름을 인쇄 쪽 번호(t###)로도 만든다 → work/tb_img/t###.jpg, work/tb_text/t###.txt
- --two-up : PDF 한 장에 펼침 2쪽이 들어 있을 때 왼쪽·오른쪽으로 잘라 인쇄 쪽 단위(t###)로 저장.
             --first N = PDF 첫 장의 왼쪽 쪽 인쇄 번호(오른쪽은 N+1).
- 글자가 없는 스캔본(쪽마다 글자 수가 거의 0)이면 마지막에 알려 준다 → Mac은 tools/ocr.swift, Windows는 math-textbook 스킬의 pdf_render.ps1 -Ocr.
"""
import os, sys, argparse
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def save_txt(path, s):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf'); ap.add_argument('--dpi', type=int, default=150)
    ap.add_argument('--two-up', action='store_true'); ap.add_argument('--first', type=int, default=None)
    ap.add_argument('--offset', type=int, default=None)
    a = ap.parse_args()
    doc = fitz.open(a.pdf)
    w = lambda *p: os.makedirs(os.path.join(ROOT, 'work', *p), exist_ok=True) or os.path.join(ROOT, 'work', *p)
    pages, text = w('pages'), w('text')
    empty = 0
    for i, pg in enumerate(doc, 1):
        pg.get_pixmap(dpi=a.dpi).save(os.path.join(pages, f'p{i:03d}.jpg'))
        t = pg.get_text(); save_txt(os.path.join(text, f'p{i:03d}.txt'), t)
        empty += len(t.strip()) < 30
        if a.two_up or a.offset is not None:
            img, tt = w('tb_img'), w('tb_text')
            if a.two_up:
                first = a.first if a.first is not None else 0
                r = pg.rect; halves = [fitz.Rect(r.x0, r.y0, r.x0 + r.width / 2, r.y1), fitz.Rect(r.x0 + r.width / 2, r.y0, r.x1, r.y1)]
                for k, clip in enumerate(halves):
                    no = first + 2 * (i - 1) + k
                    pg.get_pixmap(dpi=a.dpi, clip=clip).save(os.path.join(img, f't{no:03d}.jpg'))
                    save_txt(os.path.join(tt, f't{no:03d}.txt'), pg.get_text(clip=clip))
            else:
                no = i - a.offset
                if no >= 1:
                    pg.get_pixmap(dpi=a.dpi).save(os.path.join(img, f't{no:03d}.jpg'))
                    save_txt(os.path.join(tt, f't{no:03d}.txt'), t)
    print(f'{len(doc)}쪽 → work/pages, work/text' + (' + work/tb_img, work/tb_text' if (a.two_up or a.offset is not None) else ''))
    if empty > len(doc) * 0.5:
        print(f'!! 글자가 거의 없는 쪽 {empty}/{len(doc)} — 스캔본으로 보임. 글자 인식(OCR)이 필요하다.')


if __name__ == '__main__':
    main()
