#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""발표자 모드 전수 감사기 — 발표본의 청중 화면 · 발표자 창 미리보기 · 발표자 창 UI를 장마다 잰다.

왜 있는가: 발표자 창 미리보기는 슬라이드를 importNode로 복제하고 [id] · <script>를 지운 뒤 축소해 보여 준다
(kit/runtime/presenter-runtime.js renderPreview). canvas · video · #id CSS · JS로 채우는 장은 복제본에서
비거나 달라질 수 있는데, 종료코드 검사로는 보이지 않는다. 이 도구는 그 차이를 그림으로 잰다. 측정만 한다.

쓰는 법(저장소 루트에서):
  python plans/모션품질-FRAME개편/tools/audit_presenter.py <발표본.html> --name frame --out tmp/presenter-audit/frame
  선택: --base <일반 덱.html>(기본: 같은 폴더의 강의덱_배포.html → 없으면 강의덱.html) · --no-base
        --settle 2.0 · --only 1,5,10-12 · --mode http|file · --diff-t 12 · --next-t 12 · --base-t 6

재는 것(장마다):
  A  청중 화면(1280×720) · P/N 발표자 창(1440×940) 현재 · 다음 미리보기(요소 스크린샷) · base 일반 덱 같은 장
  diffP   P를 1280×720으로 늘려 A와 비교 — 회색조 320×180 평균 절대차(0~255) + 블록 SSIM 근사
  diffN   N_i 대 A_{i+1}
  diffBase A 대 base
  ink     배경(최빈 밝기)에서 20 넘게 벗어난 화소 비율. previewBlank = P ink<0.005 이면서 A ink>=0.02
  요소    canvas · video · iframe · [id](그 id를 쓰는 #id CSS · 덱 스크립트 참조) · data-steps · 처음 숨김 · 장 안 script
  UI      1440×940 · 1280×800 · 1024×768 × light · dark — 화면 밖 · 겹침 · 잘린 글 · 노트 칸 스크롤
출력: --out 아래 slides.json · summary.json · A/ P/ N/ base/ · sheet-*.png · ui/
RESULT 한 줄. 촬영 · 측정 실패는 미판정(unmeasured)이며 통과로 세지 않는다. 미판정이 있으면 종료코드 2.
필요: playwright(크로미움), Pillow. 크롬 프로필 · 임시 폴더는 --out 아래 _profile 에 둔다.
"""
import argparse
import functools
import http.server
import json
import os
import re
import statistics
import sys
import threading
import time
import urllib.parse

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
AUD = (1280, 720)
PV = (1440, 940)
UI_SIZES = [(1440, 940), (1280, 800), (1024, 768)]


# ── 그림 비교 ────────────────────────────────────────────────────────────
def gray_small(path, size=(320, 180)):
    return Image.open(path).convert('RGB').resize(AUD).convert('L').resize(size, Image.BILINEAR)


def mad(a, b):
    return round(ImageStat.Stat(ImageChops.difference(a, b)).mean[0], 2)


def ssim_blocks(a, b, bs=8):
    """8×8 블록 SSIM의 평균(numpy 없이 근사). 1=같음."""
    w, h = a.size
    gd = lambda im: list(im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata())
    pa, pb = gd(a), gd(b)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    tot, n = 0.0, 0
    for by in range(0, h - bs + 1, bs):
        for bx in range(0, w - bs + 1, bs):
            xs, ys = [], []
            for y in range(by, by + bs):
                row = y * w
                xs.extend(pa[row + bx:row + bx + bs])
                ys.extend(pb[row + bx:row + bx + bs])
            m = len(xs)
            mx, my = sum(xs) / m, sum(ys) / m
            vx = sum((v - mx) ** 2 for v in xs) / m
            vy = sum((v - my) ** 2 for v in ys) / m
            cov = sum((xs[k] - mx) * (ys[k] - my) for k in range(m)) / m
            tot += ((2 * mx * my + c1) * (2 * cov + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))
            n += 1
    return round(tot / n, 3) if n else None


def ink_ratio(path):
    g = Image.open(path).convert('L').resize((320, 180), Image.BILINEAR)
    hist = g.histogram()
    bins = [sum(hist[i:i + 8]) for i in range(0, 256, 8)]
    mode = bins.index(max(bins)) * 8 + 4
    px = list(g.get_flattened_data() if hasattr(g, 'get_flattened_data') else g.getdata())
    return round(sum(1 for v in px if abs(v - mode) > 20) / len(px), 4)


def crop_to(path, rect):
    """요소 스크린샷(미리보기 칸 전체)을 복제 슬라이드 상자만 남기고 자른다 — 칸은 16:9가 아니어서 위아래 여백이 있다."""
    if not rect or rect[2] < 8 or rect[3] < 8:
        return False
    im = Image.open(path)
    x, y, w, h = rect
    box = (max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h))
    im.crop(box).save(path)
    return True


def compare(pa, pb):
    if not (pa and pb and os.path.exists(pa) and os.path.exists(pb)):
        return None, None
    a, b = gray_small(pa), gray_small(pb)
    return mad(a, b), ssim_blocks(a, b)


# ── 서빙 ────────────────────────────────────────────────────────────────
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    h = functools.partial(Quiet, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def url_for(path, mode, port):
    ap = os.path.abspath(path)
    if mode == 'file':
        return 'file:///' + urllib.parse.quote(ap.replace('\\', '/'), safe='/:')
    rel = os.path.relpath(ap, ROOT).replace('\\', '/')
    return 'http://127.0.0.1:%d/%s' % (port, urllib.parse.quote(rel))


def parse_only(s):
    if not s:
        return None
    out = set()
    for part in s.split(','):
        part = part.strip()
        if '-' in part:
            a, b = part.split('-', 1)
            out.update(range(int(a), int(b) + 1))
        elif part:
            out.add(int(part))
    return out


# ── 정적 분석: CSS · 스크립트 텍스트 ───────────────────────────────────────
def static_texts(html):
    css = '\n'.join(re.findall(r'<style\b[^>]*>(.*?)</style>', html, re.S | re.I))
    # 슬라이드 밖 전역 스크립트 = 전체 script에서 slide 안 script를 뺀 것(근사: 전부 모은다)
    js = '\n'.join(re.findall(r'<script\b[^>]*>(.*?)</script>', html, re.S | re.I))
    return css, js


# ── 페이지 안 JS ─────────────────────────────────────────────────────────
JS_SLIDE_INFO = r"""(i) => {
  const R = window.PresenterRuntime.instance, s = R.deck.getSlide(i);
  const vis = (el) => { const cs = getComputedStyle(el); return cs.opacity === '0' || cs.visibility === 'hidden'; };
  const all = [...s.querySelectorAll('*')];
  const ids = [...s.querySelectorAll('[id]')].map(e => e.id);
  return { id: R.deck.getSlideId(i), title: R.deck.getTitle(i),
    canvas: s.querySelectorAll('canvas').length, video: s.querySelectorAll('video').length,
    iframe: s.querySelectorAll('iframe').length, ids: ids,
    steps: (s.hasAttribute('data-steps') ? 1 : 0) + s.querySelectorAll('[data-steps]').length,
    stepItems: s.querySelectorAll('[data-step]').length,
    scripts: s.querySelectorAll('script').length,
    hiddenAtEnter: all.filter(vis).length, elements: all.length };
}"""

JS_HIDDEN_NOW = r"""(i) => {
  const s = window.PresenterRuntime.instance.deck.getSlide(i);
  return [...s.querySelectorAll('*')].filter(e => { const cs = getComputedStyle(e); return cs.opacity === '0' || cs.visibility === 'hidden'; }).length;
}"""

JS_POPUP_SLIDE = r"""(pid) => {
  const host = document.getElementById(pid.now), nh = document.getElementById(pid.nextPrev);
  const clone = host && host.querySelector('[data-presenter-preview]');
  const hr = host ? host.getBoundingClientRect() : null, cr = clone ? clone.getBoundingClientRect() : null;
  const nclone = nh && nh.querySelector('[data-presenter-preview]');
  const nhr = nh ? nh.getBoundingClientRect() : null, ncr = nclone ? nclone.getBoundingClientRect() : null;
  const hid = clone ? [...clone.querySelectorAll('*')].filter(e => { const cs = getComputedStyle(e); return cs.opacity === '0' || cs.visibility === 'hidden'; }).length : null;
  const nv = document.getElementById(pid.noteView);
  const txt = nv ? (nv.innerText || '') : '';
  return { host: hr && [Math.round(hr.width), Math.round(hr.height)],
    clone: cr && [Math.round(cr.left - hr.left), Math.round(cr.top - hr.top), Math.round(cr.width), Math.round(cr.height)],
    cloneFits: !!(hr && cr && cr.left >= hr.left - 2 && cr.top >= hr.top - 2 && cr.right <= hr.right + 2 && cr.bottom <= hr.bottom + 2),
    nextClone: ncr && [Math.round(ncr.left - nhr.left), Math.round(ncr.top - nhr.top), Math.round(ncr.width), Math.round(ncr.height)],
    cloneHidden: hid, nextHasClone: !!(nh && nh.querySelector('[data-presenter-preview]')),
    noteLines: txt.split('\n').filter(x => x.trim()).length, noteChars: txt.length,
    noteScroll: nv ? [nv.scrollHeight, nv.clientHeight] : null };
}"""

JS_UI_AUDIT = r"""(pid) => {
  const vw = innerWidth, vh = innerHeight, root = document.getElementById(pid.root);
  if (!root) return { error: 'no console root' };
  const shown = (e) => { if (e.closest('[hidden]')) return false; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
    const cs = getComputedStyle(e); return cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0'; };
  const name = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const els = [...root.querySelectorAll('*')].filter(e => !e.closest('.pv-preview') && !(e.closest('svg') && e.tagName.toLowerCase() !== 'svg')).filter(shown);
  const off = [], clip = [], ovl = [];
  for (const e of els) { const r = e.getBoundingClientRect();
    if (r.right > vw + 1 || r.bottom > vh + 1 || r.left < -1 || r.top < -1) off.push(name(e) + ' ' + [r.left, r.top, r.right, r.bottom].map(Math.round).join(','));
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && e.id !== pid.noteView) { const cs = getComputedStyle(e);
      const hx = /hidden|clip/.test(cs.overflowX), hy = /hidden|clip/.test(cs.overflowY);
      if ((hx && e.scrollWidth > e.clientWidth + 1) || (hy && e.scrollHeight > e.clientHeight + 1) || (cs.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1))
        clip.push(name(e) + ' "' + e.textContent.trim().slice(0, 30) + '" ' + e.scrollWidth + '/' + e.clientWidth);
      let a = e.parentElement;
      while (a && a !== root) { const ac = getComputedStyle(a); if (/hidden|clip|auto|scroll/.test(ac.overflowX + ac.overflowY)) break; a = a.parentElement; }
      if (a && a !== root && a.id !== pid.noteView && !a.closest('#' + pid.noteView)) { const ar = a.getBoundingClientRect();
        if (r.right > ar.right + 1 || r.bottom > ar.bottom + 1 || r.left < ar.left - 1 || r.top < ar.top - 1) { const ac = getComputedStyle(a);
          const canScroll = /auto|scroll/.test(ac.overflowY + ac.overflowX) && (a.scrollHeight > a.clientHeight + 1 || a.scrollWidth > a.clientWidth + 1);
          clip.push(name(e) + ' cut-by ' + name(a) + ' (overflow ' + ac.overflowX + '/' + ac.overflowY + (canScroll ? ' · 스크롤로 닿음' : ' · 스크롤 불가') + ')'); } } } }
  const scrollers = [...root.querySelectorAll('*')].filter(e => { const cs = getComputedStyle(e); return /auto|scroll/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 1; })
    .map(e => name(e) + ' ' + e.scrollHeight + '/' + e.clientHeight);
  const cand = els.filter(e => e.matches('button,input,.pv-chip,.pv-timer,.pv-clock,.pv-slide-title,.pv-next-title,.pv-count,.pv-h,.pv-deck,.pv-save,.pv-preview,.pv-note-view,.pv-stage-frame'));
  for (let i = 0; i < cand.length; i++) for (let j = i + 1; j < cand.length; j++) { const a = cand[i], b = cand[j];
    if (a.contains(b) || b.contains(a)) continue; const p = a.getBoundingClientRect(), q = b.getBoundingClientRect();
    const w = Math.min(p.right, q.right) - Math.max(p.left, q.left), h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
    if (w > 2 && h > 2) ovl.push(name(a) + ' x ' + name(b) + ' ' + Math.round(w) + 'x' + Math.round(h)); }
  const de = document.documentElement;
  return { vw, vh, offscreen: off, clipped: clip, overlap: ovl, scrollers, pageScroll: [de.scrollWidth, de.scrollHeight],
    bodyOverflow: getComputedStyle(document.body).overflow + '/' + getComputedStyle(de).overflow,
    theme: de.getAttribute('data-pv-theme') };
}"""

JS_NOTE_SCROLL = r"""(pid) => {
  const nv = document.getElementById(pid.noteView); if (!nv) return null;
  const cs = getComputedStyle(nv), sh = nv.scrollHeight, ch = nv.clientHeight;
  nv.scrollTop = 60; const moved = nv.scrollTop; nv.scrollTop = 0;
  return { overflowY: cs.overflowY, scrollHeight: sh, clientHeight: ch, needsScroll: sh > ch + 1, scrolled: moved > 0,
    ok: !(sh > ch + 1) || moved > 0, lines: (nv.innerText || '').split('\n').filter(x => x.trim()).length };
}"""

JS_BASE_GOTO = r"""(arg) => {
  const [i, sid] = arg;
  let S = [...document.querySelectorAll('.deck > .slide')];
  if (S.length) { let k = i; if (sid) { const q = S.findIndex(s => s.getAttribute('data-slide') === sid); if (q >= 0) k = q; }
    S.forEach((s, j) => s.classList.toggle('is-active', j === k)); return { kind: 'kit', index: k, count: S.length, byId: !!sid && S[k] && S[k].getAttribute('data-slide') === sid }; }
  S = [...document.querySelectorAll('#deck section.s')];
  if (S.length) { const k = Math.max(0, Math.min(S.length - 1, i));
    S[k].querySelectorAll('[data-step]').forEach(e => e.classList.remove('shown'));
    S.forEach((s, j) => s.classList.toggle('cur', j === k));
    const pg = document.getElementById('deck-pg'); if (pg) pg.textContent = (k + 1) + ' / ' + S.length;
    return { kind: 'motion', index: k, count: S.length, byId: false }; }
  return { kind: 'unknown', index: -1, count: 0 };
}"""


def main():
    ap = argparse.ArgumentParser(description='발표자 모드 전수 감사(측정만)')
    ap.add_argument('deck')
    ap.add_argument('--name', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--base')
    ap.add_argument('--no-base', action='store_true')
    ap.add_argument('--settle', type=float, default=2.0)
    ap.add_argument('--only')
    ap.add_argument('--mode', choices=['http', 'file'], default='http')
    ap.add_argument('--diff-t', type=float, default=12.0)
    ap.add_argument('--next-t', type=float, default=12.0)
    ap.add_argument('--base-t', type=float, default=6.0)
    args = ap.parse_args()

    out = os.path.abspath(args.out)
    for sub in ('A', 'P', 'N', 'base', 'ui', '_profile', '_tmp'):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    os.environ['TEMP'] = os.environ['TMP'] = os.environ['TMPDIR'] = os.path.join(out, '_tmp')
    from playwright.sync_api import sync_playwright  # TEMP 설정 뒤에 불러온다

    deck = os.path.abspath(args.deck)
    base = None
    if not args.no_base:
        if args.base:
            base = os.path.abspath(args.base)
        else:
            d = os.path.dirname(deck)
            for cand in ('강의덱_배포.html', '강의덱.html'):
                p = os.path.join(d, cand)
                if os.path.exists(p) and os.path.abspath(p) != deck:
                    base = p
                    break
    html = open(deck, encoding='utf-8').read()
    css_text, js_text = static_texts(html)
    only = parse_only(args.only)

    srv = serve() if args.mode == 'http' else None
    port = srv.server_address[1] if srv else 0
    errors = {'audience': [], 'popup': [], 'base': []}

    def hook(page, key):
        page.on('console', lambda m: m.type == 'error' and errors[key].append('console: ' + m.text[:200]))
        page.on('pageerror', lambda e: errors[key].append('pageerror: ' + str(e)[:200]))

    slides, ui = [], {}
    t0 = time.time()
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(os.path.join(out, '_profile'), headless=True,
                                                    viewport={'width': AUD[0], 'height': AUD[1]},
                                                    args=['--autoplay-policy=no-user-gesture-required'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        hook(page, 'audience')
        page.goto(url_for(deck, args.mode, port), wait_until='load', timeout=180000)
        page.wait_for_function('window.PresenterRuntime && window.PresenterRuntime.instance', timeout=60000)
        pid = page.evaluate('window.PresenterRuntime.PID')
        count = page.evaluate('window.PresenterRuntime.instance.deck.getCount()')
        page.evaluate('window.PresenterRuntime.instance.deck.goTo(0)')
        page.mouse.move(5, 5)
        with ctx.expect_page(timeout=20000) as pinfo:
            page.keyboard.press('p')
        pop = pinfo.value
        hook(pop, 'popup')
        pop.set_viewport_size({'width': PV[0], 'height': PV[1]})
        pop.wait_for_function('(id) => !!document.getElementById(id)', arg=pid['root'], timeout=20000)
        page.evaluate('window.PresenterRuntime.instance.link.render()')

        bpage = None
        if base:
            bpage = ctx.new_page()
            hook(bpage, 'base')
            bpage.goto(url_for(base, args.mode, port), wait_until='load', timeout=180000)
            bpage.wait_for_timeout(800)

        targets = [i for i in range(count) if (only is None or (i + 1) in only)]
        for i in targets:
            rec = {'n': i + 1, 'index': i, 'errors': []}
            try:
                page.evaluate('(i) => { window.PresenterRuntime.instance.deck.goTo(i); }', i)
                rec.update(page.evaluate(JS_SLIDE_INFO, i))
                if bpage:
                    rec['baseNav'] = bpage.evaluate(JS_BASE_GOTO, [i, rec['id'] if not rec['id'].startswith('#') else None])
                page.wait_for_timeout(int(args.settle * 1000))
                rec['hiddenAfterSettle'] = page.evaluate(JS_HIDDEN_NOW, i)
                tag = '%03d' % (i + 1)
                rec['A'] = os.path.join(out, 'A', tag + '.png')
                page.screenshot(path=rec['A'])
                rec['P'] = os.path.join(out, 'P', tag + '.png')
                pop.locator('#' + pid['now']).screenshot(path=rec['P'], timeout=15000)
                if i + 1 < count:
                    rec['N'] = os.path.join(out, 'N', tag + '.png')
                    pop.locator('#' + pid['nextPrev']).screenshot(path=rec['N'], timeout=15000)
                rec.update(pop.evaluate(JS_POPUP_SLIDE, pid))
                rec['pCropped'] = crop_to(rec['P'], rec.get('clone'))
                if rec.get('N'):
                    rec['nCropped'] = crop_to(rec['N'], rec.get('nextClone'))
                if bpage:
                    rec['base'] = os.path.join(out, 'base', tag + '.png')
                    bpage.screenshot(path=rec['base'])
            except Exception as e:  # 촬영 실패 = 미판정
                rec['errors'].append(str(e)[:300])
            slides.append(rec)
            if (len(slides) % 20) == 0:
                print('… %d/%d (%.0fs)' % (len(slides), len(targets), time.time() - t0), flush=True)

        # ── 발표자 창 UI: 3 크기 × 2 테마 · 제목이 가장 긴 장 ──
        longest = max(range(count), key=lambda k: len(page.evaluate('(k)=>window.PresenterRuntime.instance.deck.getTitle(k)', k) or ''))
        page.evaluate('(k)=>window.PresenterRuntime.instance.deck.goTo(k)', longest)
        for theme in ('light', 'dark'):
            for (w, h) in UI_SIZES:
                key = '%s-%dx%d' % (theme, w, h)
                try:
                    pop.set_viewport_size({'width': w, 'height': h})
                    pop.wait_for_timeout(250)
                    page.evaluate('''(t) => { const R = window.PresenterRuntime.instance;
                        R.deck.setTheme(t, [document]); R.link.render(); }''', theme)
                    pop.wait_for_timeout(600)
                    r = pop.evaluate(JS_UI_AUDIT, pid)
                    r['shot'] = os.path.join(out, 'ui', key + '.png')
                    pop.screenshot(path=r['shot'])
                    r['slide'] = longest + 1
                    ui[key] = r
                except Exception as e:
                    ui[key] = {'error': str(e)[:300]}
        # 노트 줄 수 상위 3장 — 노트 칸이 스크롤되는지(1440×940 · 1024×768)
        tops = sorted([s for s in slides if s.get('noteLines') is not None], key=lambda s: -s['noteLines'])[:3]
        notes = []
        page.evaluate('() => { const R = window.PresenterRuntime.instance; R.deck.setTheme("light", [document]); R.link.render(); }')
        for s in tops:
            for (w, h) in (UI_SIZES[0], UI_SIZES[2]):
                try:
                    pop.set_viewport_size({'width': w, 'height': h})
                    page.evaluate('(k)=>window.PresenterRuntime.instance.deck.goTo(k)', s['index'])
                    pop.wait_for_timeout(500)
                    r = pop.evaluate(JS_NOTE_SCROLL, pid) or {'error': 'no note view'}
                except Exception as e:
                    r = {'error': str(e)[:200]}
                r.update({'n': s['n'], 'id': s['id'], 'size': '%dx%d' % (w, h)})
                notes.append(r)
        ui['_notes'] = notes
        ctx.close()
    if srv:
        srv.shutdown()

    # ── 그림 비교 ──
    by_index = {s['index']: s for s in slides}
    for s in slides:
        ok = not s['errors'] and s.get('A') and os.path.exists(s['A']) and s.get('P') and os.path.exists(s['P'])
        s['measured'] = bool(ok)
        if not ok:
            continue
        s['inkA'], s['inkP'] = ink_ratio(s['A']), ink_ratio(s['P'])
        s['diffP'], s['ssimP'] = compare(s['A'], s['P'])
        nxt = by_index.get(s['index'] + 1)
        if s.get('N') and nxt and nxt.get('A') and os.path.exists(nxt['A']):
            s['inkN'] = ink_ratio(s['N'])
            s['diffN'], s['ssimN'] = compare(nxt['A'], s['N'])
        if s.get('base') and os.path.exists(s['base']):
            s['diffBase'], s['ssimBase'] = compare(s['A'], s['base'])
        s['previewBlank'] = s['inkP'] < 0.005 and s['inkA'] >= 0.02
        s['previewInkLoss'] = s['inkA'] >= 0.02 and s['inkP'] < 0.5 * s['inkA']
        s['idCss'] = [x for x in s.get('ids', []) if re.search(r'#' + re.escape(x) + r'(?![\w-])', css_text)]
        s['idJs'] = [x for x in s.get('ids', []) if re.search(r'''(getElementById\(\s*['"]%s['"]|['"]#%s\b)''' % (re.escape(x), re.escape(x)), js_text)]
        s['slideIdInJs'] = bool(s.get('id')) and not s['id'].startswith('#') and len(re.findall(r'''['"]%s['"]''' % re.escape(s['id']), js_text)) > 0

    meas = [s for s in slides if s['measured']]
    unmeas = [s for s in slides if not s['measured']]
    dP = [s['diffP'] for s in meas if s.get('diffP') is not None]
    dN = [s for s in meas if s.get('diffN') is not None]
    dB = [s for s in meas if s.get('diffBase') is not None]
    ui_items = {k: v for k, v in ui.items() if not k.startswith('_')}
    ui_over = sum(len(v.get('offscreen', [])) + len(v.get('clipped', [])) + len(v.get('overlap', [])) for v in ui_items.values())
    ui_unmeas = sum(1 for v in ui_items.values() if 'error' in v)
    err_n = sum(len(v) for v in errors.values())
    summary = {
        'name': args.name, 'deck': deck, 'base': base, 'mode': args.mode, 'settle': args.settle,
        'thresholds': {'diff': args.diff_t, 'next': args.next_t, 'base': args.base_t},
        'slides': len(slides), 'measured': len(meas), 'unmeasured': [(s['n'], s.get('id'), s['errors']) for s in unmeas],
        'diffP': {'median': statistics.median(dP) if dP else None, 'max': max(dP) if dP else None,
                  'top10': [(s['n'], s['id'], s['diffP'], s['ssimP']) for s in sorted(meas, key=lambda s: -(s['diffP'] or 0))[:10]]},
        'diffHigh': [(s['n'], s['id'], s['diffP']) for s in meas if (s['diffP'] or 0) > args.diff_t],
        'nextDiffHigh': [(s['n'], s['id'], s['diffN']) for s in dN if s['diffN'] > args.next_t],
        'nextUnmeasured': len([s for s in meas if s.get('diffN') is None and by_index.get(s['index'] + 1, {}).get('measured')]),
        'audienceVsBaseHigh': [(s['n'], s['id'], s['diffBase']) for s in dB if s['diffBase'] > args.base_t],
        'baseCompared': len(dB),
        'previewBlank': [(s['n'], s['id'], s['inkA'], s['inkP']) for s in meas if s['previewBlank']],
        'previewInkLoss': [(s['n'], s['id'], s['inkA'], s['inkP']) for s in meas if s['previewInkLoss']],
        'cloneNotFit': [(s['n'], s['id'], s.get('host'), s.get('clone')) for s in meas if not s.get('cloneFits')],
        'suspects': {
            'canvas': [(s['n'], s['id'], s['canvas']) for s in meas if s.get('canvas')],
            'video': [(s['n'], s['id'], s['video']) for s in meas if s.get('video')],
            'iframe': [(s['n'], s['id'], s['iframe']) for s in meas if s.get('iframe')],
            'idCss': [(s['n'], s['id'], s['idCss']) for s in meas if s.get('idCss')],
            'idJs': [(s['n'], s['id'], s['idJs']) for s in meas if s.get('idJs')],
            'slideScript': [(s['n'], s['id'], s['scripts']) for s in meas if s.get('scripts')],
            'hiddenAfterSettle': [(s['n'], s['id'], s['hiddenAtEnter'], s['hiddenAfterSettle'], s.get('cloneHidden')) for s in meas if s.get('hiddenAfterSettle')],
            'cloneHiddenMore': [(s['n'], s['id'], s['hiddenAfterSettle'], s.get('cloneHidden')) for s in meas if (s.get('cloneHidden') or 0) > (s.get('hiddenAfterSettle') or 0)],
            'steps': [(s['n'], s['id'], s['stepItems']) for s in meas if s.get('stepItems')],
        },
        'ui': {k: {'offscreen': v.get('offscreen'), 'clipped': v.get('clipped'), 'overlap': v.get('overlap'),
                   'scrollers': v.get('scrollers'), 'bodyOverflow': v.get('bodyOverflow'),
                   'pageScroll': v.get('pageScroll'), 'theme': v.get('theme'), 'error': v.get('error')} for k, v in ui_items.items()},
        'uiSlide': next((v.get('slide') for v in ui_items.values() if v.get('slide')), None),
        'notes': ui.get('_notes'),
        'errors': {k: v[:15] for k, v in errors.items()}, 'errorCounts': {k: len(v) for k, v in errors.items()},
        'seconds': round(time.time() - t0, 1),
    }

    # ── 비교 시트 ──
    pick = sorted(meas, key=lambda s: -(s['diffP'] or 0))[:30]
    for s in meas:
        if (s['previewBlank'] or s['previewInkLoss']) and s not in pick:
            pick.append(s)
    pick.sort(key=lambda s: s['n'])
    sheets = []
    try:
        font = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
    except Exception:
        font = ImageFont.load_default()
    cw, chh, lab = 400, 225, 24
    per = 12
    for si in range(0, len(pick), per):
        chunk = pick[si:si + per]
        sheet = Image.new('RGB', (cw * 3 + 20, (chh + lab + 8) * len(chunk) + 30), (240, 240, 240))
        d = ImageDraw.Draw(sheet)
        d.text((6, 6), '%s  청중 | 현재 미리보기 | 다음 미리보기' % args.name, fill=(0, 0, 0), font=font)
        for r, s in enumerate(chunk):
            y = 30 + r * (chh + lab + 8)
            d.text((6, y), '#%d %s  diffP=%s ssim=%s inkA=%s inkP=%s diffN=%s base=%s%s' % (
                s['n'], s['id'], s['diffP'], s['ssimP'], s['inkA'], s['inkP'], s.get('diffN'), s.get('diffBase'),
                '  [BLANK]' if s['previewBlank'] else ('  [INK-LOSS]' if s['previewInkLoss'] else '')), fill=(180, 0, 0) if s['previewBlank'] else (0, 0, 0), font=font)
            for c, key in enumerate(('A', 'P', 'N')):
                p = s.get(key)
                if p and os.path.exists(p):
                    sheet.paste(Image.open(p).convert('RGB').resize((cw - 6, chh)), (5 + c * (cw + 5), y + lab))
        sp = os.path.join(out, 'sheet-%02d.png' % (si // per + 1))
        sheet.save(sp)
        sheets.append(sp)
    summary['sheets'] = sheets

    for s in slides:
        for k in ('A', 'P', 'N', 'base'):
            if s.get(k):
                s[k] = os.path.relpath(s[k], out)
    with open(os.path.join(out, 'slides.json'), 'w', encoding='utf-8') as f:
        json.dump(slides, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    line = ('RESULT name=%s slides=%d measured=%d unmeasured=%d previewBlank=%d previewInkLoss=%d diffHigh(>%g)=%d '
            'nextDiffHigh(>%g)=%d audienceVsBase>%g=%d/%d uiOverflow=%d uiUnmeasured=%d errors=%d(aud %d · pop %d · base %d) median=%s') % (
        args.name, len(slides), len(meas), len(unmeas), len(summary['previewBlank']), len(summary['previewInkLoss']),
        args.diff_t, len(summary['diffHigh']), args.next_t, len(summary['nextDiffHigh']), args.base_t,
        len(summary['audienceVsBaseHigh']), len(dB), ui_over, ui_unmeas, err_n,
        len(errors['audience']), len(errors['popup']), len(errors['base']), summary['diffP']['median'])
    sys.stdout.reconfigure(encoding='utf-8')
    print(line)
    print('summary:', os.path.join(out, 'summary.json'))
    sys.exit(2 if (unmeas or ui_unmeas) else 0)


if __name__ == '__main__':
    main()
