# -*- coding: utf-8 -*-
"""실습 6(슬라이드 내부 ID는 P7) · 3D 게임 키트 — 참가자는 틀 없이 에이전트와 처음부터 자기 장르의 3D 게임을 만든다(2026-11-28 개편).
폴더 「실습6_3D게임」: 품질기준.md · 만들기_참고.md — 정확히 이 둘(templates/p7_3d/ 에서 복사).
품질기준.md는 일하는 순서 · 인터뷰 · 바꾸지 않는 것(2단계에서 AGENTS.md로 옮겨지고 지워진다).
만들기_참고.md는 three.js 불러오는 줄(0.187.0 · importmap 고정) · 기술에서 생각할 것 · 화면이 비면 · 출구(첫 판과 고칠 때만 읽는다).
완성 코드는 넣지 않는다. 계획 plans/FRAME-3D게임-개편/PLAN.md.

한 줄 실행(실습 6만 다시 만든다 — 폴더 · zip):  python gen_p7.py"""
import os
import re
import shutil

from gen_common import BASE, write_text

OUT = os.path.join(BASE, '실습6_3D게임')
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'templates', 'p7_3d')
ALWAYS = '품질기준.md'                          # AGENTS.md로 옮겨져 매번 읽힘
REF = '만들기_참고.md'                           # 첫 판 · 고칠 때만 읽힘
FILES = (ALWAYS, REF)
KB = 1024
LIMITS = {ALWAYS: 12 * KB, REF: 8 * KB}         # 품질기준 12KB — 사용자 답을 더한 AGENTS.md가 20KiB 안에 들게(모션 4차 21,789B 넘침 교훈)
THREE_VER = '0.187.0'                           # tmp 시험(2026-11-28): file:// 더블클릭 · Chrome · Edge · 오류 0


def read_tpl(path):
    """템플릿 md를 줄바꿈 LF로 읽는다(다른 실습 md와 같게 저장하려고)."""
    with open(path, encoding='utf-8-sig', newline=None) as f:
        return f.read()


def check(out):
    """폴더 구성 · 크기 · three.js 판 번호 · 완성 코드 없음을 단언한다. (파일 수, 크기 dict, 코드 블록 수)를 돌려준다."""
    names = sorted(f for _, _, fs in os.walk(out) for f in fs)
    assert names == sorted(FILES), '폴더 파일이 정확히 %s 둘이어야 한다: %s' % (list(FILES), names)
    assert sorted(os.listdir(out)) == sorted(FILES), '하위 폴더가 있다: %s' % os.listdir(out)
    size = {n: os.path.getsize(os.path.join(out, n)) for n in FILES}
    for n, lim in LIMITS.items():
        assert size[n] <= lim, '%s %d바이트가 한도 %d바이트를 넘는다' % (n, size[n], lim)
    text = {}
    for n in FILES:
        with open(os.path.join(out, n), 'rb') as f:
            raw = f.read()
        assert b'\r' not in raw, '%s에 CR이 있다(LF만 쓴다)' % n
        text[n] = raw.decode('utf-8')
    ref = text[REF]
    vers = set(re.findall(r'three@([0-9.]+)', ref))
    assert vers == {THREE_VER}, 'three.js 판 번호가 %s 하나여야 한다: %s' % (THREE_VER, sorted(vers))
    assert 'type="importmap"' in ref and 'type="module"' in ref, '불러오는 줄(importmap · module)이 없다'
    blocks = re.findall(r'```', ref)
    assert len(blocks) == 2, '만들기_참고.md 코드 블록은 불러오는 줄 하나뿐이어야 한다(완성 코드 금지): 울타리 %d개' % len(blocks)
    assert '```' not in text[ALWAYS], '품질기준.md에 코드 블록이 있다'
    for old in ('게임_틀', '모양모음', '규칙표', '점검판'):
        for n in FILES:
            assert old not in text[n], '%s에 옛 키트 낱말 「%s」가 남았다' % (n, old)
    return len(names), size, len(blocks) // 2


def main():
    assert os.path.dirname(OUT) == BASE
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)                       # 이전 판의 파일이 남지 않게 폴더째 다시 만든다
    for name in FILES:
        write_text(os.path.join(OUT, name), read_tpl(os.path.join(TPL, name)))
    n_files, size, n_code = check(OUT)
    print('P7 3D 게임 키트 파일 %d개 · 품질기준 %.1f KB(한도 12) · 만들기_참고 %.1f KB(한도 8) · three.js %s · 코드 블록 %d(불러오는 줄)' % (
        n_files, size[ALWAYS] / KB, size[REF] / KB, THREE_VER, n_code))


if __name__ == '__main__':
    # 실습 6만 다시 만든다: 폴더 → zip. gen_all.py는 다른 실습 폴더까지 지우므로 쓰지 않는다.
    main()
    from gen_all import zip_dir
    zip_dir(OUT, OUT + '.zip')
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print('zip 실습6_3D게임.zip  파일 %d개  %.0f KB' % (n, os.path.getsize(OUT + '.zip') / 1024))
