#!/usr/bin/env bash
# T0.8, prepared by the lead. From now on ./h records an --actor hari event only with Hari's SSH signature,
# made with his passphrase-protected key at his own terminal, and ./h check (new check C15) verifies every
# such event against the public key committed at harness/hari.pub. It edits harness files, so only Hari runs
# it in the main checkout. The lead ran it only in a throwaway clone with a throwaway key, to test it
# (D-0022). It signs nothing: it prints the commands for Hari to type. The diff it makes is in
# docs/review_responses/T0.8-harness.diff.
#
# Run it in a real terminal window (Terminal, or the app's Terminal panel), not as a ! line in the chat:
# the signing commands it prints need a terminal to ask for the passphrase.
#
#   1. Make the key. It asks for the passphrase twice; choose a strong one and store it nowhere:
#        ssh-keygen -t ed25519 -C lab-hari -f ~/.ssh/lab_hari
#      Do not add this key to ssh-agent or the macOS keychain. The harness ignores the agent on purpose.
#   2. bash docs/review_responses/hari-t08-2026-12-23.sh
#
# If a check fails it stops before anything is signed. Undo the edits with
#   git checkout -- tools/harness.py tests/harness harness/policy.json && rm -f harness/hari.pub
set -euo pipefail
cd "$(dirname "$0")/../.."
KEY="${HARNESS_HARI_SSH_KEY:-$HOME/.ssh/lab_hari}"

echo "== 0. preconditions"
[ -f "$KEY" ] && [ -f "$KEY.pub" ] || { echo "STOP: no key at $KEY. Make it first: ssh-keygen -t ed25519 -C lab-hari -f $KEY"; exit 1; }
if ssh-keygen -y -P "" -f "$KEY" >/dev/null 2>&1; then echo "STOP: $KEY has no passphrase. Add one with: ssh-keygen -p -f $KEY"; exit 1; fi
git diff --quiet -- tools/harness.py tests/harness harness/policy.json || { echo "STOP: those files have uncommitted changes; nothing changed"; exit 1; }
[ ! -e harness/hari.pub ] || { echo "STOP: harness/hari.pub exists already; nothing changed"; exit 1; }
echo "key: $(ssh-keygen -lf "$KEY.pub"), passphrase-protected"

echo "== 1. edits"
python3 - <<'EOF'
from pathlib import Path


def sub(path, old, new):
    p = Path(path)
    t = p.read_text()
    assert t.count(old) == 1, f"{path}: expected the text once, found it {t.count(old)} times; nothing more changed"
    p.write_text(t.replace(old, new))


