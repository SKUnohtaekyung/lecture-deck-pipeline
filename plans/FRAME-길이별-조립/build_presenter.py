# -*- coding: utf-8 -*-
"""4시간 덱의 배포본과 발표본을 한 번에 다시 만든다.

    python plans/FRAME-길이별-조립/build_presenter.py [--variant 4h-app]

순서
  1) assemble_deck.py        조각 → 강의덱.html
  2) inline_deck.py --offline 강의덱.html → 강의덱_배포.html(단일 파일)
       shell.html의 D2Coding 웹 글꼴 링크는 오프라인 묶음에 넣을 수 없어, 임시 사본에서 그 한 줄을 빼고 묶는다.
       (요청문 글꼴은 기기의 기본 고정폭 글꼴로 보인다. `build_release.py`는 이 링크에서 멈춘다.)
  3) verify_distributable.py  배포본 자립성
  4) build_presenter_notes.py 1주차_발표노트.md → 강의덱_발표노트.html(간결한 노트)
  5) inject_presenter.py      배포본 + 간결한 노트 → 강의덱_발표.html
  6) add_preview_hook         발표본 끝에 다음 미리보기 갈고리(단계 장을 0단계로) 한 번 삽입
`--variant 4h-app`(여행 앱 트랙): 같은 순서로 강의덱_4h-app.html → 강의덱_4h-app_배포.html → 1주차_발표노트_여행앱.md →
강의덱_4h-app_발표노트.html → 강의덱_4h-app_발표.html을 만든다. deckId는 workshop-4h-app, 사이드카는
_verify/1주차/강의덱_4h-app_발표.meta.json. 메인 산출물(강의덱.html · 강의덱_배포.html · 강의덱_발표노트.html · 강의덱_발표.html)은 건드리지 않는다.
verify_deck.py(구조 검증)는 돌리지 않는다 — 2026-10-06 「검사기 보류」 결정.
종료코드: 0 전부 통과 · 1 어느 단계든 실패(그 단계에서 멈춘다).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_notes as bn  # noqa: E402  (--variant 해석을 한 곳에 둔다)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = os.path.join(ROOT, "courses", "AI_에이전트_실습워크숍_4시간", "sessions", "1주차")
META = os.path.join(ROOT, "courses", "AI_에이전트_실습워크숍_4시간", "sessions", "_verify", "1주차", "강의덱_발표.meta.json")
DECK_ID = "workshop-4h-diagnostic"
FONT_LINK = '  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/wan2land/d2coding/d2coding-full.css">'


# 발표자 창 「다음 슬라이드」 미리보기를 청중이 그 장에 들어섰을 때 처음 보는 모습으로 되돌리는 갈고리.
# 런타임(kit/runtime/presenter-runtime.js)은 덱 내부를 모르므로 덱 쪽이 window.__deckPreviewState를 공급한다.
# FRAME 단계 엔진(shell.html의 window.FRAME_SEQ)은 장이 켜질 때 0단계로 되돌린다(감사 · 움직임 줄이기면 끝 단계 그대로).
# 같은 규칙을 복제본에 적용한다. shell.html · 강의덱.초안은 고치지 않는다(2h · 4h-app 생성물이 바뀐다 — 사용자 결정).
# 주입 노드(data-presenter-runtime)가 아니라 별도 표식(data-presenter-hook)이라 verify_presenter_deck의 1개 규칙과 겹치지 않는다.
PREVIEW_HOOK = """<script data-presenter-hook>
/* 발표자 창 다음 미리보기 갈고리 — plans/FRAME-길이별-조립/build_presenter.py가 넣는다(.deck 밖). */
window.__deckPreviewState = function (clone, info) {
  if (!info || info.role !== 'next' || !clone || !clone.hasAttribute('data-steps')) return;
  var seq = window.FRAME_SEQ;
  if (!seq || typeof seq.set !== 'function') return;
  var root = document.documentElement;
  var still = root.classList.contains('no-anim') || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (!still) seq.set(clone, 0);
};
</script>
"""


def add_preview_hook(html):
    """발표본 HTML의 마지막 </body> 앞(.deck 밖)에 갈고리를 한 번 넣는다. 이미 있으면 그대로 둔다."""
    if "data-presenter-hook" in html:
        return html
    at = html.rfind("</body>")
    if at < 0:
        raise ValueError("</body>를 찾지 못했다")
    return html[:at] + PREVIEW_HOOK + html[at:]


def run(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable] + list(args), cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = [x for x in (r.stdout + r.stderr).splitlines() if x.strip() and "asset inline" not in x and "CSS inline" not in x][-4:]
    print("  exit %d · %s" % (r.returncode, os.path.basename(args[0])))
    for x in tail: print("    " + x[:200])
    return r.returncode


def main():
    variant, err = bn.parse_variant(sys.argv[1:])
    if err:
        print(err); return 2
    meta, deck_id = META, DECK_ID
    if variant:
        pre = "강의덱_%s" % variant
        names = (pre + ".html", pre + "_배포.html", pre + "_발표.html", pre + "_발표노트.html", pre + ".__bundle.html")
        meta = os.path.join(os.path.dirname(META), pre + "_발표.meta.json")
        deck_id = "workshop-" + variant
        var_args = ["--variant", variant]
    else:
        names = ("강의덱.html", "강의덱_배포.html", "강의덱_발표.html", "강의덱_발표노트.html", "강의덱.__bundle.html")
        var_args = []
    deck, dist, pres, notes, tmp = (os.path.join(S, n) for n in names)
    if run("scripts/assemble_deck.py", os.path.join(S, "강의덱.초안"), *var_args): return 1
    html = open(deck, encoding="utf-8", newline="").read()
    if html.count(FONT_LINK) != 1:
        print("  D2Coding 링크를 찾지 못했다(shell.html이 바뀌었는지 확인)"); return 1
    open(tmp, "w", encoding="utf-8", newline="").write(html.replace(FONT_LINK + "\r\n", "").replace(FONT_LINK + "\n", ""))
    try:
        if run("scripts/inline_deck.py", tmp, "--offline", "--output", dist): return 1
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    if run("scripts/verify_distributable.py", dist): return 1
    if run("plans/FRAME-길이별-조립/build_presenter_notes.py", *var_args): return 1
    if run("scripts/inject_presenter.py", dist, "--notes", notes, "--deck-id", deck_id, "--output", pres, "--meta", meta, "--force"): return 1
    body = open(pres, encoding="utf-8", newline="").read()
    open(pres, "w", encoding="utf-8", newline="").write(add_preview_hook(body))
    print("  exit 0 · 다음 미리보기 갈고리(data-presenter-hook) 삽입")
    print("RESULT 배포본 %dKB · 발표본 %dKB%s" % (os.path.getsize(dist) // 1024, os.path.getsize(pres) // 1024, " · 변형 %s" % variant if variant else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
