#!/usr/bin/env bash
# Hari's answers to Q-013, Q-014, Q-015 and Q-016, prepared by the lead from Hari's chat message of
# 2026-12-22 ("Let the auditor know I approve them all"). It edits harness files and signs as hari,
# so only Hari runs it; no agent may. Read it first and change any answer that is not what you mean.
#
#   bash docs/review_responses/hari-approvals-2026-12-22.sh
#
# If a check fails it stops before signing anything; undo the edits with
#   git checkout -- h harness/policy.json tools/hguard.py START_HERE.md
set -euo pipefail
cd "$(dirname "$0")/../.."

echo "== 1. edits"
python3 - <<'EOF'
from pathlib import Path
def sub(path, old, new):
    p = Path(path); t = p.read_text()
    assert t.count(old) == 1, f"{path}: expected the text once, found it {t.count(old)} times"
    p.write_text(t.replace(old, new))
# Q-016 (a), for ./h only: run the harness CLI on the project's Python 3.12.13.
sub("h", 'exec python3 "$(cd', 'exec uv run --no-project --python 3.12.13 python "$(cd')
# Q-013: a write scope for the lead ...
sub("harness/policy.json", ' "write_scopes": {\n',
    ' "write_scopes": {\n  "lead": ["docs/", "PLAN.md", "README.md", "Makefile", ".python-version"],\n')
# ... that binds the main session, which has no agent name (outside maintenance mode).
sub("tools/hguard.py", '    scopes = pol.get("write_scopes", {})\n',
    '    scopes = pol.get("write_scopes", {})\n'
    '    agent = agent or ("" if MAINT else "lead")  # the main session has no agent name: it is the lead\n')
# The hooks stay on the system python3, so the requirement line says what each part needs.
sub("START_HERE.md", "- Python 3.10 or later, git, `uv`, and Node (ponytail's hooks need it).",
    "- `uv` (it runs `./h` on Python 3.12.13), a system `python3` 3.9 or later (it runs the hooks), git,\n"
    "  and Node (ponytail's hooks need it).")
EOF

echo "== 2. checks (nothing is signed yet)"
probe() { printf '{"tool_name":"Write","tool_input":{"file_path":"%s"},"cwd":"%s"}' "$1" "$PWD" | python3 tools/hguard.py >/dev/null 2>&1; }
if probe src/probe.py; then echo "STOP: the guard still lets the main session write src/"; exit 1; fi
probe docs/probe.md || { echo "STOP: the guard blocks the main session from docs/"; exit 1; }
echo "guard: main session refused src/, allowed docs/"
make test-harness
uv run --no-project --python 3.12.13 python tests/harness/test_harness.py
uv run --no-project --python 3.12.13 python tests/harness/test_plan_walk.py

echo "== 3. approve the kit and sign"
./h kit approve --actor hari --reason "Q-016 (a) for ./h: the CLI runs on uv Python 3.12.13; hooks stay on system python3. Q-013: lead write scope in policy.json; hguard.py treats the main session as the lead outside maintenance mode."
./h check
./h note --actor hari "I run the lead's main session with permissions bypassed on purpose. The hooks and the deny rules still apply (T0.2 audit). This answers the second part of Q-013."
./h question answer Q-013 "Yes. harness/policy.json gives the lead the write scope docs/, PLAN.md, README.md, Makefile and .python-version, and tools/hguard.py now treats a session without an agent name as the lead outside maintenance mode, so the scope binds the main session. Kit re-approved today. The bypass choice is in my note of today." --actor hari
./h question answer Q-014 "Yes: I made the repository public on purpose and pushed main myself. This replaces the private-until-G7 part of D-0008 and D-0016 and T0.1's private-remote clause. I accept that commit emails and D-0018's ComplyChip identifiers are public." --actor hari
./h question answer Q-015 "(a) Yes, the lead may push lab commits to the public remote without asking each time; this covers its push of 885e02b on 2026-12-22, made on my chat approval. (b) Yes, I confirm D-0015 to D-0019. (c) Yes, I have that authority; the ComplyChip identifiers stay public." --actor hari
./h question answer Q-016 "(a), for ./h only: it now runs uv run --no-project --python 3.12.13; kit re-approved today. The hooks in .claude/settings.json stay on the system python3 (3.9.10 here) on purpose: uv lives only in /opt/homebrew/bin, so a hook started with a short PATH would fail open. The harness is stdlib-only and its tests passed on both versions before I signed; START_HERE.md now says what each part needs. Run-record python field: under the pin it records 3.12.13, the project's interpreter; whether it should record the command's own interpreter is decided before T3.x." --actor hari

echo "== done"
git --no-pager diff --stat
echo "Tell the lead; it commits these edits and sends T0.1 and G0 back to the integrity-auditor."
