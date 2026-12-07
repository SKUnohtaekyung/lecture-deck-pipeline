# 수요일 덱 — 이미지 생성 Codex 요청문 (12-07)

수요일(12-09) 덱은 아직 조립 전이다. Codex는 **이미지를 만들어 폴더에 저장하는 일만** 한다. 덱에 넣는 일은 덱을 조립할 때 Claude가 한다. 월요일 요청문(`월요일-캡처이미지-Codex-요청문-1207.md`)과 같은 방식이다.

아래 줄부터 끝까지 복사해 Codex에 보낸다.

---

소상공인 AI 영상 · 웹앱 수업 수요일(12-09) 덱에 쓸 그림을 생성해서 **폴더에 저장만** 해 줘. 덱 · shard · 초안 · 장 목록 · 계약 · manifest는 건드리지 마. PROMPT-001부터 012까지 **열두 장 모두** 만든다(강사 12-07 「다 만들게」 — 이미지-프롬프트.md의 「선택」 표시는 무시한다). 순서는 001 → 012.

## 읽을 것

1. `courses/소상공인_AI_영상_웹앱/sessions/2주차/자료/이미지-프롬프트.md` — 생성 설정 · 공통 스타일 블록 · 공통 줄(OUTPUT_SIZE · FOOD_STYLING · AGENT_ROBOT · SHOP_OWNER · SET_CONSISTENCY) · PROMPT-001~012 (이 파일대로 한다)
2. `references/이미지-디렉션-프롬프트.md` §1 · §5 · §9 — 투명 PNG 조건과 검사 기준
3. 스타일 기준 그림(월요일 완성본): `courses/소상공인_AI_영상_웹앱/sessions/1주차/자료/images/m3-6-notice-board-paper-cut-v1-transparent.png` · `m2-9-persona-focus-paper-cut-v1-transparent.png` · `m0-2-video1-takeout-paper-cut-v1-transparent.png` — 종이 질감 · 색 · 얼굴 없는 사람 모양을 이 세 장에 맞춘다
4. 월요일 검사 스크립트: `tmp/sbiz/img/qa.py` · `tmp/sbiz/img/verify_delivery.py` — 그대로 쓰거나 2주차 경로로 복사해 고쳐 쓴다(고친 사본은 `tmp/sbiz/img-wed/`에)

## 만드는 법

- 완성 프롬프트 = 그 장의 의미 브리프 + 그 장에 해당하는 공통 줄 → 공통 스타일 블록 → 출력 블록 A. 블록 문구는 바꾸지 않는다. 어느 공통 줄을 붙이는지는 이미지-프롬프트.md §2에 장 번호로 적혀 있다.
- 설정: PNG · **투명 배경** · 그 도구가 내는 **가장 큰 크기**(PROMPT마다 적힌 세로/가로/정사각) · **최고 품질** · 한 호출에 한 장. W3-3 업종 다섯 장도 다섯 번 따로 부른다.
- 투명 배경이 안 나오면 출력 블록 B(마젠타 원본)로 다시 만들고 마젠타를 지워 투명으로 만든다. A와 B를 한 프롬프트에 섞지 않는다.
- 참조 이미지:
  - PROMPT-005는 PROMPT-004 결과를 넣는다(같은 냄비 · 종이 · 빛).
  - PROMPT-006 · 007은 PROMPT-005 결과를 넣는다(**같은 로봇**).
  - PROMPT-009~012는 PROMPT-008 결과를 넣는다(다섯 장의 크기감 · 시점 · 여백을 맞춘다).
  - 사람이 나오는 006 · 007은 월요일 `m2-9-persona-focus-…png`를 사람 모양 참조로 함께 넣는다.
- PROMPT-002는 두 화면 위 주소 막대 자리를 **빈 흰 띠**로 둔다. 주소 글자는 덱에서 HTML로 얹는다.
- 교정은 장마다 의미 · 스타일 1회, 알파 후처리 1회까지. 그래도 안 되면 그 장은 만들지 않고 이유를 적는다.
- WX-8은 새로 만들지 않는다(월요일 그림을 다시 쓴다).

