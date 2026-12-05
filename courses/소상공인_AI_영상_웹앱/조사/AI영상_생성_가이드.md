# 조사: 영상 생성 AI 도구들의 공식 안내

조사 12-04. 폰 실물 확인은 하지 않았다. 출처 번호는 맨 아래.

읽는 법: `[숫자]`는 맨 아래 출처 번호다. 문서가 예로 든 영어 낱말은 영어 그대로 적는다(도구가 영어로 안내하기 때문). 「제안」 표시가 없는 내용은 문서에서 확인한 사실이다.

## 읽은 문서

원문을 직접 열어 읽은 것만 넣었다. 날짜가 없으면 「날짜 없음」으로 적었다.

| 도구(회사) | 문서 | 날짜 · 대상 모델 | 상태 | 번호 |
|---|---|---|---|---|
| Google Gemini API | 영상 생성 개요 | 날짜 없음. Omni Flash · Genie 4 안내. Veo 3.1 **미리보기판은 2026-10-22 종료**라고 적혀 있음 | 살아 있음 | [1] |
| Google Gemini API | Omni 프롬프트 가이드(긴 문서) | 날짜 없음. omni-1.1-flash는 2026-12-03부터 1.2로 자동 연결 | 살아 있음 | [2] |
| Google DeepMind | Gemini Omni 프롬프트 가이드 | 날짜 없음 | 살아 있음 | [3] |
| Google Cloud Vertex AI | Veo 프롬프트 가이드 | 날짜 없음. Gemini Omni Flash · Veo | 살아 있음 | [4] |
| Google Cloud Vertex AI | 영상 생성 모범 사례 | 날짜 없음 | 살아 있음 | [5] |
| Google Cloud (새 이름 페이지) | 영상 생성 모범 사례(위와 거의 같은 내용) | 날짜 없음 | 살아 있음 | [6] |
| Google Cloud Vertex AI | 텍스트로 영상 만들기(모델 · 길이 표) | 날짜 없음. 예시 응답 최신 날짜 2026-08-12 | 살아 있음 | [7] |
| Google Cloud 블로그 | Veo 3.1 프롬프트 가이드 | 2025-10-16. Veo 3.1 | 살아 있음. 일부 기능은 구버전 시점 설명 | [8] |
| Google Flow 도움말 | 「Create videos in Flow」 | 날짜 없음(©2026) | 살아 있음 | [9] |
| Google Flow 도움말 | 요금 · 크레딧 안내 | 날짜 없음(©2026) | 살아 있음 | [10] |
| Runway | Academy 프롬프트 가이드(사진→영상) | 날짜 없음. Gen-4.5 | 살아 있음 | [11] |
| Runway | 블로그 「AI Video Prompting Guide」 | 2025-11-04. Gen-4 · Veo 3.x 등 | 살아 있음 | [12] |
| Kling | 텍스트→영상 가이드 | 2025-11-24. 「2.0」 모델 기준, 낡았을 수 있음 | 살아 있음 | [13] |
| Kling | 블로그 VIDEO 3.0 프롬프트 가이드 | 2026-08-07. VIDEO 3.0 | 살아 있음 | [14] |
| Luma | 「Text-to-Video Prompts」 | 2026-09-22. Ray 3.2 | 살아 있음 | [15] |
| Luma | 카메라 움직임 프롬프트 | 2026-08-19. Ray 3.2 | 살아 있음 | [16] |
| Luma | 카메라 각도 프롬프트 30가지 | 2026-10-27. Ray 3.2 | 살아 있음 | [17] |
| Adobe Firefly | 영상 만들기 학습 페이지 | 2025-12-08. Firefly Video | 살아 있음 | [18] |
| Adobe Firefly | AI 영상 프롬프트 가이드 | 날짜 없음(©2026) | 살아 있음 | [19] |
| MiniMax(Hailuo) | 개발자 문서: 텍스트→영상 | 날짜 없음. Hailuo 2.3 · 02 | 살아 있음. 최신 H3가 따로 있다고 하나 이 문서에서는 미확인 | [20] |
| MiniMax(Hailuo) | 개발자 문서: 사진→영상 | 날짜 없음 | 살아 있음 | [21] |
| Pika | 도움말(FAQ) | 날짜 없음(©2026) | 살아 있음 | [22] |
| OpenAI Sora | Sora 2 프롬프트 가이드 | 2026-03 갱신, **「보관됨(archived)」 표시** | **종료됨**(참고로만 씀) | [23] |

