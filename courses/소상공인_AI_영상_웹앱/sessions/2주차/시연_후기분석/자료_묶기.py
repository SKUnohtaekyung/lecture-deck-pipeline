# 자료/ 폴더의 md 파일을 사이트가 읽을 수 있는 data.js 하나로 묶는다.
# 자료를 고친 뒤에 실행: python 자료_묶기.py
import json
import pathlib

here = pathlib.Path(__file__).resolve().parent
docs = []
for p in sorted((here / "자료").glob("*.md")):
    docs.append({"file": p.name, "text": p.read_text(encoding="utf-8")})

out = here / "data.js"
out.write_text(
    "// 자료_묶기.py가 만든 파일 — 직접 고치지 말고 자료/ md를 고친 뒤 다시 만든다\n"
    "window.REVIEW_DOCS = " + json.dumps(docs, ensure_ascii=False, indent=1) + ";\n",
    encoding="utf-8",
)
print(f"data.js: 자료 {len(docs)}개")
