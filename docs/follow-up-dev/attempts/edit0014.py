import json
from pathlib import Path
import truststore; truststore.inject_into_ssl()
from hanip.content import Post
from hanip.pipeline import full_caption
from hanip.render import render_post, write_preview
from hanip.config import load_settings
s = load_settings()
out = Path("out/0014")
d = json.loads((out/"post.json").read_text())
# 2장: API가 뭔지 → REST API와의 관계 → REST의 핵심 규칙
d["definition"] = {
    "definition": "자원마다 주소를 주고, 메서드로 다루는 API야.",
    "rows": [
        {"label": "API란", "value": "프로그램끼리 부르는 창구"},
        {"label": "관계", "value": "API를 만드는 한 방식"},
        {"label": "다른 방식", "value": "GraphQL·gRPC 등"},
    ],
}
# 3장: 다른 방식(GraphQL)과 차이
d["compare"] = {
    "a": {"name": "REST", "caption": "자원마다 주소", "rows": [
        {"label": "주소", "value": "자원마다 따로"},
        {"label": "요청", "value": "메서드+주소"},
        {"label": "응답", "value": "정해진 모양"}]},
    "b": {"name": "GraphQL", "caption": "주소 하나에 질문", "rows": [
        {"label": "주소", "value": "주소 1개"},
        {"label": "요청", "value": "쿼리로 질문"},
        {"label": "응답", "value": "고른 것만"}]},
    "conclusion": "둘 다 API, 요청 방식이 달라",
}
# 4장: 다른 방식 목록
for it in d["confusion"]["items"]:
    if it["wrong"] == "API는 다 REST API야":
        it["right"] = "GraphQL·gRPC·SOAP도 API 방식이야"
# 6장: JSON만이 아니라는 4장과 어긋나지 않게
d["steps"]["steps"][-1]["text"] = "처리 결과를 응답"
post = Post.model_validate(d)
for p in out.glob("slide-*.jpg"): p.unlink()
res = render_post(post, number=14, theme="dark", handle=s.account_handle, out_dir=out)
print("overflow:", res.overflow)
(out/"post.json").write_text(post.model_dump_json(indent=2))
report = (out/"factcheck.txt").read_text() if (out/"factcheck.txt").exists() else ""
paths = sorted(out.glob("slide-*.jpg"))
write_preview(paths, full_caption(post), out, report=report)
print(len(paths))
