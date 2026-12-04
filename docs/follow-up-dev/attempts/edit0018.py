import json
from pathlib import Path
import truststore; truststore.inject_into_ssl()
from hanip.content import Post
from hanip.pipeline import full_caption
from hanip.render import render_post, write_preview
from hanip.config import load_settings
s = load_settings()
out = Path("out/0018")
d = json.loads((out/"post.json").read_text())
# 3장: 웹훅의 구성 요소(발신/수신)가 아니라, 웹훅과 대안(폴링)의 차이
d["compare"] = {
    "a": {"name": "웹훅", "caption": "생기면 저쪽이 알려 줘", "rows": [
        {"label": "누가", "value": "저쪽이 보냄"},
        {"label": "언제", "value": "일 생길 때만"},
        {"label": "낭비", "value": "거의 없음"}]},
    "b": {"name": "폴링", "caption": "내가 계속 물어봐", "rows": [
        {"label": "누가", "value": "내가 물어봄"},
        {"label": "언제", "value": "정해진 간격"},
        {"label": "낭비", "value": "빈 응답 많음"}]},
    "conclusion": "웹훅은 일이 생길 때만 와",
}
# 흐름 색: a/b가 웹훅/폴링으로 바뀌었으니 발신·수신 색 구분은 쓰지 않음
for st in d["steps"]["steps"]:
    st["who"] = "other"
post = Post.model_validate(d)
for p in out.glob("slide-*.jpg"): p.unlink()
res = render_post(post, number=18, theme="dark", handle=s.account_handle, out_dir=out)
print("overflow:", res.overflow)
(out/"post.json").write_text(post.model_dump_json(indent=2))
report = (out/"factcheck.txt").read_text() if (out/"factcheck.txt").exists() else ""
paths = sorted(out.glob("slide-*.jpg"))
write_preview(paths, full_caption(post), out, report=report)
print(len(paths))
