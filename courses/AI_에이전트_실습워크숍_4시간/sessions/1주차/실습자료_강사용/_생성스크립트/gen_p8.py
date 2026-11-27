# -*- coding: utf-8 -*-
"""실습 7(내부 ID P8) · 강의 교안 스킬을 만드는 실습 v3 — 준비물 폴더에는 md 네 파일뿐이다(스킬은 참가자가 에이전트와 함께 오늘 만든다).
폴더: 품질기준.md · 규칙예시.md · 디자인시스템_틀.md · 디자인기준.md (templates/p8_v3/ 에서 복사). 스킬 폴더(.agents · .claude) · SKILL.md · references/ 는 만들지 않는다.
참가자의 에이전트가 .agents/skills/lecture-deck/SKILL.md 와 references/design-systems/ · memory/ 를 실습 중에 만든다.
기준 덱(10장 html)은 실습자료_강사용 쪽에 두며 이 폴더와 zip에 넣지 않는다(금지 확장자 검사가 막는다).
v2(스킬이 미리 들어 있던 판)의 원본은 실습자료_강사용/_archive/실습8_2판_2026-10-25/ 로 옮겼다(2026-10-25 · 이 스크립트는 읽지 않는다). 1판 폴더는 _archive/실습_1판_2026-10-21/ 에 있다.

한 줄 실행(실습 7만 다시 만든다 — 폴더 · zip):  python gen_p8.py"""
import os
import re
import shutil
import zipfile

from gen_common import BASE, write_text

OUT = os.path.join(BASE, '실습7_강의교안스킬')
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'templates', 'p8_v3')
FILES = ('품질기준.md', '규칙예시.md', '디자인시스템_틀.md', '디자인기준.md')   # 폴더와 zip에 들어가는 파일 전부
FORBID_EXT = ('.html', '.htm', '.js', '.css', '.svg', '.png', '.pdf')       # 완성 도구 · 코드 틀 · 그림 파일을 넣지 않는다
FORBID_TOP = ('.agents', '.claude', 'SKILL.md', 'references', 'memory')     # 참가자가 만들 것은 미리 넣지 않는다
STD_NAME = '디자인기준.md'
STD_LIMIT = 6 * 1024                                        # 디자인기준.md 상한(바이트)
TOTAL_LIMIT = 22 * 1024                                     # md 네 파일 합계 상한(바이트)
STD_SECTIONS = ('쓰는 때', '장마다 말 하나', '정보 모양별 배치', '레이아웃 가족 8',
                '그림보다 코드 시각화', '읽히는 크기와 색', '점검에서 세는 것')   # 디자인기준.md의 절 제목 7개(앞의 문서 소개용 `# ` 제목은 제외)
FAMILIES = ('제목', '한 문장', '개념+그림', '둘 견주기', '단계 흐름', '주석 화면', '격자', '큰 숫자·막대')   # 틀의 가족 표 8행


def read_tpl(path):
    """템플릿 md를 줄바꿈 LF로 읽는다(다른 실습 md와 같게 저장하려고)."""
    with open(path, encoding='utf-8-sig', newline=None) as f:
        return f.read()


def family_rows(text):
    """디자인시스템_틀.md의 「레이아웃 가족」 절 표에서 가족 이름 칸(머리줄 · 구분줄 제외)을 순서대로 돌려준다."""
    m = re.search(r'^## 레이아웃 가족\s*$(.*?)(?=^## )', text, re.S | re.M)
    assert m, '디자인시스템_틀.md에 「레이아웃 가족」 절이 없다'
    rows = []
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.strip().startswith('|') and len(cells) >= 2 and cells[0] not in ('가족',) and not set(cells[0]) <= set('-: '):
            rows.append(cells[0])
    return rows


def check(out):
    """금지 항목(html · js · css · svg · png · pdf · 스킬 자리)을 먼저 확인하고, 폴더에 FILES 네 개만 있는지 확인한다.
    이어서 디자인기준.md 크기 · 합계 크기 · 절 제목 7개 · 틀의 가족 표 8행을 단언한다.
    (전체 파일 수, 네 파일 바이트 합계)를 돌려준다."""
    names = sorted(os.path.relpath(os.path.join(d, f), out).replace(os.sep, '/') for d, _, fs in os.walk(out) for f in fs)
    bad_ext = [n for n in names if n.lower().endswith(FORBID_EXT)]
    assert not bad_ext, '금지 확장자(html · js · css · svg · png · pdf) 파일이 들어 있다: %s' % bad_ext
    top = os.listdir(out)
    bad_top = [n for n in top if n in FORBID_TOP]
    assert not bad_top, '미리 넣으면 안 되는 것이 있다: %s' % bad_top
    assert names == sorted(FILES), '파일이 네 개가 아니다: %s' % names
    sizes = {n: os.path.getsize(os.path.join(out, n)) for n in names}
    assert sizes[STD_NAME] <= STD_LIMIT, '%s가 %d바이트로 6KB를 넘는다' % (STD_NAME, sizes[STD_NAME])
    total = sum(sizes.values())
    assert total <= TOTAL_LIMIT, 'md 네 파일 합계 %d바이트가 22KB를 넘는다' % total
    std = read_tpl(os.path.join(out, STD_NAME))
    heads = re.findall(r'^## (.+?)\s*$', std, re.M)
    assert heads == list(STD_SECTIONS), '%s의 절 제목이 7개 기준과 다르다: %s' % (STD_NAME, heads)
    fam = family_rows(read_tpl(os.path.join(out, '디자인시스템_틀.md')))
    assert fam == list(FAMILIES), '디자인시스템_틀.md의 가족 표가 8행이 아니거나 이름이 다르다(%d행): %s' % (len(fam), fam)
    return len(names), total


def verify_zip(zip_path):
    """zip 항목이 폴더 이름 아래 네 파일뿐인지 확인하고 항목 수를 돌려준다."""
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    want = sorted('%s/%s' % (os.path.basename(OUT), f) for f in FILES)
    assert sorted(names) == want, 'zip 항목이 네 파일이 아니다: %s' % names
    return len(names)


def main():
    assert os.path.dirname(OUT) == BASE
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)                              # 이전 판의 파일이 남지 않게 폴더째 다시 만든다
    for name in FILES:
        write_text(os.path.join(OUT, name), read_tpl(os.path.join(TPL, name)))
    n_files, total = check(OUT)
    std_kb = os.path.getsize(os.path.join(OUT, STD_NAME)) / 1024
    print('P8 v3 파일 %d개 · 스킬 폴더 0개 · 금지 확장자 0개 · 디자인기준.md %.1f KB(절 7개) · 가족 표 8행 · 에이전트 읽기 합계 %.1f KB(%s)' % (
        n_files, std_kb, total / 1024, ' + '.join(FILES)))


if __name__ == '__main__':
    # 실습 7만 다시 만든다: 폴더 → zip. gen_all.py는 다른 실습 폴더까지 지우므로 쓰지 않는다.
    main()
    from gen_all import zip_dir
    zip_dir(OUT, OUT + '.zip')
    n = verify_zip(OUT + '.zip')
    print('zip %s.zip  파일 %d개  %.1f KB  (md 네 파일만 확인)' % (os.path.basename(OUT), n, os.path.getsize(OUT + '.zip') / 1024))
