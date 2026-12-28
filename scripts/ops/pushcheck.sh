#!/usr/bin/env bash
# Lead's pre-push secret check: gitleaks over origin/main..main. Exits non-zero on any finding that is
# not a citation key (generic-api-key rule on a value shaped like name2026word) or the SHA256 fingerprint
# of the committed public key in harness/hari.pub (public by construction), so `&& git push` stops.
# First D-0307's check (itemcheck.py): files that show single items of a store built from M5 never go out.
# docs/ops/looked_at_runs.txt names the runs on simulated stores whose logs may go; run IDs given as arguments add to it.
set -u
python3 -I "$(dirname "$0")/itemcheck.py" "$@" || exit 1
rep="$(mktemp -d)/gitleaks.json"
gitleaks git --log-opts="origin/main..main" --report-path "$rep" . >/dev/null 2>&1
code=$?
[ $code -eq 0 ] && { echo "gitleaks: no findings"; exit 0; }
[ $code -eq 1 ] && [ -s "$rep" ] || { echo "gitleaks failed (exit $code); not pushing"; exit 2; }
fp="$(git show HEAD:harness/hari.pub 2>/dev/null | ssh-keygen -lf - 2>/dev/null | awk '{print $2}')"
python3 -I - "$rep" "$fp" <<'EOF'
import json, re, sys
r = json.load(open(sys.argv[1]))
fp = sys.argv[2].removeprefix("SHA256:")
cite = re.compile(r"[a-z][a-z-]*(19|20)\d\d[a-z0-9-]*")
pub = [f for f in r if fp and f.get("Secret", "").removeprefix("SHA256:") == fp]
bad = [f for f in r if f not in pub and not (f["RuleID"] == "generic-api-key" and cite.fullmatch(f.get("Secret", "")))]
print(f"gitleaks: {len(r)} findings, {len(r) - len(bad) - len(pub)} citation keys, {len(pub)} hari.pub fingerprint, {len(bad)} other")
for f in bad:
    print("  BLOCK", f["RuleID"], f["File"], f["StartLine"])
sys.exit(1 if bad else 0)
EOF
