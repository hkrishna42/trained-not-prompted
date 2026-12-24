"""Scratch review check (test-engineer, T2.7 round 3; not a lab file): does text.py read a fence that
CommonMark 0.31.2 4.5 would not, because the opening or closing fence is indented by four or more spaces
or a tab? Run from the clean copy's root: uv run --locked --no-editable python <this> <out_dir>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
sys.path.insert(0, str(Path.cwd() / "tests/sim"))
import simkit as K  # noqa: E402

shutil.copy(__file__, OUT / Path(__file__).name)
tx = K.sg().text
env = K.env_for(K.make_world(n=3, t=4, sku={"price_range": [[0, 7], [3, 6], [2, 7]]}))
env.reset(seed=0)
obs = env.step({"price": np.array([3, 4, 2]), "order": np.zeros(3, dtype=np.int64)})[0]
body = json.dumps({"skus": {"S01": {"order": 1}, "S02": {"order": 2}, "S03": {"order": 3}}})
cases = {"opening indented 3 spaces (CommonMark: a fence)": "   ```json\n" + body + "\n```",
         "opening indented 4 spaces (CommonMark: indented code, not a fence)": "    ```json\n" + body + "\n```",
         "opening indented by a tab (CommonMark: indented code)": "\t```json\n" + body + "\n```",
         "closing indented 8 spaces (CommonMark: not a closing fence, so unclosed)": "```json\n" + body + "\n        ```"}
out = {}
for name, reply in cases.items():
    _, r = tx.parse_reply(reply, obs, env.action_space)
    out[name] = {"fence_matched": tx.FENCE.fullmatch(reply) is not None, "parsed": bool(r["parsed"])}
(OUT / "result.json").write_text(json.dumps({"metrics": out}, indent=1) + "\n")
print(json.dumps(out, indent=1))
