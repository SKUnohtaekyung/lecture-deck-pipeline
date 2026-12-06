# -*- coding: utf-8 -*-
"""실습 6(슬라이드 내부 ID는 P7) · 3D 달리기 게임 키트 — 참가자는 게임_틀.html 맨 위 설정 칸만 채워 자기 게임을 만든다.
폴더 「실습6_달리기게임」: 품질기준.md · 장르모음.md · 게임_틀.html · 모양모음.md — 정확히 이 넷(templates/p7_run/ 에서 복사).
문제은행 엑셀 · 퀴즈 자료는 없다. 강사 완성 예시는 완성예시/실습6_달리기게임.html 이고 이 스크립트가 만들지 않는다.
측정: python plans/모션품질-FRAME개편/tools/measure_game.py <게임.html> (저장소 루트에서)

한 줄 실행(실습 6만 다시 만든다 — 폴더 · zip):  python gen_p7.py"""
import os
import re
import shutil

from gen_common import BASE, write_text

OUT = os.path.join(BASE, '실습6_달리기게임')
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'templates', 'p7_run')
TEXTS = ('품질기준.md',)                       # 에이전트가 늘 읽는 md
EXTRA = ('장르모음.md', '게임_틀.html', '모양모음.md')  # 읽기 합계에 넣지 않고 폴더로 복사하는 파일(장르모음 · 모양모음은 필요한 절만 읽음)
FILES = TEXTS + EXTRA
FRAME = '게임_틀.html'
KB = 1024
READ_LIMIT = 15 * KB                           # 에이전트 읽기 합계 상한(AGENTS.md로 옮겨지므로 읽기 한도 32KiB에 여유)
LIMITS = {'품질기준.md': 13 * KB, '장르모음.md': 12 * KB, '모양모음.md': 8 * KB, FRAME: 48 * KB}
EDIT_LIMIT = 3 * KB                            # 고치는 칸(경계 두 줄 사이) 상한
START = '여기부터 고칩니다'.encode('utf-8')
END = '여기까지 고칩니다'.encode('utf-8')


def read_tpl(path):
    """템플릿 md를 줄바꿈 LF로 읽는다(다른 실습 md와 같게 저장하려고)."""
    with open(path, encoding='utf-8-sig', newline=None) as f:
        return f.read()


def check(out):
    """폴더 구성 · 크기 · 틀 경계 · 외부 주소를 단언한다. (파일 수, 읽기 합계, 틀 크기, 고치는 칸 크기)를 돌려준다."""
    names = sorted(f for _, _, fs in os.walk(out) for f in fs)
    assert names == sorted(FILES), '폴더 파일이 정확히 %s 넷이어야 한다: %s' % (list(FILES), names)
    assert sorted(os.listdir(out)) == sorted(FILES), '하위 폴더가 있다: %s' % os.listdir(out)
    size = {n: os.path.getsize(os.path.join(out, n)) for n in FILES}
    for n, lim in LIMITS.items():
        assert size[n] <= lim, '%s %d바이트가 한도 %d바이트를 넘는다' % (n, size[n], lim)
    read_total = sum(size[n] for n in TEXTS)
    assert read_total <= READ_LIMIT, '에이전트 읽기 합계 %d바이트가 15KB를 넘는다' % read_total
    with open(os.path.join(out, FRAME), 'rb') as f:
        data = f.read()
    assert data.count(START) == 1 and data.count(END) == 1, '경계 줄(여기부터 / 여기까지 고칩니다)은 각 한 번이어야 한다'
    a = data.index(START)
    b = data.index(END)
    assert a < b, '경계 줄 순서가 거꾸로다'
    edit = b - a
    assert edit <= EDIT_LIMIT, '고치는 칸 %d바이트가 3KB를 넘는다' % edit
    low = data.lower()
    assert b'<script src' not in low and b'http' not in low, '틀에 외부 스크립트 · 주소가 있다'
    assert re.search(rb'<script[^>]*\bsrc\s*=', low) is None, '틀에 script src가 있다'
    for n in TEXTS + ('장르모음.md', '모양모음.md'):
        with open(os.path.join(out, n), 'rb') as f:
            assert b'\r' not in f.read(), '%s에 CR이 있다(LF만 쓴다)' % n
    return len(names), read_total, size[FRAME], edit


def main():
    assert os.path.dirname(OUT) == BASE
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)                       # 이전 판의 파일이 남지 않게 폴더째 다시 만든다
    for name in TEXTS + ('모양모음.md',):
        write_text(os.path.join(OUT, name), read_tpl(os.path.join(TPL, name)))
    shutil.copyfile(os.path.join(TPL, FRAME), os.path.join(OUT, FRAME))   # 틀은 바이트 그대로(없으면 FileNotFoundError)
    n_files, read_total, frame, edit = check(OUT)
    print('P7 달리기 게임 키트 파일 %d개 · 에이전트 읽기 %.1f KB(품질기준) · 틀 %.1f KB · 고치는 칸 %.2f KB · 경계 줄 각 1번 · 외부 주소 0' % (
        n_files, read_total / KB, frame / KB, edit / KB))


if __name__ == '__main__':
    # 실습 6만 다시 만든다: 폴더 → zip. gen_all.py는 다른 실습 폴더까지 지우므로 쓰지 않는다.
    main()
    from gen_all import zip_dir
    zip_dir(OUT, OUT + '.zip')
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print('zip 실습6_달리기게임.zip  파일 %d개  %.0f KB' % (n, os.path.getsize(OUT + '.zip') / 1024))
