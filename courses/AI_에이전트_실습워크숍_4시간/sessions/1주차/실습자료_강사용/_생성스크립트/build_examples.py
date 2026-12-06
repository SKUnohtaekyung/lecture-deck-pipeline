# -*- coding: utf-8 -*-
"""강사용 완성 예시 HTML을 만든다 — templates/*.html 에 정답 데이터(_data/*.json)를 끼운다.
실행: python build_examples.py   (gen_all.py를 먼저 실행해 _data를 만들어 둔다)"""
import os

from gen_common import DATA, INST, ensure

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'templates')
OUT = ensure(os.path.join(INST, '완성예시'))
JOBS = [('p1.html', 'p1.json', '실습1_실행보드.html'), ('p2.html', 'p2.json', '실습2_세컨드브레인.html'),
        ('p3.html', 'p3.json', '실습3_응대센터.html'), ('p4.html', 'p4.json', '실습4_주간대시보드.html'),
        ('main.html', None, '메인과제_AI습관점검_index.html')]
# 2026-10-21: 실습 ⑤ v3 · ⑧ v2 · ⑨는 완성 도구 없이 학생이 처음부터 만든다(plans/FRAME-실습강화/P3-P4-P7-설계.md §0 F3).
# 그 완성 예시는 템플릿이 아니라 대리 시험 결과물을 완성예시/에 복사해 둔다. 1판 예시는 _archive/실습_1판_2026-10-21/완성예시/.
# 2026-11-28: ⑥ 3D 게임 개편 — 완성예시/실습6_3D게임_예시.html은 이전 키트의 달리기 게임 예시를 이름만 바꿔 둔 것이다(이 스크립트가 만들지 않음 · plans/FRAME-3D게임-개편/PLAN.md).


def main():
    base = open(os.path.join(TPL, 'base.css'), encoding='utf-8').read()
    for tpl, data, out in JOBS:
        src = os.path.join(TPL, tpl)
        if not os.path.exists(src):
            continue
        html = open(src, encoding='utf-8').read().replace('/*__BASE__*/', base)
        if data:
            html = html.replace('/*__DATA__*/', open(os.path.join(DATA, data), encoding='utf-8').read())
        with open(os.path.join(OUT, out), 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)
        print('완성예시/%s  %.0f KB' % (out, len(html.encode('utf-8')) / 1024))


if __name__ == '__main__':
    main()
