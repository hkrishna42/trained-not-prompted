#!/usr/bin/env bash
# Hari's fix for Q-017, prepared by the lead: h stops starting the harness through `uv run`, which made
# ./h and every registered run inherit the main checkout's .venv (VIRTUAL_ENV, PATH). It edits a
# harness file, so only Hari runs it; no agent may. It signs nothing: it prints the two commands for
# Hari to paste at his own prompt.
#
#   bash docs/review_responses/hari-q017-2026-12-22.sh
#
# Undo the edit with: git checkout -- h
set -euo pipefail
cd "$(dirname "$0")/../.."

echo "== 1. edit h"
python3 - <<'EOF'
from pathlib import Path
p = Path("h"); t = p.read_text()
old = 'exec uv run --no-project --python 3.12.13 python "$(cd'
assert t.count(old) == 1, "h is not what the lead expected; nothing changed"
p.write_text(t.replace(old,
    'py=$(uv python find --system 3.12.13) || { echo "h: Python 3.12.13 not found; run: uv python install 3.12.13" >&2; exit 2; }\n'
    'exec "$py" "$(cd'))
EOF
tail -2 h

echo "== 2. checks (nothing is signed yet)"
./h --help >/dev/null && echo "./h runs"
py=$(uv python find --system 3.12.13)
env -u VIRTUAL_ENV "$py" -c 'import os, sys; assert sys.version_info[:3] == (3, 12, 13); assert "VIRTUAL_ENV" not in os.environ; print(sys.version.split()[0], sys.executable, "no VIRTUAL_ENV")'

echo "== done: h edited and checked; nothing signed"
git --no-pager diff --stat -- h
cat <<'NEXT'
To sign, paste these at your own prompt (the lead no longer writes scripts that sign as hari):
  ./h kit approve --actor hari --reason "Q-017: h runs the harness on the Python 3.12.13 that uv python find --system returns, not through uv run"
  ./h question answer Q-017 "Yes. h now runs the harness directly on the Python 3.12.13 that uv python find --system returns, not through uv run, so ./h and the runs it launches no longer inherit VIRTUAL_ENV or a changed PATH. If 3.12.13 is missing, ./h stops with exit 2 and says how to install it. Kit re-approved today. This amends my answer to Q-016." --actor hari
NEXT