못 연 문서(403·404·내용 없음)는 「미확인」 절에 따로 적었다. 후보였던 Midjourney는 공식 문서를 못 열어 이 표에 넣지 않았다.

읽은 도구 8곳(Google · Runway · Kling · Luma · Adobe · MiniMax · Pika · 종료된 Sora), 문서 23개.

## 요청문에 넣는 요소

| 도구 | 권하는 요소와 순서 | 번호 |
|---|---|---|
| Google (Veo 3.1 블로그) | 카메라 → 주인공 → 동작 → 장소 → 스타일 · 분위기(빛 포함) 순의 5칸 틀 | [8] |
| Google (Vertex 가이드) | 주인공, 동작, 장소, 카메라 각도, 카메라 움직임, 렌즈, 스타일, 시간 표현, 소리를 나열. 전부 넣을 필요는 없고 구체적일수록 좋다고 함 | [4] |
| Google (DeepMind Omni) | 샷 크기 · 카메라 움직임, 스타일, 빛, 장소, 동작을 고르는 메뉴로 제시. 순서는 필수 아님. 의도만 말해도 모델이 채운다고 함 | [3] |
| Google (Flow 도움말) | 주인공, 동작, 환경, 빛, 스타일을 자세히 | [9] |
| Runway | 카메라 움직임 → 장면 → 동작 → 세부 | [12] |
| Runway (사진→영상) | 사진이 이미 구도 · 인물 · 빛을 정하므로 **움직임만** 적기. 틀은 「카메라가 ~하는 동안 주인공이 ~한다」 | [11] |
| Kling | 주인공(모습 · 자세) → 주인공의 움직임 → 장면(앞 · 뒤 배경) → (선택) 카메라 · 빛 · 분위기 | [13] |
| Kling 3.0 | 주인공, 동작, 장면, 카메라, 빛 · 분위기. 고정 공식은 아니라고 함 | [14] |
| Luma | 주인공 · 동작 · 장소 · 카메라 · 스타일. 주인공과 동작을 첫 문장에. 50~80단어 | [15] |
| Luma (카메라) | 카메라 움직임 → 장면 → 동작 → 빛 · 스타일 | [16] |
| Adobe Firefly | 샷 종류 + 인물 + 동작 + 장소 + 분위기(스타일). 짧게 시작해 점점 구체적으로 | [18][19] |
| Pika | 주인공, 일어나는 일, 장소, 빛, 스타일, 카메라 움직임을 구체적으로 | [22] |
| MiniMax | 순서 안내 없음. 카메라는 대괄호 명령어를 쓰면 정확하다고 함 | [20] |
| Sora(종료) | 장면 설명과 촬영·동작·대사 부분을 나눠 쓰기 | [23] |

- 앞쪽에 쓴 말이 더 세게 반영된다고 직접 말하는 곳: Luma [15][16]. 다른 곳은 그런 말이 없다(미확인).
- 막연한 칭찬어(cinematic, beautiful, stunning 등)보다 빛의 방향 · 렌즈 같은 구체어를 쓰라는 곳: Luma [15]. Google도 구체성을 권한다 [4][5].

## 카메라를 말하는 법

문서가 예로 든 낱말이다. 「도구가 알아듣는다고 명시한 닫힌 목록」은 MiniMax 하나뿐이고, 나머지는 권장 예시다.