H = "tools/harness.py"
sub(H, r'''import sys
import time
''', r'''import sys
import tempfile
import time
''')
sub(H, r'''TEMPLATE = Path(__file__).resolve().parent / "status_template.html"
''', r'''TEMPLATE = Path(__file__).resolve().parent / "status_template.html"
HARI_PUB = H / "hari.pub"  # T0.8: Hari's SSH public key. The private key stays in his ~/.ssh, passphrase-protected
SSH_NS = "lab-harness"
''')
sub(H, r'''        prev = evs[-1]["hash"] if evs else GENESIS
        body = {"seq": len(evs) + 1, "ts": now(), "actor": actor, "session": session_label(), "type": etype, "data": data}
        ev = dict(body, prev=prev, hash=event_hash(prev, body))
''', r'''        prev = evs[-1]["hash"] if evs else GENESIS
        pub = hari_pub() if actor == "hari" else ""
        if pub:  # T0.8: the key goes into the hashed body, so swapping harness/hari.pub later breaks every earlier signature
            data = dict(data, signer=pub)
        body = {"seq": len(evs) + 1, "ts": now(), "actor": actor, "session": session_label(), "type": etype, "data": data}
        ev = dict(body, prev=prev, hash=event_hash(prev, body))
        if pub:
            # ponytail: asks for the passphrase while holding the ledger lock; other writers wait until Hari types it
            ev["sshsig"] = hari_sign(ev)
''')
sub(H, r'''def need_actor(actor: str, kinds=None, names=None):
''', r'''def hari_pub() -> str:
    """'ssh-ed25519 AAAA...' from harness/hari.pub, or '' if there is none (before T0.8)."""
    try:
        return " ".join(HARI_PUB.read_text().split()[:2])
    except OSError:
        return ""


def hari_verify(h: str, sig: str, signer: str) -> bool:
    """True if sig is a lab-harness SSH signature of h made by the key signer, and signer is the key in harness/hari.pub."""
    if not (h and sig and signer) or signer != hari_pub():
        return False
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "signers").write_text(f'hari namespaces="{SSH_NS}" {signer}\n')
        (Path(d) / "sig").write_text(sig)
        try:
            r = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(Path(d) / "signers"), "-I", "hari", "-n", SSH_NS,
                                "-s", str(Path(d) / "sig")], input=h, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return False
    return r.returncode == 0


def hari_sign(ev: dict) -> str:
    """Hari's SSH signature over the event hash (T0.8). The passphrase is typed at his own terminal every time:
    ssh-agent and askpass are switched off, and without a terminal (an agent's shell) the key does not open."""
    key = os.environ.get("HARNESS_HARI_SSH_KEY") or str(Path.home() / ".ssh" / "lab_hari")
    try:
        tty = os.open("/dev/tty", os.O_RDWR)
    except OSError:
        tty = None
    note = f"Signing as hari: {describe(ev)}\nType the passphrase only for a command you typed yourself.\n"
    if tty is None:
        print(note, file=sys.stderr, end="")
    else:
        os.write(tty, note.encode())
    env = {k: v for k, v in os.environ.items() if k not in ("SSH_AUTH_SOCK", "SSH_ASKPASS", "SSH_ASKPASS_REQUIRE", "DISPLAY")}
    with tempfile.TemporaryDirectory() as d:
        msg = Path(d) / "event"
        msg.write_text(ev["hash"])
        try:
            r = subprocess.run(["ssh-keygen", "-Y", "sign", "-f", key, "-n", SSH_NS, str(msg)], env=env, timeout=300,
                               stdin=subprocess.DEVNULL if tty is None else tty, capture_output=True, text=True)
        except (OSError, subprocess.TimeoutExpired) as ex:
            die(f"Hari's SSH signature failed, nothing recorded: {ex}")
        finally:
            if tty is not None:
                os.close(tty)
        if r.returncode != 0:
            die(f"Hari's SSH signature failed, nothing recorded ({r.stderr.strip()[-160:]}). "
                f"hari signs at his own terminal, with the passphrase of {key}")
        sig = (Path(d) / "event.sig").read_text()
    if not hari_verify(ev["hash"], sig, ev["data"]["signer"]):
        die(f"{key} is not the key in harness/{HARI_PUB.name}; nothing recorded")
    return sig


def need_actor(actor: str, kinds=None, names=None):
''')
sub(H, r'''    add(not bad, "C14-test-seal", "test worlds were used only by registered official evaluations" if not bad else "; ".join(bad))
    return R
''', r'''    add(not bad, "C14-test-seal", "test worlds were used only by registered official evaluations" if not bad else "; ".join(bad))
    # C15 Hari's SSH signatures (T0.8): from his first signed event on, every hari event must verify against harness/hari.pub
    # ponytail: runs ssh-keygen once per signed hari event on every check; cache verified hashes if that gets slow
    first = next((i for i, e in enumerate(evs) if e.get("actor") == "hari" and "signer" in (e.get("data") or {})), None)
    bad = [] if first is None else [str(e.get("seq")) for e in evs[first:] if e.get("actor") == "hari" and not hari_verify(
        e.get("hash", ""), e.get("sshsig", ""), (e.get("data") or {}).get("signer", ""))]
    add(not bad, "C15-hari-sig", "no SSH-signed hari event yet" if first is None else
        f"every hari event from seq {evs[first].get('seq')} on carries a valid signature by the key in harness/hari.pub" if not bad
        else f"hari events without a valid signature by the key in harness/hari.pub: seq {', '.join(bad[:6])}")
    return R
''')

