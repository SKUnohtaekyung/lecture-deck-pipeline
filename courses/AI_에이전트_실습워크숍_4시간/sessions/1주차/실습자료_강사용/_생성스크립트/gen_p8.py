# -*- coding: utf-8 -*-
"""실습 7(내부 ID P8) · 강의 교안 실습 v4 — 덱을 먼저 만들고, 만들며 고른 것 · 고친 것을 마지막에 스킬로 뽑는다(2026-11-29 · plans/FRAME-실습7-교안스킬-v4/PLAN.md).
폴더: 품질기준.md · 제작방식_참고.md (templates/p8_v4/ 에서 복사). 제작방식_참고.md 는 사용자가 청할 때만 읽는 참고다. 스킬 폴더(.agents · .claude) · SKILL.md · references/ · memory/ 는 만들지 않는다.
참가자의 에이전트가 prd.md · 참고/ · design.md · 규칙후보.md · 강의덱.html 을 만든 뒤 C5에서 .agents/skills/lecture-deck/ 을 만든다.
v3 템플릿(스킬을 먼저 만드는 판)은 templates/p8_v3/ 에 그대로 둔다(이 스크립트는 읽지 않는다).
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
TPL = os.path.join(HERE, 'templates', 'p8_v4')
FILES = ('품질기준.md', '제작방식_참고.md')                  # 폴더와 zip에 들어가는 파일 전부(v4 · 2026-11-29 사용자 결정: md 둘 · 제작방식_참고는 사용자가 청할 때만 읽는 참고)
FORBID_EXT = ('.html', '.htm', '.js', '.css', '.svg', '.png', '.pdf')       # 완성 도구 · 코드 틀 · 그림 파일을 넣지 않는다
FORBID_TOP = ('.agents', '.claude', 'SKILL.md', 'references', 'memory')   # 참가자가 만들 것은 미리 넣지 않는다
TOTAL_LIMIT = 14 * 1024                                     # md 두 파일 합계 상한(바이트)


def read_tpl(path):
    """템플릿 md를 줄바꿈 LF로 읽는다(다른 실습 md와 같게 저장하려고)."""
    with open(path, encoding='utf-8-sig', newline=None) as f:
        return f.read()


def check(out):
    """금지 항목을 먼저 확인하고, 폴더에 md 두 파일만 있는지 · 크기 상한 안인지 단언한다. (파일 수, 바이트)를 돌려준다."""
    names = sorted(os.path.relpath(os.path.join(d, f), out).replace(os.sep, '/') for d, _, fs in os.walk(out) for f in fs)
    bad_ext = [n for n in names if n.lower().endswith(FORBID_EXT)]
    assert not bad_ext, '금지 확장자 파일이 들어 있다: %s' % bad_ext
    bad_top = [n for n in os.listdir(out) if n in FORBID_TOP]
    assert not bad_top, '미리 넣으면 안 되는 것이 있다: %s' % bad_top
    assert names == sorted(FILES), '파일이 md 두 개(품질기준 · 제작방식_참고)가 아니다: %s' % names
    total = sum(os.path.getsize(os.path.join(out, n)) for n in names)
    assert total <= TOTAL_LIMIT, 'md 두 파일 합계 %d바이트가 14KB를 넘는다' % total
    return len(names), total


def verify_zip(zip_path):
    """zip 항목이 폴더 이름 아래 다섯 파일뿐인지 확인하고 항목 수를 돌려준다."""
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    want = sorted('%s/%s' % (os.path.basename(OUT), f) for f in FILES)
    assert sorted(names) == want, 'zip 항목이 md 두 파일이 아니다: %s' % names
    return len(names)


def main():
    assert os.path.dirname(OUT) == BASE
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)                              # 이전 판의 파일이 남지 않게 폴더째 다시 만든다
    for name in FILES:
        write_text(os.path.join(OUT, name), read_tpl(os.path.join(TPL, name)))
    n_files, total = check(OUT)
    print('P8 v4 폴더 파일 %d개(md 합계 %.1f KB) · 스킬 폴더 0개 · 금지 확장자 0개' % (n_files, total / 1024))


if __name__ == '__main__':
    # 실습 7만 다시 만든다: 폴더 → zip. gen_all.py는 다른 실습 폴더까지 지우므로 쓰지 않는다.
    main()
    from gen_all import zip_dir
    zip_dir(OUT, OUT + '.zip')
    n = verify_zip(OUT + '.zip')
    print('zip %s.zip  파일 %d개  %.1f KB  (md 두 파일만 확인)' % (os.path.basename(OUT), n, os.path.getsize(OUT + '.zip') / 1024))
