#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""달리기 게임 점검기 — 게임_틀.html 기반 게임이 손맛 하한을 넘는지 틀이 잰 숫자로 판정한다.

왜 있는가: ⑥ 3D 달리기 실습 키트는 참가자가 맨 위 설정만 고치고, 원근 · 루프 · 충돌 · 효과는 틀이 맡는다.
「게임이 잘 된다」를 말로 믿지 않고 숫자로 확인하려고, 틀의 점검 모드(?check=1&auto=1&seed=7)를
헤드리스 크롬으로 열어 자동 조종 30초가 끝날 때까지 기다린 뒤 window.점검결과 를 읽는다.
강사 · 제작자용 잣대다. 참가자 키트에는 들어가지 않는다.

쓰는 법(저장소 루트에서):
  python plans/모션품질-FRAME개편/tools/measure_game.py <게임.html> [--name 이름] [--template <게임_틀.html>]
  --shot <폴더>  측정이 끝난 뒤 따로 한 번 더 열어 시작 화면 · 달리는 화면을 PNG로 찍는다(측정값에는 영향 없음).

판정(설계_게임키트.md §3 · 게이트1.md G2):
  프레임      평균 50 이상 · 낮은 1% 30 이상
  입력지연    최대 100ms 이하(틀 안의 소프트웨어 지연만 — 키보드 · 화면 지연은 빠짐)
  사건        평균 0.5건/초 이상 · 사건 0인 1초 칸이 5초 넘게 이어지지 않음
  빠르기      30초 빠르기 ÷ 처음 ≥ 1.5
  첫위기      10초 이하
  효과        부딪힘 · 얻음마다 흔들림 · 입자 · 소리 중 2개 이상
  번쩍임      넓은 면 번쩍임 1초 3번 이하
  다시시작    끝나고 3초 이하
  콘솔오류    0건
  틀보존      「여기부터 고칩니다」 줄 위와 「여기까지 고칩니다」 줄부터 끝까지가 틀과 바이트로 같음
  외부주소    <script src · http 0건
  30초를 못 쟀거나 사건 0건 · 값이 없으면 「미판정」이다(통과로 세지 않는다).

출력: 항목별 값 줄 뒤에 RESULT name=… 통과=N 미달=N 미판정=N 한 줄.
종료코드: 0 전부 통과 · 1 미달 있음 · 2 미달 없이 미판정 있음.
필요: playwright(파이썬) · 크롬(아래 후보 경로 또는 --chrome).
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
DEFAULT_TEMPLATE = os.path.join(ROOT, 'courses', 'AI_에이전트_실습워크숍_4시간', 'sessions', '1주차', '실습자료_강사용',
                                '_생성스크립트', 'templates', 'p7_run', '게임_틀.html')
START = '여기부터 고칩니다'.encode('utf-8')
END = '여기까지 고칩니다'.encode('utf-8')
QUERY = '?check=1&auto=1&seed=7'


def find_chrome(given):
    for p in ([given] if given else []) + CHROME_CANDIDATES:
        if p and os.path.exists(p):
            return p
    return None


def split_parts(data):
    """(위 · 고치는 칸 · 아래)로 나눈다. 경계 줄이 정확히 한 번씩 없으면 None."""
    if data.count(START) != 1 or data.count(END) != 1:
        return None
    s = data.index(START)
    e = data.index(END)
    if e < s:
        return None
    s_line = data.rfind(b'\n', 0, s) + 1
    e_line = data.rfind(b'\n', 0, e) + 1
    return data[:s_line], data[s_line:e_line], data[e_line:]


def static_checks(path, template):
    data = Path(path).read_bytes()
    low = data.lower()
    info = {'파일KB': round(len(data) / 1024, 1),
            'script_src': low.count(b'<script src'),
            'http': low.count(b'http'),
            '경계': [data.count(START), data.count(END)]}
    parts = split_parts(data)
    info['칸KB'] = round(len(parts[1]) / 1024, 2) if parts else None
    same = None
    why = ''
    if not parts:
        why = '경계 줄이 정확히 한 번씩 있지 않다'
    elif not template or not os.path.exists(template):
        why = '틀 파일을 찾지 못했다'
    else:
        tparts = split_parts(Path(template).read_bytes())
        if not tparts:
            why = '틀 파일의 경계 줄이 정확히 한 번씩 있지 않다'
        else:
            # 줄바꿈만 다른 것(윈도우 편집기가 LF를 CRLF로 바꿈)은 틀을 고친 것으로 보지 않는다 — 대리 시험 2026-11-26에서 두 번 오판
            nl = lambda b: b.replace(b'\r\n', b'\n')
            same = (nl(parts[0]) == nl(tparts[0]) and nl(parts[2]) == nl(tparts[2]))
            if same and (parts[0] != tparts[0] or parts[2] != tparts[2]):
                why = '줄바꿈만 다름(CRLF)'
            if not same:
                why = '위 ' + ('같음' if parts[0] == tparts[0] else '다름') + ' · 아래 ' + ('같음' if parts[2] == tparts[2] else '다름')
            elif os.path.abspath(path) == os.path.abspath(template):
                why = '틀 자신'
    info['틀보존'] = same
    info['틀보존_이유'] = why
    return info


