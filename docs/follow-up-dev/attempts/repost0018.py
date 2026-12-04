import time
from pathlib import Path
import truststore; truststore.inject_into_ssl()
from hanip import instagram as ig
from hanip.config import load_settings
from hanip.content import Post
from hanip.pipeline import full_caption, Deps
from hanip.publish_images import publish_images
from hanip.state import load_state, save_state
N = 18
s = load_settings(); out = Path(f"out/{N:04d}")
post = Post.model_validate_json((out/"post.json").read_text())
caption = full_caption(post)
paths = sorted(out.glob("slide-*.jpg")); assert len(paths) == 9
st = load_state(s.state_path); h = st.history[-1]; assert h.number == N
client = Deps().make_instagram(s)
assert client.find_by_caption_head(ig.caption_head(caption)) is None, "already on the account"
urls = publish_images(paths, number=N, repo_dir=s.repo_dir, base_url=s.image_base_url)
container = client.prepare_carousel(urls, caption)
try:
    media_id = client.publish(container)
except Exception as e:
    print("publish error:", e); time.sleep(60)
    media_id = client.find_by_caption_head(ig.caption_head(caption))
    assert media_id, "not live; nothing recorded"
h.media_id = media_id; save_state(st, s.state_path)
print("media_id", media_id); print(client.usage_summary())
