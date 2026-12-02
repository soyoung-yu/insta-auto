import json
from pathlib import Path
import truststore; truststore.inject_into_ssl()
from hanip.content import Post
from hanip.pipeline import full_caption
from hanip.render import render_post, write_preview
from hanip.config import load_settings
s = load_settings()
out = Path("out/0016")
d = json.loads((out/"post.json").read_text())
# 1장: 제목에서 괄호 설명 빼기
d["cover"]["title"] = "API 인증이 뭐야?"
# 2장: 표지 질문("API 인증이 뭐야?")에 바로 답하는 문장
d["definition"] = {
    "definition": "API를 부른 쪽이 누구인지 확인하는 거야.",
    "rows": [
        {"label": "확인 방법", "value": "요청에 토큰 첨부"},
        {"label": "토큰", "value": "로그인 후 받는 증표"},
        {"label": "JWT", "value": "정보+서명 담은 토큰"},
    ],
}
post = Post.model_validate(d)
for p in out.glob("slide-*.jpg"): p.unlink()
res = render_post(post, number=16, theme="dark", handle=s.account_handle, out_dir=out)
print("overflow:", res.overflow)
(out/"post.json").write_text(post.model_dump_json(indent=2))
report = (out/"factcheck.txt").read_text() if (out/"factcheck.txt").exists() else ""
paths = sorted(out.glob("slide-*.jpg"))
write_preview(paths, full_caption(post), out, report=report)
print(len(paths))