def run_browser(path, chrome, timeout_s, shot_dir):
    from playwright.sync_api import sync_playwright
    uri = Path(os.path.abspath(path)).as_uri()
    errors = []
    res = None
    err = ''
    with sync_playwright() as p:
        kw = {'headless': True}
        if chrome:
            kw['executable_path'] = chrome
        browser = p.chromium.launch(**kw)
        try:
            page = browser.new_page(viewport={'width': 1680, 'height': 720})
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(uri + QUERY)
            try:
                page.wait_for_function('() => window.점검결과 && window.점검결과.끝 === true', timeout=timeout_s * 1000, polling=500)
            except Exception as e:  # 시간 초과여도 그때까지의 값을 읽는다(판정은 미판정 쪽으로 간다)
                err = '끝 표시를 기다리다 멈춤: ' + type(e).__name__
            raw = page.evaluate('() => window.점검결과 ? JSON.stringify(window.점검결과) : null')
            res = json.loads(raw) if raw else None
            page.close()
            if shot_dir:
                os.makedirs(shot_dir, exist_ok=True)
                pg = browser.new_page(viewport={'width': 1280, 'height': 720})
                pg.goto(uri + '?seed=7')
                pg.wait_for_timeout(1200)
                pg.screenshot(path=os.path.join(shot_dir, 'title.png'))
                pg.goto(uri + '?auto=1&seed=7')
                prev = 0
                for sec in (5, 13, 24):
                    pg.wait_for_timeout(int((sec - prev) * 1000))
                    pg.screenshot(path=os.path.join(shot_dir, 'run_%02ds.png' % sec))
                    prev = sec
                pg.close()
        finally:
            browser.close()
    return res, errors, err


