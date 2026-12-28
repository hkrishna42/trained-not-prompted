"""The draw of the secret part of the world key (env_spec 13; V18 of docs/review_responses/T2.9a-words.md). It is made once, by
run-operator, in a registered run from committed code, after Hari has approved the rule and before T2.4's first run that reads
M5 sales or prices:

  ./h run exec --actor run-operator --arm world-secret --kind dev --task T2.6 -- \\
      uv run --locked --no-editable python -m scripts.draw_secret [--decision D-dddd]

(kind dev, because the harness asks an analysis for its input runs and this one has none).

It writes 64 hexadecimal digits, with no line break, as the only content of world-secret.txt in the run's blobs/ folder, which
git ignores, and prints only the file's SHA-256. scripts/worlds.py takes both (--secret, --secret-sha256). As long as any run's
blobs/ folder holds a file of that name it refuses, unless --decision names Hari's decision for a new draw. Exit status 0, or 2
if it is refused.

NEVER TRY IT IN A RUN OF THIS LAB, not even as a smoke run: the trial would be the draw. tests/worlds/test_draw_secret.py gives
it a folder of its own.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import sys
from pathlib import Path

NAME = "world-secret.txt"


def decision(text: str) -> str:
    if not re.fullmatch(r"D-\d{4,}", text):
        raise argparse.ArgumentTypeError("must be a decision's ID, D- and its number")
    return text


def main(argv) -> int:
    p = argparse.ArgumentParser(prog="python -m scripts.draw_secret", description="Draw the secret part of the world key, once.", allow_abbrev=False)
    p.add_argument("--decision", type=decision, metavar="D-dddd", help="Hari's decision for a new draw, when a run holds one already")
    a = p.parse_args(argv)
    if not os.environ.get("HARNESS_RUN_DIR"):
        print("refused: the draw is made in a registered run only (env_spec 13)")
        return 2
    run = Path(os.environ["HARNESS_RUN_DIR"])
    holders = sorted(f.parents[1].name for f in run.parent.glob(f"*/blobs/{NAME}"))
    if holders and (not a.decision or run.name in holders):
        print(f"refused: {', '.join(holders)} holds a secret part already, and a new draw needs a run of its own and Hari's decision (env_spec 13)")
        return 2
    digits = secrets.token_hex(32)
    (run / "blobs").mkdir(exist_ok=True)
    with open(run / "blobs" / NAME, "x") as f:
        f.write(digits)
    sha256 = hashlib.sha256((run / "blobs" / NAME).read_bytes()).hexdigest()
    (run / "result.json").write_text(json.dumps({"metrics": {"drawn": 1}, "sha256": sha256, "decision": a.decision}, indent=1) + "\n")
    print(sha256)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
