"""The draw of the secret part of the world key (env_spec 13; V18 of docs/review_responses/T2.9a-words.md). It is made once, by
run-operator, in a registered run from committed code, after Hari has approved the rule and before T2.4's first run that reads
M5 sales or prices:

  ./h run exec --actor run-operator --arm world-secret --kind dev --task T2.6 -- \\
      uv run --locked --no-editable python -m scripts.draw_secret [--decision D-dddd]

(kind dev, because the harness asks an analysis for its input runs and this one has none).

It writes 64 hexadecimal digits, with no line break, as the only content of world-secret.txt in the run's blobs/ folder, which
git ignores, and prints only the file's SHA-256, which its result.json repeats. scripts/worlds.py takes both (--secret,
--secret-sha256).

Exit status 0, or 2 if it is refused, and then nothing was drawn: outside a registered run of kind dev that counts; while git
shows a change in the code; with a --decision that docs/decisions does not have; and as long as any run holds a secret part,
unless --decision names Hari's decision for a new draw. That the decision is Hari's, and is the right one, is for the lead to
see before the run.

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

from scripts.worlds import ROOT, uncommitted, unregistered

NAME = "world-secret.txt"


def decision(text: str) -> str:
    if not re.fullmatch(r"D-\d{4,}", text):
        raise argparse.ArgumentTypeError("must be a decision's ID, D- and its number")
    return text


def holds_one(run: Path) -> bool:
    """A run with the file, or with the record of its draw: git ignores blobs/, so a clone or a tidied folder has that alone."""
    try:
        return (run / "blobs" / NAME).exists() or "drawn" in json.loads((run / "result.json").read_text())["metrics"]
    except (OSError, ValueError, KeyError, TypeError):  # no result.json, or another form of one
        return False


def refused(why: str) -> int:
    print(f"refused: {why}")
    return 2


def main(argv) -> int:
    p = argparse.ArgumentParser(prog="python -m scripts.draw_secret", description="Draw the secret part of the world key, once.", allow_abbrev=False)
    p.add_argument("--decision", type=decision, metavar="D-dddd", help="Hari's decision for a new draw, when a run holds one already")
    a = p.parse_args(argv)
    if bad := unregistered("dev"):
        return refused(f"{', '.join(bad)}: the draw is made in a registered run of kind dev only, with its ID and its folder, and not in a trial (env_spec 13)")
    if changed := uncommitted():
        return refused(f"the draw is made by committed code only (env_spec 13), and git shows a change in {', '.join(changed)}")
    if a.decision and not any((ROOT / "docs" / "decisions").glob(f"{a.decision}-*.md")):
        return refused(f"--decision: docs/decisions has no {a.decision}")
    run = Path(os.environ["HARNESS_RUN_DIR"])
    holders = sorted(r.name for r in run.parent.iterdir() if holds_one(r))
    if holders and (not a.decision or run.name in holders):
        return refused(f"{', '.join(holders)} holds a secret part already, and a new draw needs a run of its own and Hari's decision (env_spec 13)")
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