def judge(res, errors, st, browser_ok):
    rows = []

    def add(name, value, rule, verdict):
        rows.append((name, value, rule, verdict))

    def get(*keys):
        cur = res
        for k in keys:
            if not isinstance(cur, dict) or k not in cur:
                return None
            cur = cur[k]
        return cur

    measured = get('잰시간') or 0
    full = res is not None and measured >= 30

    fa, fl, fn = get('프레임', '평균'), get('프레임', '낮은1'), get('프레임', '개수') or 0
    v = '미판정' if (fa is None or fl is None or fn < 120) else ('통과' if fa >= 50 and fl >= 30 else '미달')
    add('프레임', '평균 %s · 낮은1%% %s (%s장 · 25ms 넘은 장 %s)' % (fa, fl, fn, get('프레임', '느림')), '평균≥50 · 낮은1%≥30', v)

    lm, lp, ln = get('입력지연', '최대'), get('입력지연', 'p95'), get('입력지연', '개수') or 0
    v = '미판정' if (lm is None or not ln) else ('통과' if lm <= 100 else '미달')
    add('입력지연', '최대 %sms · 95%% %sms (%s번)' % (lm, lp, ln), '최대≤100ms', v)

    ea, ez, et = get('사건', '평균'), get('사건', '빈칸최장'), get('사건', '합계') or 0
    kinds = get('사건', '종류') or {}
    v = '미판정' if (not full or not et or ea is None) else ('통과' if ea >= 0.5 and ez <= 5 else '미달')
    add('사건', '평균 %s건/초 · 빈칸최장 %s초 · 합계 %s %s' % (ea, ez, et, json.dumps(kinds, ensure_ascii=False)), '평균≥0.5 · 빈칸≤5초', v)

    sp = get('빠르기') or {}
    ratio = sp.get('배율')
    v = '미판정' if ratio is None else ('통과' if ratio >= 1.5 else '미달')
    add('빠르기', '%s → %s → %s → %s 칸/초 (×%s)' % (sp.get('초0'), sp.get('초10'), sp.get('초20'), sp.get('초30'), ratio), '30초÷처음≥1.5', v)

    cr = get('첫위기')
    if cr is not None:
        v = '통과' if cr <= 10 else '미달'
    else:
        v = '미달' if measured >= 10 else '미판정'
    add('첫위기', '%s초' % cr, '≤10초', v)

    fm = get('효과', '최소')
    v = '미판정' if fm is None else ('통과' if fm >= 2 else '미달')
    add('효과', '최소 %s (부딪힘 %s · 얻음 %s)' % (fm, get('효과', '부딪힘최소'), get('효과', '얻음최소')), '사건마다 2개 이상', v)

    fx = get('번쩍임', '일초최대')
    v = '미판정' if (not full or fx is None) else ('통과' if fx <= 3 else '미달')
    add('번쩍임', '1초 최대 %s번 (모두 %s번)' % (fx, get('번쩍임', '합계')), '1초 3번 이하', v)

    rs = get('다시시작')
    v = '미판정' if rs is None else ('통과' if rs <= 3 else '미달')
    add('다시시작', '%s초' % rs, '≤3초', v)

    v = '미판정' if not browser_ok else ('통과' if not errors else '미달')
    add('콘솔오류', '%d건' % len(errors) + ((' — ' + errors[0][:120]) if errors else ''), '0건', v)

    same = st['틀보존']
    v = '미판정' if same is None else ('통과' if same else '미달')
    add('틀보존', ('같음' if same else '다름' if same is False else '모름') + ((' (' + st['틀보존_이유'] + ')') if st['틀보존_이유'] else ''), '위 · 아래 바이트 같음', v)

    ext = st['script_src'] + st['http']
    add('외부주소', '<script src %d · http %d' % (st['script_src'], st['http']), '0건', '통과' if ext == 0 else '미달')
    return rows


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='달리기 게임 점검기')
    ap.add_argument('path')
    ap.add_argument('--name')
    ap.add_argument('--template', default=DEFAULT_TEMPLATE)
    ap.add_argument('--chrome')
    ap.add_argument('--timeout', type=int, default=90, help='끝 표시를 기다리는 최대 초')
    ap.add_argument('--shot', help='화면 PNG를 둘 폴더(저장소 tmp/ 안을 권장)')
    args = ap.parse_args()
    name = args.name or Path(args.path).stem
    if not os.path.exists(args.path):
        print('RESULT name=%s 통과=0 미달=0 미판정=1 (파일 없음: %s)' % (name, args.path))
        sys.exit(2)

    st = static_checks(args.path, args.template)
    chrome = find_chrome(args.chrome)
    res, errors, err, browser_ok = None, [], '', False
    try:
        res, errors, err = run_browser(args.path, chrome, args.timeout, args.shot)
        browser_ok = True
    except Exception as e:
        err = '브라우저 실행 실패: %s: %s' % (type(e).__name__, str(e)[:160])

    rows = judge(res, errors, st, browser_ok)
    cnt = {'통과': 0, '미달': 0, '미판정': 0}
    for n, val, rule, v in rows:
        cnt[v] += 1
        print('  %-6s %-6s %s   [기준 %s]' % (v, n, val, rule))
    print('  참고   크롬 %s · 파일 %sKB · 고치는 칸 %sKB · 경계 줄 %s · 잰 시간 %s초 · 설정 확인 %s건'
          % (chrome or '(playwright 기본)', st['파일KB'], st['칸KB'], st['경계'],
             res.get('잰시간') if res else None, len(res.get('설정확인', [])) if res else None))
    if res and res.get('부딪힌때'):
        print('  참고   부딪힌 때 ' + ' · '.join(res['부딪힌때']))
    if res and res.get('점수기록'):
        print('  참고   점수 기록 ' + json.dumps(res['점수기록'], ensure_ascii=False))
    if err:
        print('  참고   ' + err)
    if args.shot:
        print('  참고   화면 ' + os.path.abspath(args.shot))
    print('RESULT name=%s 통과=%d 미달=%d 미판정=%d' % (name, cnt['통과'], cnt['미달'], cnt['미판정']))
    sys.exit(1 if cnt['미달'] else 2 if cnt['미판정'] else 0)


if __name__ == '__main__':
    main()
