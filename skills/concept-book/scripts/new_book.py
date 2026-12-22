"""새 개념서 틀 만들기 — concept-book 스킬의 조판 도구·앞부분·설정을 프로젝트 폴더에 깐다.

사용:
  python3 new_book.py "<프로젝트 폴더>" --title "정보" --unit "Ⅰ 컴퓨팅 시스템" --unit "Ⅱ 데이터" ...
        [--kicker "고등학교 정보 · 내신 대비 개념서"] [--logo 로고.png] [--brand "학원 이름"]
        [--motif grid|bits|path] [--sample] [--force] [--dry-run]

- 이미 있는 파일은 덮어쓰지 않는다(--force 이면 tools/ 만 새 판으로 바꾼다. 원고·설정은 그대로).
- 표준 폴더(input·work·output·docs…)와 보호 목록은 new-project 스킬이 만든다. 이 스크립트를 그 뒤에 돌린다.
- --sample: 예시 대단원(인공지능 수학 Ⅰ, 7꼭지)을 manuscript/U1 에 넣고 book.json 단원을 U1 하나로 둔다.
  조판 도구가 이 컴퓨터에서 되는지 시험할 때만 쓴다. 실제 책에는 넣지 않는다.
"""
import os, sys, json, shutil, argparse

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(SKILL, 'kit')
ROMAN = 'ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ'

done = []


def put(path, text, dry, overwrite=False):
    if os.path.exists(path) and not overwrite:
        done.append(('건너뜀(있음)', path)); return
    done.append(('만듦' if not os.path.exists(path) else '바꿈', path))
    if dry: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def copy(src, dst, dry, overwrite=False):
    if os.path.exists(dst) and not overwrite:
        done.append(('건너뜀(있음)', dst)); return
    done.append(('복사' if not os.path.exists(dst) else '바꿈', dst))
    if dry: return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('proj'); ap.add_argument('--title', required=True)
    ap.add_argument('--unit', action='append', default=[], help='"Ⅰ 대단원명" (순서대로 여러 번)')
    ap.add_argument('--kicker'); ap.add_argument('--logo'); ap.add_argument('--brand', default='')
    ap.add_argument('--motif', default='grid', choices=['grid', 'bits', 'path'])
    ap.add_argument('--sample', action='store_true'); ap.add_argument('--force', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    P, dry = os.path.abspath(a.proj), a.dry_run
    if not os.path.isdir(P):
        sys.exit(f'프로젝트 폴더가 없습니다: {P}  (먼저 new-project 스킬로 만든다)')
    units = a.unit or (['Ⅰ 인공지능과 빅데이터'] if a.sample else [])
    if not units:
        sys.exit('--unit "Ⅰ 대단원명" 을 하나 이상 주세요(검토 전이면 대단원 이름만 먼저).')
    for u in units:
        if u.split(' ', 1)[0] not in ROMAN or ' ' not in u:
            sys.exit(f'대단원 이름은 "Ⅰ 이름" 꼴(로마 숫자 + 빈칸 + 이름)이어야 합니다: {u}')

    # 1. 조판 도구
    for fn in sorted(os.listdir(os.path.join(KIT, 'tools'))):
        copy(os.path.join(KIT, 'tools', fn), os.path.join(P, 'tools', fn), dry, overwrite=a.force)

    # 2. 로고
    logo_rel = None
    if a.logo:
        if not os.path.isfile(a.logo): sys.exit(f'로고 파일이 없습니다: {a.logo}')
        logo_rel = 'assets/logo/' + os.path.basename(a.logo)
        copy(a.logo, os.path.join(P, logo_rel), dry)
    kicker = a.kicker or f'고등학교 {a.title} · 내신 대비 개념서'

    # 3. 설정
    ids = [f'U{i+1}' for i in range(len(units))]
    mid = units[len(units) // 2].split(' ', 1)[0] if len(units) > 2 else units[-1].split(' ', 1)[0]
    cfg = {'title': a.title, 'kicker': kicker, 'brand': a.brand, 'logo': logo_rel, 'cover_motif': a.motif,
           'units': ['U1'] if a.sample else ids,
           'out_pdf': a.title.replace(' ', '') + '_개념서_전체_미리보기.pdf', 'first_unit_page': 5,
           'tb': {}, 'toc_split': {'unit': mid, 'extra': 5 if len(units) > 2 else 99}, 'unit_names': units}
    put(os.path.join(P, 'book.json'), json.dumps(cfg, ensure_ascii=False, indent=2) + '\n', dry)

    # 4. 앞부분: 속표지(범위·구성은 book.py 가 채움), F0 단원 정보. 겉표지는 tools/cover.py 가 만든다
    tp = open(os.path.join(KIT, 'F0', '01_속표지.html'), encoding='utf-8').read()
    logo_html = (f'<img src="../../{logo_rel}" alt="">' if logo_rel
                 else f'<span style="font-family:\'Gmarket Sans\';font-weight:700;font-size:15pt">{a.brand}</span>')
    tp = tp.replace('{{KICK}}', kicker).replace('{{TITLE}}', a.title).replace('{{LOGO_HTML}}', logo_html)
    put(os.path.join(P, 'manuscript', 'F0', '01_속표지.html'), tp, dry)
    put(os.path.join(P, 'manuscript', 'F0', 'unit.txt'), '앞부분\n1\n', dry)

    # 5. 대단원 폴더(시작 쪽은 목차를 정한 뒤 고친다. 0 = 아직 모름)
    if a.sample:
        src = os.path.join(SKILL, 'examples', 'unit_U1')
        for fn in sorted(os.listdir(src)):
            copy(os.path.join(src, fn), os.path.join(P, 'manuscript', 'U1', fn), dry)
    else:
        for uid, name in zip(ids, units):
            put(os.path.join(P, 'manuscript', uid, 'unit.txt'), f'{name}\n0\n', dry)

    # 6. 프로젝트 문서: 양식 규칙 사본, 품질 기준 추가
    copy(os.path.join(SKILL, 'references', 'design.md'), os.path.join(P, 'docs', '양식규칙.md'), dry)
    qb = os.path.join(P, 'docs', 'QUALITY_BAR.md')
    rules = open(os.path.join(SKILL, 'templates', 'QUALITY_BAR_개념서.md'), encoding='utf-8').read()
    if os.path.exists(qb):
        cur = open(qb, encoding='utf-8').read()
        if '<!-- concept-book -->' not in cur:
            done.append(('추가', qb))
            if not dry:
                with open(qb, 'a', encoding='utf-8') as f: f.write('\n' + rules)
        else:
            done.append(('건너뜀(있음)', qb))
    else:
        put(qb, '# QUALITY_BAR\n\n' + rules, dry)

    for k, p in done:
        print(f'{k:8} {os.path.relpath(p, P)}')
    print('\n(미리보기만 — 아무것도 바꾸지 않음)' if dry else '\n다음: 교과서 PDF를 input/에 두고 python3 -E tools/prep_textbook.py input/<교과서>.pdf → 검토·목차(A단계)')


if __name__ == '__main__':
    main()