T = "tests/harness/test_harness.py"
sub(T, r'''import json
import os
''', r'''import atexit
import hashlib
import json
import os
''')
sub(T, r'''KIT = Path(__file__).resolve().parents[2]
''', r'''KIT = Path(__file__).resolve().parents[2]
KEYS = Path(tempfile.mkdtemp(prefix="labkeys-"))  # throwaway SSH keys (T0.8): a stand-in for Hari's, an impostor's, one with a passphrase
atexit.register(shutil.rmtree, KEYS, True)
for _name, _pw in (("hari", ""), ("mallory", ""), ("locked", "not-typed-here")):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", _pw, "-C", _name, "-f", str(KEYS / _name)], check=True)
''')
sub(T, r'''        self.env = dict(os.environ, HARNESS_HOME=str(self.root), HARNESS_KEY_FILE=str(self.root / "nokey"))
''', r'''        shutil.copy(KEYS / "hari.pub", self.root / "harness" / "hari.pub")  # the stand-in key, never Hari's real one
        self.env = dict(os.environ, HARNESS_HOME=str(self.root), HARNESS_KEY_FILE=str(self.root / "nokey"),
                        HARNESS_HARI_SSH_KEY=str(KEYS / "hari"))
''')
sub(T, r'''    # ---------------- tasks, reviews, gates
''', r'''    def test_hari_events_need_hari_ssh_signature(self):  # T0.8
        self.ok("note", "--actor", "hari", "signed with the stand-in key")
        self.assertEqual(self.checks()["C15-hari-sig"], "PASS")
        # another key cannot sign as hari, and a passphrase-protected key does not open without a terminal
        self.no("note", "--actor", "hari", "impostor", env=dict(self.env, HARNESS_HARI_SSH_KEY=str(KEYS / "mallory")))
        r = subprocess.run([sys.executable, str(self.root / "tools" / "harness.py"), "note", "--actor", "hari", "no terminal"],
                           cwd=self.root, env=dict(self.env, HARNESS_HARI_SSH_KEY=str(KEYS / "locked")), stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, start_new_session=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("incorrect passphrase", r.stderr)
        # a hari line written straight into the ledger keeps the chain intact, so only C15 can catch it
        led = self.root / "harness" / "ledger" / "events.jsonl"
        good = led.read_text()
        last = json.loads(good.splitlines()[-1])
        for signed_by in (None, "mallory"):
            body = {"seq": last["seq"] + 1, "ts": last["ts"], "actor": "hari", "session": last["session"], "type": "note",
                    "data": {"text": "forged", "task": None, "signer": last["data"]["signer"]}}
            line = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            ev = dict(body, prev=last["hash"], hash=hashlib.sha256((last["hash"] + line).encode()).hexdigest())
            if signed_by:
                (self.root / "m").write_text(ev["hash"])
                subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(KEYS / signed_by), "-n", "lab-harness", str(self.root / "m")],
                               check=True, capture_output=True)
                ev["sshsig"] = (self.root / "m.sig").read_text()
            led.write_text(good + json.dumps(ev, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
            self.assertEqual(self.checks()["C1-ledger"], "PASS")
            self.assertEqual(self.checks()["C15-hari-sig"], "FAIL", f"forged hari line signed by {signed_by} passed")
        # swapping the committed public key breaks every earlier signature
        led.write_text(good)
        self.assertEqual(self.checks()["C15-hari-sig"], "PASS")
        shutil.copy(KEYS / "mallory.pub", self.root / "harness" / "hari.pub")
        self.assertEqual(self.checks()["C15-hari-sig"], "FAIL")

    # ---------------- tasks, reviews, gates
''')

W = "tests/harness/test_plan_walk.py"
sub(W, r'''            env = dict(os.environ, HARNESS_HOME=str(root), HARNESS_KEY_FILE=str(root / "nokey"))
''', r'''            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "walk", "-f", str(root / "walkkey")], check=True)
            shutil.copy(root / "walkkey.pub", root / "harness" / "hari.pub")  # a stand-in for Hari's key (T0.8)
            env = dict(os.environ, HARNESS_HOME=str(root), HARNESS_KEY_FILE=str(root / "nokey"), HARNESS_HARI_SSH_KEY=str(root / "walkkey"))
''')

sub("harness/policy.json", r'''"harness/gates.json", ".claude/settings.json"''', r'''"harness/gates.json", "harness/hari.pub", ".claude/settings.json"''')
print("edited tools/harness.py, tests/harness/test_harness.py, tests/harness/test_plan_walk.py, harness/policy.json")
EOF
awk '{print $1, $2}' "$KEY.pub" > harness/hari.pub  # key type and key only: the comment is not published
echo "wrote harness/hari.pub: $(cat harness/hari.pub)"

echo "== 2. checks (nothing is signed yet)"
make test-harness
make test-harness-pinned
git --no-pager diff --stat
echo "== done: edits made and tested; nothing signed"
cat <<'NEXT'
Type these at this same terminal. Each one shows what it signs and asks for the key's passphrase.
Change the Q-019 wording first if it is not what you mean.
  ./h kit approve --actor hari --reason "T0.8: hari events now carry my SSH signature (ssh-keygen -Y sign, passphrase typed at my terminal), verified by check C15 against harness/hari.pub; make test-harness includes forged and valid hari events. I read docs/review_responses/T0.8-harness.diff."
  ./h check
  ./h task start T0.8 --actor hari
  ./h question answer Q-019 "(b). D-0023 (only named lab agents get work that writes files) and the integrity-auditor's dispatch audit at each gate are enough. The guard stays as it is." --actor hari
Then tell the lead. It commits the edits and harness/hari.pub, runs the harness tests as registered runs, and
gives you the task done command, with their run IDs, to sign. The integrity-auditor then reviews T0.8.
NEXT
