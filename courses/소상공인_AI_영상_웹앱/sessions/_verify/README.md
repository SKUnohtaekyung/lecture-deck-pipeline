# 렌더 증거 namespace — 소상공인 AI 영상 · 웹앱 수업

이 폴더의 **존재 자체가 선언**이다. `scripts/_course_paths.py`의 `verify_root()`는 과목이
`courses/<과목>/sessions/_verify/`를 만들어 두었으면 여기를, 아니면 구경로 `sessions/_verify/`를 증거 루트로 쓴다.
구경로에는 바이브코딩의 동결 측정분이 있으므로 **이 폴더를 지우지 마라** — 지우면 이 과목의 측정이 그것을 덮어쓰려다 멈춘다.

- `<주차>/deck-audit.json` — `scripts/audit_all.js` 렌더 감사 출력(바이트 그대로 · `scripts/receive_audit.py`가 저장).
- 판정: `CREATE_SLIDES_COURSE=소상공인_AI_영상_웹앱 python scripts/run_deck_checks.py <주차>`. 절차 정본은 `references/검증-명령-지도.md` §3.
- 2026-12-05 1주차 덱 본 조립(단계 4 ⑤)에서 처음 만듦.
