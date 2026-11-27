# 조사: Codex가 AGENTS.md를 읽는 크기 한도

확인일 2026-11-26

## 결론
- 한도: 기본 32 KiB(32768바이트). 설정 이름 `project_doc_max_bytes`(config.toml).
- 넘으면: 잘린다(무시가 아니다). 한도에 닿으면 Codex가 더 이상 지침 파일을 추가하지 않아 뒤쪽 내용이 빠진다. 가이드는 한도를 올리거나 하위 폴더로 나누라고 한다.
- 같은 폴더의 다른 md(예: 품질기준.md): 자동으로 읽지 않는다. 기본은 AGENTS.override.md · AGENTS.md만 읽고, `project_doc_fallback_filenames`에 적은 이름만 추가로 읽는다. 따라서 AGENTS.md나 요청문이 파일 경로를 가리켜야 하고, 에이전트가 그 파일을 열어야 읽는다.

## 출처와 원문
1. 공식 가이드(developers.openai.com/codex/guides/agents-md, 현재 learn.chatgpt.com/docs/agent-configuration/agents-md 로 이동)
   - 원문: "(32 KiB by default)"
   - 원문: "Filenames not on this list are ignored for instruction discovery."
   - 원문: "Raise the limit or split instructions across nested directories when you hit the cap."
   (WebFetch 요약 결과에서 인용. 페이지 원문 직접 대조는 못 함)
2. 저장소 이슈(github.com/openai/codex) 검색 결과 요약
   - #7138: 한도 초과 시 경고 없이 잘림
   - #13386: 뒤쪽 지침이 모델에 전달되지 않고 경고도 없음
   - #36371: 한도가 파일별인지 누적인지 문서가 엇갈림. 코드는 누적이라는 보고
   (이슈 본문 직접 열람은 못 함. 검색 요약 의존)

## 미확인
- 소스 코드(project_doc.rs)의 상수 원문: URL을 찾지 못해(404) 직접 확인 못 함.
- 한도가 파일별인지 누적인지: 문서끼리 엇갈림. 누적이라는 것은 이슈 보고일 뿐.
- 전역 ~/.codex/AGENTS.md가 한도에 포함되는지: 미확인.
- Codex 앱(데스크톱)에서 같은 한도인지: 미확인.
- 한도 초과 시 경고가 뜨는 버전 여부: 미확인(이슈상 경고 없음).

## 설계 함의
- 이 저장소 AGENTS.md 크기는 이 조사에서 재지 않았다. 32768바이트 이내인지 별도 확인 필요.
- 품질기준.md는 AGENTS.md에 경로를 적어 두거나 요청문에 명시해야 한다.