## 저장

- 폴더: `courses/소상공인_AI_영상_웹앱/sessions/2주차/자료/images/` (없으면 만든다)
- 파일명: 이미지-프롬프트.md의 「예상 파일」 이름 그대로
  - `w1-2-review-overflow-paper-cut-v1-transparent.png`
  - `w0-2-webapp-laptop-phone-paper-cut-v1-transparent.png`
  - `w3-4-source-receipt-paper-cut-v1-transparent.png`
  - `w2-3-chat-recipe-card-paper-cut-v1-transparent.png`
  - `w2-3-agent-robot-cook-paper-cut-v1-transparent.png`
  - `w4-3-interview-owner-decides-paper-cut-v1-transparent.png`
  - `w4-2-new-staff-brief-paper-cut-v1-transparent.png`
  - `w3-3-trade-snack-shop-…` · `w3-3-trade-hair-salon-…` · `w3-3-trade-laundry-…` · `w3-3-trade-academy-…` · `w3-3-trade-startup-cost-paper-cut-v1-transparent.png`
- 같은 이름이 이미 있으면 덮어쓰지 말고 `-v2`를 붙인다.
- 여백을 자른 `-trim` 판은 만들지 않는다(덱에 넣을 때 만든다).
- 생성 도구가 저장소 밖(시스템 임시 폴더 · 생성기 기본 폴더)에 만든 파일은 최종본만 위 폴더로 옮기고, 남은 것은 `tmp/sbiz/img-wed/`로 옮긴 뒤 **밖에 남은 파일이 0개**인지 센다. 중간 파일(마젠타 원본 · 후보 · 합성 미리보기)은 모두 `tmp/sbiz/img-wed/`에 둔다.

## 장마다 검사

- 실제 RGBA인가 · 네 모서리가 투명한가 · 피사체가 캔버스 끝에 닿지 않는가
- 가장자리에 마젠타 · 회색 테두리가 없는가 · 물체 밖 그림자가 없는가
- 글자 · 숫자 · 로고 · 얼굴 · 자세한 손이 없는가 · 빨간 양념 · 노랑 · 보라가 없는가
- 640×360으로 줄여도 5초 안에 핵심 관계 하나가 읽히는가
- 002: 주소 막대 자리가 비어 있는가
- 004와 005를 나란히 놓았을 때 같은 냄비 · 종이로 보이고 「알려 주기 ↔ 직접 하기」가 읽히는가
- 005 · 006 · 007의 로봇이 같은 로봇인가 · 사람과 로봇이 바로 구별되는가
- 008~012를 한 줄로 놓았을 때 크기 · 시점 · 여백이 맞는가

검사는 파이썬(Pillow)으로 알파 채널 · 모서리 픽셀 · 마젠타 잔여 픽셀 수를 세고, 축소본과 흰 · 연파랑 · 어두운 배경 합성 미리보기를 `tmp/sbiz/img-wed/`에 만들어 눈으로 본다(합성본은 최종 파일이 아니다). 004+005 나란히 · 005+006+007 나란히 · 008~012 한 줄 비교 이미지도 같은 폴더에 만든다.

## 보고

`courses/소상공인_AI_영상_웹앱/sessions/2주차/자료/images/생성_보고.md`에 한국어로 짧게 쓴다:
장마다 파일명 · 크기(px) · 모드(RGBA) · 알파 검사 결과(모서리 · 마젠타 잔여 · 바깥 그림자) · 교정 횟수 · 사용한 출력 블록(A/B) · 넣은 참조 이미지 · 만들지 못한 장과 이유. 실행한 명령과 종료코드도 적는다. 작업 전후 `git status --short`로 범위 밖 변경이 없는지 확인한다. 커밋 · 푸시는 하지 않는다.