| 구분 | 낱말(문서 표기 그대로) | 번호 |
|---|---|---|
| 샷 크기 · 각도 (Google) | Eye-level, Low-angle, High-angle, Bird's-eye, Worm's-eye, Dutch angle, Close-up, Extreme close-up, Medium shot, Full shot, Wide shot / establishing shot, Over-the-shoulder, Point-of-view | [4] |
| 카메라 움직임 (Google) | Static (fixed), Pan, Tilt, Dolly (in/out), Truck, Pedestal, Zoom, Crane, Aerial / drone, Handheld, Whip pan, Arc | [4] |
| 렌즈 · 초점 (Google) | Wide-angle, Telephoto, Shallow depth of field, Deep depth of field, Lens flare, Rack focus, Fisheye, Dolly zoom, Macro, Soft focus | [4][8] |
| Omni 가이드 | static, locked off, fixed, push in, punch in, dolly zoom, one continuous shot, oner, natural smartphone zoom, webcam style, tracking shot, drone shot, handheld shot | [2][3] |
| Runway | locked tripod, handheld steady, dolly forward / backward, tracking, crane, pans, tilts, whip pans, orbit, dolly zoom, FPV, drone ascending, crash zoom, locked-off camera, natural camera shake | [11][12] |
| Kling | ultra-wide, close-ups, telephoto, low-angle, high-angle, aerial, bokeh, depth of field(2.0 가이드). 3.0: close-up, wide shot, low angle, slow push-in, pan, tilt, tracking shot, Extreme Close up, Medium Close up, Full Body Shot, Establishing Wide Shot. 속도어 Slow / Steady / Quick | [13][14] |
| Luma | 움직임: pan, tilt, dolly, zoom, tracking, crane, orbit. 각도 30가지(Eye Level, Low Angle, High Angle, Dutch Angle, Bird's-Eye, Close-Up, Over-the-Shoulder, POV, Two-Shot, Cowboy Shot 등) | [15][16][17] |
| Adobe Firefly | close-up, wide shot, aerial view, over-the-shoulder, slow zoom, pan, tilt, handheld, tracking shot. 화면 설정에서 샷 크기 · 각도 · 움직임을 고를 수 있고 움직임은 한 번에 하나만 선택 | [18][19] |
| MiniMax (닫힌 15개) | `[Truck left]` `[Truck right]` `[Pan left]` `[Pan right]` `[Push in]` `[Pull out]` `[Pedestal up]` `[Pedestal down]` `[Tilt up]` `[Tilt down]` `[Zoom in]` `[Zoom out]` `[Shake]` `[Tracking shot]` `[Static shot]` | [20][21] |
| Sora(종료) | wide establishing, medium close-up, over-shoulder, eye level, low, aerial, tracking, slow dolly, push-in, handheld, shallow / deep depth of field, 35 mm, anamorphic | [23] |

**말하는 요령**

| 요령 | 말하는 곳 | 번호 |
|---|---|---|
| 카메라 움직임은 한 가지만 | Runway(여러 개면 엉망), Luma(한 가지 + 질감 한 가지까지), Sora(한 샷에 하나) | [12][15][16][23] |
| 샷 크기와 각도를 짝으로 | Luma | [17] |
| 속도 부사 붙이기(slowly, smoothly 등) | Luma, Kling 3.0 | [14][16] |
| 카메라를 움직이지 않으려면 「고정된 카메라」로 긍정 서술 | Runway(locked-off camera remains perfectly still) | [11] |
| 전문 용어를 너무 쌓지 말 것 | Luma | [17] |
| 컷 없이 한 장면으로 | Omni(in a single continuous shot, no scene cuts), Runway(길이를 늘리고 continuous, seamless shot) | [2][11] |

- Omni는 기본값이 「여러 샷으로 이야기를 만드는 것」이라, 한 장면을 원하면 직접 말해야 한다 [2].

## 길이와 구성

| 도구 | 길이 | 구성 안내 | 번호 |
|---|---|---|---|
| Google Omni 1.2 Flash | 3~15초(기본 10초), 정수 초 | 길이를 요청 설정에 넣으면 문장 속 길이보다 우선 | [2][7] |
| Google Veo 3.1 | 4 · 6 · 8초(기본 8초). Lite 모델도 목록에 있음(미리보기) | 짧은 영상은 **한 순간에 집중**, 여러 사건은 클립을 따로 만들기 | [5][6][7][8] |
| Flow | 길이를 고를 수 있다고만 하고 목록은 없음. 무료는 하루 50크레딧 | 미확인(Veo 3.1 Lite · Omni Flash 길이 · 크레딧 소모량) | [9][10] |
| Runway | 한 프롬프트에 5~10초짜리 동작 하나. then · next 같은 순서어는 피함 | 한 동작 + 카메라 한 가지 | [12] |
| Kling | 5초 또는 10초(2.0 가이드). 5초에 끝날 만큼 단순하게. 개수 세기(몇 명, 몇 개)는 약함 | 3.0은 샷 여러 개 자동/직접 구성 지원 | [13][14] |
| Luma | 길이 안내 없음(미확인) | 한 가지 움직임 + 한 가지 동작 | [15] |
| MiniMax | 6초 또는 10초(1080P는 6초만) | 같은 대괄호에 움직임을 겹치면 동시에, 따로 쓰면 차례대로. 동시 3개 이하 권장 | [20][21] |
| Sora(종료) | 4 · 8 · 12 · 16 · 20초. 짧을수록 말을 잘 따름 | 샷마다 카메라 한 가지 + 동작 한 가지, 동작은 박자(beat)로 | [23] |

**짧은 영상 안을 구간으로 나누는 방법이 있는 도구**

| 도구 | 방법 | 번호 |
|---|---|---|
| Google Veo 3.1 | `[00:00-00:02]`처럼 구간마다 장면 · 소리를 적음(예시는 8초를 2초씩 4구간) | [8] |
| Google Omni | 말로 「몇 초 뒤에 ~」, 또는 `[0-5s]` 구간 표기. 특별한 문법은 없다고 함 | [2] |
| Google Omni | 이어 만들기(extend)는 한 번에 3~10초씩 붙여 최대 30초 | [2][3] |
| Kling 3.0 | 샷마다 내용 · 길이 · 샷 크기 · 카메라를 직접 지정 | [14] |
| Sora(종료) | 샷 블록을 따로 써서 한 프롬프트에 여러 샷 | [23] |

- 반대로 「한 번에 한 동작」을 권하는 곳이 더 많다 [5][6][12][13][15][23]. 구간 나누기는 Google · Kling이 지원하지만, Vertex 모범 사례는 한 순간에 집중하라고 한다 [5]. 두 안내가 같은 회사 안에서도 갈린다.

## 사진에서 영상 만들기

| 요령 | 말하는 곳 | 번호 |
|---|---|---|
| 선명하고 구도가 좋은 사진을 쓴다(주인공 · 빛 · 스타일을 사진에서 가져감) | Google | [5][6] |
| 프롬프트에는 **움직임만** 적는다. 사진에 이미 보이는 것을 다시 설명하면 결과가 나빠진다 | Google, Runway, Luma | [5][6][11][15] |
| 주인공은 「그 여성」「그들」처럼 일반 표현으로 가리킨다 | Google, Runway | [5][11] |
| 움직임은 세 가지로 나눠 지시: 카메라 움직임 / 주인공 움직임 / 주변(바람 · 물결) 움직임 | Google | [5][6] |
| 「움직여줘」처럼 막연하면 약하다. 구체적인 동작 · 카메라 · 환경 효과를 적는다 | Omni | [2] |
| 시작 프레임과 끝 프레임을 주고 그 사이 변화를 글로 적는다 | Google(Flow · Omni · Veo), Adobe | [2][3][8][9][18] |
| 사진에 번짐 · 먼지 같은 「움직이는 듯한 흔적」이 있으면 글과 충돌할 수 있다 | Runway | [11] |
| 같은 인물 · 물건이 필요하면 참고 이미지(reference)를 같이 준다. 제품 · 인물 참고 이미지는 단순한 배경이 좋고, 장소 · 스타일 참고에는 불필요한 인물이 없게 한다 | Flow, Kling 3.0, Pika, Luma | [9][14][17][22] |
| 긴 영상은 앞 영상의 마지막 프레임을 다음 영상의 사진으로 쓴다 | Runway | [11] |
| 참고 이미지를 「움직임의 본보기로만 쓰고 결과에는 나오지 않게」 요청할 수 있다(물고기 그림 예) | Omni | [2] |

## 소리 · 대사 · 글자

| 주제 | 안내 | 번호 |
|---|---|---|
| 소리를 원하면 분명히 적는다 | 효과음 · 주변 소리 · 대사를 각각 별도 문장으로 | [4] |
| 대사 쓰기 | 큰따옴표 안에 말을 넣고 누가 말하는지 적는다. 효과음은 `SFX:`, 주변 소리는 `Ambient noise:`로 시작하는 예시가 있음 | [8] |
| 대사 쓰기 (반대 안내) | Vertex 모범 사례는 큰따옴표를 쓰면 **말이 화면 글자로 찍힐 수 있으니** 큰따옴표 없이 「말하는 동작 뒤에 콜론(:)」을 쓰라고 한다 | [5][6] |
| 대사는 짧게 | Runway(간결하게), Sora(4초 샷에 한두 마디, 화자 이름을 일관되게), Kling 3.0(화자 이름 · 대사 · 말투를 붙여 쓰기) | [12][14][23] |
| 자막이 싫으면 | 「no subtitles」를 적는다 | [12] |
| 소리를 빼려면 | 「No dialogue」「No extra sound effects」처럼 짧게 적는다 | [2] |
| 발음이 틀리면 | 소리 나는 대로 철자를 적는다 | [12] |
| 목소리 일관성 | Flow에서는 Omni Flash + 참고 요소(ingredients) 방식에서만 음성 참고가 됨. 한 목소리만(단일 화자) | [9] |
| **화면 글자** (Omni) | 간판 · 가게 앞처럼 장면에 자연스럽게 나오는 글자는 **정확한 철자를 적으면** 읽히게 나온다고 함. 길이 제한은 문서에 없음 | [2][3] |
| **화면 글자** (Kling 3.0) | 정확한 글자, 위치, 붙는 면, 카메라 거리를 적고, 읽혀야 하면 **짧게** 쓴다 | [14] |
| 화면 글자의 한계 | 「이 글자 수를 넘으면 깨진다」는 식의 명시는 어느 문서에서도 확인하지 못했다. Runway 블로그 · Luma · Adobe · MiniMax · Pika 문서에는 영상 속 글자 안내가 없다 | [12][15][19][20][22] |
| 음성 편집 · 오디오 입력 | Omni는 지원하지 않는다 | [2] |

## 하지 말라는 것

| 하지 말 것 | 이유 · 대신 할 것 | 말하는 곳 | 번호 |
|---|---|---|---|
| 「~하지 마라」「no ~」식 부정문 | 모델이 그 말에 끌릴 수 있다. 원하는 모습을 긍정문으로 적는다(예: 「떨림 없는」 대신 「부드럽고 안정된 카메라」) | Runway | [11][12] |
| 부정문으로 「no」「don't」 쓰기 | 빼고 싶은 대상을 이름으로 적는다(예: 「건물이나 길이 없는 황량한 풍경」) | Google Veo | [4][8] |
| 카메라 움직임 여러 개 쌓기 | 흔들림 · 엉망이 된다 | Runway, Luma, Sora | [12][15][16][23] |
| 한 프롬프트에 사건 여러 개 | 결과가 뒤섞인다. 클립을 나눈다 | Google, Runway | [5][6][12] |
| 너무 긴 프롬프트 | 모델이 갇혀 부자연스러워짐(Runway), 80단어 넘으면 중요한 동작이 묻힘(Luma) | Runway, Luma | [11][15] |
| 막연한 칭찬어 | cinematic · beautiful · stunning 등은 효과가 약하다 | Luma | [15] |
| 서로 모순되는 방향 | 어두운 공포 분위기와 밝고 명랑한 분위기를 한 프롬프트에 | Adobe | [19] |
| 몇 개 · 몇 명을 정확히 세게 하기 | 모델이 개수를 잘 못 맞춘다 | Kling | [13] |
| 복잡한 물리 동작 | 공 튀기기, 높이 던지기 등은 어렵다 | Kling | [13] |
| 사진에 보이는 것을 다시 설명 | 결과가 나빠짐 | Google, Luma | [5][15] |
| 편집 요청을 장황하게 | 의도하지 않은 변화가 생긴다. 「바꿀 것만 + 나머지는 그대로」 | Omni | [2] |

**「빼고 싶은 것」을 적는 방법은 도구마다 다르다.**

| 방법 | 도구 | 번호 |
|---|---|---|
| 긍정문으로 바꿔 쓰기 | Runway, Google 가이드 | [4][8][11][12] |
| 별도 `negativePrompt` 항목에 빼고 싶은 것을 적기(Veo API 한정) | Google Veo | [7] |
| 프롬프트 안에 「No dialogue」처럼 짧은 제외문 적기(Omni는 별도 항목이 없음) | Google Omni | [2] |

## 고쳐 가며 만들기

| 요령 | 말하는 곳 | 번호 |
|---|---|---|
| 한 번에 한 가지만 바꾸고 비교 | Runway, Luma, Kling 3.0, Pika, Sora | [11][12][14][15][22][23] |
| 3~5개 만들어 보고 실패 유형(떨림 · 형태 변함 · 평범함)을 짚은 뒤 한 변수만 바꿈. 잘 된 문장은 틀로 저장 | Luma | [15] |
| 단순하게 시작해 하나씩 더하기 (또는 자세히 시작해 단계를 줄이기) | Runway | [11] |
| 가까워진 결과는 보관하고 「고칠 부분만」 적기. 계속 실패하면 카메라 고정 · 동작 줄이기 · 배경 비우기부터 | Sora(종료) | [23] |
| 수정은 바꿀 것만 말하고 「나머지는 그대로」를 붙임. 말하지 않은 요소는 대체로 유지됨 | Omni | [2][3] |
| 같은 인물 · 물건 유지: 같은 인물 설명 · seed · 참고 이미지를 되풀이해서 | Vertex, Luma, Pika, Kling 3.0 | [5][14][17][22] |
| 거친 시안은 낮은 화질로 먼저 만들고 완성되면 올림 | Adobe | [18] |
| 처음엔 Gemini 같은 도구로 프롬프트를 풍부하게 다듬어 쓰기 | Google(Flow · Vertex · Veo 블로그) | [5][8][9] |
| 변형을 여러 개 만들게 시키기(Agent) | Flow | [9] |
| 프롬프트에서 기능이 안 먹으면 요청 설정을 본다(길이 · 화면비는 글이 아니라 설정이 우선) | Omni, Sora | [2][23] |

**한국어(영어 외 언어) 요청문**

| 도구 | 안내 | 번호 |
|---|---|---|
| Google Omni | 영어는 완전 지원. 다른 언어는 **평가하지 않았고 결과가 들쭉날쭉할 수 있음** | [2] |
| Kling 3.0 | 대사 언어로 중국어 · 영어 · 일본어 · 한국어 · 스페인어 지원, 사투리 · 억양도 가능. 요청문(글) 언어 자체의 안내는 미확인 | [14] |
| Vertex · Flow · Veo 블로그 · Runway · Luma · Adobe · Pika · MiniMax | 한국어 안내 없음(미확인) | [4][5][7][9][11][15][19][20][22] |

## 여러 도구가 공통으로 권하는 것

「●」는 해당 도구의 공식 문서가 그렇게 말함. 「—」는 그 도구 문서에서 확인 못 함(그 도구가 반대한다는 뜻 아님). Sora는 종료되어 참고만.

| 권고 | Google | Runway | Kling | Luma | Adobe | MiniMax | Pika | Sora(종료) |
|---|---|---|---|---|---|---|---|---|
| 주인공 · 동작 · 장소 · 카메라 · 빛 · 스타일을 나눠 구체적으로 | ● [3][4][8][9] | ● [12] | ● [13][14] | ● [15] | ● [18][19] | — | ● [22] | ● [23] |
| 카메라는 전문 낱말로 직접 말하기 | ● [4][8] | ● [11][12] | ● [13][14] | ● [15][16][17] | ● [18][19] | ● [20] | ● [22] | ● [23] |
| 카메라 움직임은 한 가지만 | — | ● [12] | — | ● [15][16] | ●(화면에서 하나만 선택) [18] | △ 동시 3개 이하 [20] | — | ● [23] |
| 짧은 영상에는 한 순간 · 한 동작 | ● [5][6] | ● [12] | ● [13](5초에 끝날 만큼 단순) | ● [15] | — | — | — | ● [23] |
| 사진에서 시작할 때는 움직임만 적기 | ● [5][6][2] | ● [11] | — | ● [15] | — | — | △ 같은 참고 이미지 재사용 [22] | △ 첫 프레임 + 다음 일을 글로 [23] |
| 빼고 싶은 것은 긍정문 · 있는 것으로 바꿔 쓰기 | ● [4][8] | ● [11][12] | — | — | — | — | — | — |
| 한 번에 한 가지만 바꿔 가며 고치기 | ● [2][3] | ● [11][12] | ● [14] | ● [15] | — | — | ● [22] | ● [23] |
| 같은 인물 · 물건은 참고 이미지로 유지 | ● [3][9] | ● [11](마지막 프레임을 다음 시작으로) | ● [14] | ● [17] | ● [18](시작 · 끝 사진) | — | ● [22] | ● [23] |
| 소리 · 대사는 따로 적고 대사는 짧게 | ● [4][8] | ● [12] | ● [14] | — | — | — | — | ● [23] |
| 막연한 말 대신 구체어 | ● [4][5][9] | ● [11][12] | ● [13] | ● [15] | ● [18] | ● [20] | ● [22] | ● [23] |
| 프롬프트를 너무 길게 쓰지 않기 | ●(편집 시) [2] | ● [11] | ● [13](단순하게) | ● [15] | — | △ 길이 상한 2,000자 [20] | — | ● [23] |

- 도구 8개 중 5개 이상이 같은 말을 하는 것: 「구체적으로 나눠 쓰기」「카메라는 낱말로 직접」「한 번에 하나만 바꾸기(6곳)」. 「카메라 한 가지만」은 5곳, 「사진은 움직임만」은 Google · Runway · Luma 3곳이라 약하다.
- 도구마다 갈리는 것: 빼고 싶은 것을 쓰는 법(긍정문 vs 짧은 제외문 vs 별도 항목), 대사에 큰따옴표를 쓰는지, 한 영상 안을 구간으로 나눌지.

## 수업에 쓸 만한 방법 (제안)

아래는 위 사실을 바탕으로 한 **제안**이다. 40~60대가 폰으로 8초 영상을 한 번 만들어 보는 수업을 가정했다. Flow 무료 계정에서 실제로 되는지는 확인하지 않았다.

| # | 제안 | 근거 | 약한 점 |
|---|---|---|---|
| 1 | **한 영상에 장면 하나, 동작 하나.** 8초에는 「한 순간」만 고르게 한다 | [5][6][12][13][15][23] | 구간 나누기를 권하는 도구도 있어 [8], 욕심 많은 수강생은 두 장면을 넣고 싶어 함 |
| 2 | **다섯 칸 문장 틀**: 카메라 → 주인공 → 동작 → 장소 → 빛 · 분위기. 칸마다 한 줄씩 적는 종이 양식으로 쓴다 | [8][4][13][18] | 순서는 도구마다 조금씩 다르다. 순서보다 칸을 채우는 게 핵심이라고 보면 됨 |
| 3 | **카메라는 쉬운 말 6개 중 하나만**: 고정(static) · 가까이(close-up) · 멀리(wide shot) · 올려다봄(low angle) · 천천히 다가감(push in) · 좌우로 훑음(pan). 움직임은 하나만 쓴다 | [4][12][15][16][20] | 도구가 한국어 낱말을 알아듣는지 확인 못 함. 영어 낱말을 보여 주는 카드가 안전 |
| 4 | **「빼고 싶은 것」은 「~없는」으로 쓰지 말고 있는 모습으로** 바꿔 쓴다(「사람 없는 거리」→「한적한 빈 거리」). 소리를 끄고 싶을 때만 「No dialogue」처럼 짧게 | [8][11][12] vs [2] | Omni는 짧은 제외문을 권하므로 두 안내가 엇갈림 → 수업 전에 Flow에서 시험 |
| 5 | **사진 한 장에서 시작**: 가게 사진을 올리고, 글은 「움직임만」 적는다(예: 「천천히 다가가고, 문 앞의 천이 바람에 흔들린다」). 사진에 있는 것을 다시 설명하지 않는다 | [5][6][2][11][15] | 폰 사진의 화질 · 사진 속 번짐이 결과에 영향([11]) |
| 6 | **한 번에 하나만 바꿔 3번 돌려 비교**한다(1회: 기본, 2회: 카메라만, 3회: 빛만). 마음에 든 문장은 옆에 저장 | [11][12][15][22] | Flow 무료는 하루 50크레딧이고 한 번에 얼마 드는지는 미확인 [10] → 횟수 한도를 수업 전에 재야 함 |
| 7 | **화면 글자는 짧게, 간판처럼 장면 속 물건에** 정확한 철자로. 가게 이름 같은 중요한 글자는 영상에 맡기지 말고 완성 후 폰 앱에서 얹는 쪽이 안전(이 부분은 문서 근거가 아니라 한계 미확인에서 나온 판단) | [2][14] | 길이 한계가 어느 문서에도 없어서 수업 전에 한국어 글자로 시험해야 함 |
| 8 | **소리는 별도 한 문장, 대사는 한 줄만**. 큰따옴표 때문에 대사가 글자로 찍히면 콜론 방식으로 바꿔 본다 | [4][5][8][12][23] | 큰따옴표 vs 콜론 안내가 엇갈림. Flow에서 어느 쪽이 되는지 미확인 |

가장 약한 부분: 위 낱말과 틀은 전부 영어 기준 공식 문서에서 나왔고, 한국어 요청문에서도 똑같이 통하는지는 Google 문서가 「평가 안 함」이라고 밝혔다 [2]. 수업 전에 강사가 Flow에서 한국어로 직접 한 번씩 시험해야 한다.

## 미확인

| 항목 | 상태 |
|---|---|
| Flow 무료 계정에서 Veo 3.1 Lite · Omni Flash 1.2 각각의 길이, 크레딧 소모량, 하루 몇 번 가능한지 | Flow 도움말에 없음 [9][10]. Vertex 문서에는 Veo 3.1 Lite가 미리보기로 있음 [7] |
| Flow가 Omni · Veo에 쓰는 프롬프트 규칙이 위 Google 문서와 완전히 같은지 | 미확인 |
| 한국어 요청문 효과 | Google은 「다른 언어는 평가 안 함」 [2], 그 밖 도구는 안내 없음 |
| 영상 속 글자의 길이 · 글자 수 한계 | 어느 문서에도 수치 없음. Kling은 「짧게」 [14] |
| Runway 도움말(help.runwayml.com) 전체 | 접속 거부(403)로 못 읽음. Gen-4.5 텍스트→영상 가이드는 읽지 못함 |
| Adobe 도움말(helpx.adobe.com) 프롬프트 글 | 접속 거부(403). 대신 Adobe 학습 페이지 [18], 가이드 [19]를 읽음 |
| Midjourney 영상 공식 문서 | 접속 거부(403)로 못 읽음. 검색 요약만 봤으므로 이 파일에 넣지 않음 |
| Luma 도움말(Ray3 프롬프트 팁 · 정지 카메라) | 404로 못 읽음 |
| Kling 사진→영상 가이드 · Kling API 문서 | 내용 없음/미확인. 3.0 글은 시작 프레임 방식을 다루지 않는다고 함 [14] |
| Google 「Flow 5가지 팁」 블로그 | 접속 오류로 못 읽음 |
| MiniMax 최신 H3 모델의 프롬프트 규칙 | 읽은 문서는 Hailuo 2.3 · 02 기준. 대괄호 명령이 H3에도 되는지 미확인 |
| Pika 전용 프롬프트 가이드 | FAQ만 읽음 [22]. 별도 가이드는 못 찾음 |
| Sora 종료 시점 | 아래 외부 정보만 있음(검증 안 됨). 읽은 OpenAI 문서에는 「보관됨」 표시만 있음 [23] |
| 「외부, 검증 안 됨」: 검색 결과 요약에서 본 정보 | Sora 앱 종료 2026-04-26, API 종료 예정 2026-09-24(뉴스 요약, 직접 확인 못 함). 이 파일의 어떤 권고도 이 정보에 의존하지 않는다 |
| 「외부, 검증 안 됨」: Luma 도움말 · Hailuo 비공식 가이드 · Kling 제3자 가이드 | 검색에만 나왔고 열지 않음. 쓰지 않았다 |

## 출처

전부 2026-12-04에 직접 열어 읽었다(「Sora」 외부 뉴스는 열지 않음).

1. Google, 영상 생성 개요(Gemini Omni Flash · Genie 4 · Veo 3.1 종료 안내): https://aistudio.google.com/docs/video
2. Google, Gemini Omni 프롬프트 가이드(Gemini API 문서): https://aistudio.google.com/docs/omni
3. Google DeepMind, Gemini Omni Prompt Guide: https://deepmind.google/models/gemini-omni/prompt-guide/
4. Google Cloud, Veo on Vertex AI video generation prompt guide: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide
5. Google Cloud, Best practices for Veo on Vertex AI: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/best-practice
6. Google Cloud, Best practices for generating videos(Gemini Enterprise Agent Platform): https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/best-practice
7. Google Cloud, Generate videos from text prompts(모델 · 길이 · 해상도 · negativePrompt): https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/generate-videos-from-text
8. Google Cloud 블로그, The ultimate prompting guide for Veo 3.1(2025-10-16): https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1
9. Google Flow 도움말, Create videos in Flow: https://support.google.com/flow/answer/16353334?hl=en
10. Google Flow 도움말, 요금 · 크레딧 안내: https://support.google.com/flow/answer/16353333?hl=en
11. Runway Academy, Prompt guide(Gen-4.5 사진→영상): https://academy.runway.com/prompt-guide
12. Runway, AI Video Prompting Guide: 92 Ready-to-Use Prompts(2025-11-04): https://runway.com/resources/ai-video-prompting-guide
13. Kling, Text-to-Video prompt guide(2025-11-24): https://kling.ai/quickstart/text-to-video-prompt-guide
14. Kling, Kling VIDEO 3.0 prompt guide 블로그(2026-08-07): https://kling.ai/blog/kling-ai-prompt-guide
15. Luma, Text-to-Video Prompts(2026-09-22): https://lumalabs.ai/news/text-video-prompts
16. Luma, AI camera movement prompts(2026-08-19): https://lumalabs.ai/news/ai-camera-movement-prompts
17. Luma, Camera angle prompts(2026-10-27): https://lumalabs.ai/news/camera-angle-prompts
18. Adobe Firefly, Create AI video with text prompts(2025-12-08): https://www.adobe.com/learn/firefly/web/create-ai-video-with-text-prompts
19. Adobe Firefly, AI video prompts guide: https://www.adobe.com/in/products/firefly/discover/ai-video-prompts-guide.html
20. MiniMax API 문서, Text-to-Video(카메라 명령 15개): https://platform.minimax.io/docs/api-reference/video-generation-t2v
21. MiniMax API 문서, Image-to-Video: https://platform.minimax.io/docs/api-reference/video-generation-i2v
22. Pika, 도움말(FAQ): https://pika.art/faq
23. OpenAI, Sora 2 prompting guide(**종료된 서비스**, 보관됨 표시, 2026-03 갱신): https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide
