#!/usr/bin/env bash
# Lead's pre-push secret check: gitleaks over origin/main..main. Exits non-zero on any finding that is not the key
# of a reference on file (generic-api-key rule on a value shaped like name2026word), the SHA256 fingerprint
# of the committed public key in harness/hari.pub (public by construction), one of two constructed values
# of T2.6c's tests (CONSTRUCTED below, by their exact text), the sha256 of a version on main of the file named
# right before it ("src/storegym/access.py": "<sha256>" in a run's result.json) or the sha256 of a world key's secret
# part, public by design (--secret-sha256 of a scripts.worlds run that the ledger has with exit 0 and a result.json),
# so `&& git push` stops.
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
import functools, hashlib, json, re, subprocess, sys
r = json.load(open(sys.argv[1]))
fp = sys.argv[2].removeprefix("SHA256:")
cite = re.compile(r"[a-z][a-z-]*(19|20)\d\d[a-z0-9-]*")
# Typed for T2.6c's tests, so they hide nothing: the secret part in tests/worlds/worldkit.py, and the sha256 of the test file that holds it.
CONSTRUCTED = {"5e1f0c9a7b3d2846e0f1a2b3c4d5e6f7089a1b2c3d4e5f60718293a4b5c6d7e8", "e4f9336a9ceed97ce5f96525d39db29a6a1d774345ced8af14521d4c3facf513"}
git = lambda *a: subprocess.run(["git", *a], capture_output=True).stdout
log = [json.loads(x) for x in git("show", "HEAD:harness/ledger/events.jsonl").splitlines()]
refs = {e["data"]["key"] for e in log if e["type"] == "ref"}
# scripts/worlds.py writes its result only once the secret file had exactly this hash, so the value is no secret. With --check it looks at no hash and writes none.
wrote = {e["data"]["run_id"] for e in log if e["type"] == "run_end" and e["data"]["exit"] == 0 and "result.json" in e["data"]["files"]}
keyed = {m[1] for e in log if e["type"] == "run_start" and e["data"]["run_id"] in wrote and (m := re.search(r" -m scripts\.worlds .*--secret-sha256 ([0-9a-f]{64})( |$)", " ".join(e["data"]["cmd"])))}
@functools.lru_cache(None)
def versions(path):  # the sha256 of each version of this file on main; a commit without the file gives nothing
    return {hashlib.sha256(x).hexdigest() for c in git("log", "--format=%H", "main", "--", path).decode().split() if (x := git("show", f"{c}:{path}"))}
def file_hash(f):  # gitleaks names the file without its folder, so the path comes from the line itself
    if f["RuleID"] != "generic-api-key" or not re.fullmatch("[0-9a-f]{64}", f.get("Secret", "")):
        return False
    line = git("show", f"{f['Commit']}:{f['File']}").decode(errors="replace").split("\n")[f["StartLine"] - 1]
    path = re.search(f'"([^"]+)": *"{f["Secret"]}"', line)
    return bool(path) and f["Secret"] in versions(path[1])
pub = [f for f in r if fp and f.get("Secret", "").removeprefix("SHA256:") == fp]
made = [f for f in r if f.get("Secret") in CONSTRUCTED]
own = [f for f in r if file_hash(f)]
world = [f for f in r if f["RuleID"] == "generic-api-key" and f.get("Secret") in keyed]
bad = [f for f in r if f not in pub + made + own + world and not (f["RuleID"] == "generic-api-key" and cite.fullmatch(f.get("Secret", "")) and f["Secret"] in refs)]
print(f"gitleaks: {len(r)} findings, {len(r) - len(bad) - len(pub) - len(made) - len(own) - len(world)} citation keys, {len(pub)} hari.pub fingerprint, {len(made)} constructed test values, {len(own)} file hashes, {len(world)} world key fingerprints, {len(bad)} other")
for f in bad:
    print("  BLOCK", f["RuleID"], f["File"], f["StartLine"])
sys.exit(1 if bad else 0)
EOF
