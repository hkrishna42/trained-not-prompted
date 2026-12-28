#!/usr/bin/env python3
"""Lab harness: one append-only ledger for tasks, decisions, reviews, gates, registered runs,
data, freezes, claims, citations and budget, plus the tracker page and the integrity checks.

Standard library only. Run it as ./h <command>. Every command that changes state takes --actor.
The ledger always lives in the main checkout, so git worktrees share one record.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import fnmatch
import hashlib
import hmac
import json
import os
import platform
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

KIT_VERSION = "1.0.0"
GENESIS = "0" * 64
HASHED = ("seq", "ts", "actor", "session", "type", "data")  # the fields of an event that its hash covers


# ---------------------------------------------------------------- paths
def _git(args, cwd=None, stdin=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # GIT_DIR would let another checkout answer for this one
    try:
        r = subprocess.run(["git", *args], cwd=cwd, env=env, input=stdin, capture_output=True, text=True, timeout=60)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def find_root() -> Path:
    env = os.environ.get("HARNESS_HOME")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve().parent.parent
    common = _git(["rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=here)
    if common and Path(common).name == ".git" and (Path(common).parent / "harness").is_dir():
        return Path(common).parent.resolve()
    return here


ROOT = find_root()
H = ROOT / "harness"
LEDGER = H / "ledger" / "events.jsonl"
LOCK = H / "ledger" / ".lock"
TASKS, GATES, POLICY = H / "tasks.json", H / "gates.json", H / "policy.json"
STATE, STATUS, SESSION = H / "state.json", H / "status.html", H / ".session.json"
DOCS = ROOT / "docs"
RESULTS = ROOT / "results"
TEMPLATE = Path(__file__).resolve().parent / "status_template.html"
VERSIONS = H / ".ledger-versions.json"  # the versions of the ledger in git that were found good (C16)
HARI_PUB = H / "hari.pub"  # T0.8: Hari's SSH public key. The private key stays in his ~/.ssh, passphrase-protected
SSH_NS = "lab-harness"
SEALED = ("test", "shift", "variant")  # world families that only official runs may open (Q-023)
DESIGN = "design figure, from dev runs"  # how the paper labels a number of the second kind (Q-041)
ADDED = "evidence_added_after_a_pass"
STOP_SECONDS = 10  # a stopped run's command gets this long to end before it is killed
# what Python, ruff, pytest and the Finder write beside the code, by the names that they give it
CACHES = re.compile(r"(.*/)?(__pycache__/[^/]+\.pyc|\.(ruff|pytest)_cache/(CACHEDIR\.TAG|\.gitignore|README\.md|[\d.]+/\d+|v/cache/(nodeids|lastfailed|stepwise))|\.DS_Store)")


# ---------------------------------------------------------------- small helpers
def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def die(msg: str, code: int = 1):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(code)


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_git(b: bytes) -> str:
    """The hash under which git holds a file with these bytes."""
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def write_atomic(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.is_file() and p.read_bytes() == text.encode("utf-8"):
        return
    tmp = p.with_name(p.name + f".tmp{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, p)


_pol = None


def policy() -> dict:
    global _pol
    if _pol is None:
        _pol = load_json(POLICY, {}) or {}
    return _pol


def cnt(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def few(xs: list) -> str:
    return xs[0] + (f" and {len(xs) - 1} more" if xs[1:] else "")


def under(waiver: dict) -> str:
    return f" under {waiver['decision']}" if waiver.get("decision") else ""


def mentions(text: str, x: str) -> bool:
    """True if x stands in text as a word of its own: T2.3 neither in T2.3e nor in T2.31, Q-003 not in Q-0033, and ppo not in ppo-tuned."""
    return bool(re.search(rf"(?<![\w.-]){re.escape(x)}(?!\w|[.-]\w)", text))


def slug(s: str, n: int = 48) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "x"


def rel(p) -> str:
    return Path(p).resolve().relative_to(ROOT).as_posix()


def list_files(paths) -> list[Path]:
    out = []
    for raw in paths:
        p = ROOT / raw
        if p.is_file():
            out.append(p)
        elif p.is_dir():
            out += [q for q in sorted(p.rglob("*")) if q.is_file() and "__pycache__" not in q.parts and ".git" not in q.parts]
        else:
            out += [q for q in sorted(ROOT.glob(raw)) if q.is_file()]
    return sorted(set(out))


def tree_hash(paths) -> tuple[str, int]:
    h, n = hashlib.sha256(), 0
    for f in list_files(paths):
        h.update(rel(f).encode() + b"\0" + sha_file(f).encode() + b"\n")
        n += 1
    return h.hexdigest(), n


# ---------------------------------------------------------------- ledger
def key_bytes():
    p = os.environ.get("HARNESS_KEY_FILE") or str(Path.home() / ".config" / "lab-harness" / (policy().get("project", "lab") + ".key"))
    try:
        return Path(p).read_bytes().strip() or None
    except OSError:
        return None


def read_events() -> list[dict]:
    if not LEDGER.exists():
        return []
    out = []
    with LEDGER.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                out.append({"_corrupt": i})
    return out


def event_hash(prev: str, body: dict) -> str:
    return sha_bytes((prev + canon(body)).encode())


def session_label() -> str:
    s = load_json(SESSION, None)
    return f"S-{s['n']:04d}" if s else "S-0000"


def append(etype: str, actor: str, data) -> dict:
    """data is the event's content, or a function that makes it from the state while the ledger is locked, as a number that
    must be unique needs it (Q-032)."""
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        evs = read_events()
        prev = evs[-1]["hash"] if evs else GENESIS
        pub = hari_pub() if actor == "hari" else ""
        if actor == "hari" and not pub:  # T0.10
            die("harness/hari.pub is missing, so nobody could check that this is from Hari; nothing recorded")
        if callable(data):
            data = data(build_state(evs))
        if pub:  # T0.8: the key goes into the hashed body, so swapping harness/hari.pub later breaks every earlier signature
            data = dict(data, signer=pub)
        body = {"seq": len(evs) + 1, "ts": now(), "actor": actor, "session": session_label(), "type": etype, "data": data}
        ev = dict(body, prev=prev, hash=event_hash(prev, body))
        if pub:
            # ponytail: asks for the passphrase while holding the ledger lock; other writers wait until Hari types it
            ev["sshsig"] = hari_sign(ev)
        k = key_bytes()
        if k:
            ev["mac"] = hmac.new(k, ev["hash"].encode(), "sha256").hexdigest()
        with LEDGER.open("a", encoding="utf-8") as f:
            f.write(canon(ev) + "\n")
            f.flush()
            os.fsync(f.fileno())
    return ev


def hari_pub() -> str:
    """'ssh-ed25519 AAAA...' from harness/hari.pub, or '' if there is none."""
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
    ssh-agent and askpass are switched off, and without a terminal (an agent's shell) the key does not open.
    A key that opens without a passphrase would open for an agent as well, so it is refused (T0.10)."""
    key = os.environ.get("HARNESS_HARI_SSH_KEY") or str(Path.home() / ".ssh" / "lab_hari")
    if subprocess.run(["ssh-keygen", "-y", "-P", "", "-f", key], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0:
        die(f"{key} has no passphrase, so it would sign for anyone; nothing recorded. Give it one: ssh-keygen -p -f {key}")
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
    actors = policy().get("actors", {})
    if actor not in actors:
        die(f"unknown actor '{actor}'. Known: {', '.join(sorted(actors))}")
    if kinds and actors[actor] not in kinds and not (names and actor in names):
        die(f"actor '{actor}' ({actors[actor]}) may not do this; allowed kinds: {', '.join(kinds)}")
    if names and not kinds and actor not in names:
        die(f"actor '{actor}' may not do this; allowed: {', '.join(names)}")


# ---------------------------------------------------------------- state (replayed from the ledger)
def describe(e: dict):
    t, d = e["type"], e["data"]
    m = {
        "task_start": lambda: f"started {d['id']}",
        "task_submit": lambda: f"submitted {d['id']} for review: {d['evidence'][:160]}",
        "task_done": lambda: f"completed {d['id']}",
        "task_block": lambda: f"BLOCKED {d['id']}: {d['reason'][:160]}",
        "task_reopen": lambda: f"reopened {d['id']}: {d['reason'][:160]}",
        "task_add": lambda: f"added task {d['task']['id']}: {d['task']['title']} ({d.get('reason', '')})",
        "task_amend": lambda: f"amended {d['id']} ({', '.join(d['new'])}) under {d['decision']}",
        "decision": lambda: f"decision {d['id']}: {d['title']}",
        "note": lambda: f"note: {d['text'][:240]}",
        "question": lambda: f"question for Hari {d['id']}: {d['text'][:200]}",
        "answer": lambda: (f"closed {d['id']} on Hari's signed event {d['signed']}" if "signed" in d else f"Hari answered {d['id']}") + f": {d['text'][:200]}",
        "review_request": lambda: f"review requested for {d['target']}",
        "review": lambda: f"review of {d['target']}: {d['verdict'].upper()} ({d['file']})",
        "gate_pass": lambda: f"GATE {d['id']} PASSED",
        "run_end": lambda: (f"run {d['run_id']} ended" + (f" exit={d['exit']} in {d['seconds']}s" if d["seconds"] is not None else "")
                            + (f" ({d['stopped']})" if d.get("stopped") else "")),
        "run_start": lambda: f"run {d['run_id']} started: arm={d['arm']} kind={d['kind']} worlds={d.get('worlds')} seed={d.get('seed')}",
        "data_add": lambda: f"data registered: {d['path']} ({d['origin']})",
        "freeze": lambda: f"froze '{d['name']}' v{d['version']} ({d['files']} files)",
        "freeze_lift": lambda: f"lifted freeze '{d['name']}' under {d['decision']}",
        "claim": lambda: f"claim {d['id']} = {d['value']}" + (f" ({DESIGN}, {d['design']})" if d.get("design") else "") + f" from {d['run']}",
        "assets": lambda: f"paper assets copied from {d['run']} ({len(d['files'])} files)",
        "ref": lambda: f"citation {d['key']} recorded (verified={d['verified']})",
        "budget_set": lambda: f"budget cap {d['kind']} set to ${d['cap']}",
        "spend": lambda: f"spend {d['kind']} ${d['usd']}: {d.get('note', '')}",
        "handover": lambda: f"handover: {d['summary'][:200]}",
        "waive": lambda: f"waived {few(d['faults']) if d.get('faults') else 'scan finding ' + d['finding']}{under(d)}: {d['reason'][:120]}",
        "session_open": lambda: f"session opened ({d.get('source', '')})",
        "init": lambda: "ledger initialised",
        "kit_update": lambda: f"Hari re-approved the harness files: {d.get('reason', '')[:120]}",
    }
    return m[t]() if t in m else t


def build_state(evs=None) -> dict:
    evs = read_events() if evs is None else evs
    pol = policy()
    S = {
        "tasks": {t["id"]: dict(t, status="todo") for t in (load_json(TASKS, {}) or {}).get("tasks", [])},
        "gates": {g["id"]: dict(g, status="open") for g in (load_json(GATES, {}) or {}).get("gates", [])},
        "decisions": [], "reviews": [], "runs": {}, "data": {}, "freezes": {}, "claims": {}, "refs": {},
        "questions": {}, "sessions": {}, "notes": [], "assets": [], "waivers": {}, "review_requests": [],
        "budget": {"caps": dict(pol.get("budget_caps_usd", {})), "spend": {}, "entries": []},
        "events": len(evs), "head": evs[-1].get("hash") if evs else GENESIS,
    }
    for e in evs:
        if "_corrupt" in e:
            continue
        t, d, a, ts = e["type"], e["data"], e["actor"], e["ts"]
        ss = S["sessions"].setdefault(e["session"], {"id": e["session"], "first": ts, "last": ts, "events": 0, "handovers": [], "timeline": []})
        ss["last"], ss["events"] = ts, ss["events"] + 1
        said = next((x["data"] for x in evs if x.get("seq") == d["signed"]), {}) if t == "answer" and "signed" in d else {}
        words = f"; his words: {(said.get('text') or said.get('reason') or '')[:300]}" if said else ""
        ss["timeline"].append({"ts": ts, "actor": a, "type": t, "text": describe(e) + words, "seq": e["seq"]})
        if t == "task_add":
            S["tasks"].setdefault(d["task"]["id"], dict(d["task"], status="todo"))
        elif t.startswith("task_") and d.get("id") in S["tasks"]:
            k = S["tasks"][d["id"]]
            if t == "task_start":
                k.update(status="in_progress", started_by=a, started_at=ts, started_seq=e["seq"])
                k.pop("block_reason", None)
            elif t == "task_submit":
                k.update(status="review", submitted_at=ts)
                passed = sorted({r["actor"] for r in S["reviews"] if r["target"] == f"task:{d['id']}" and is_pass(k, r)})
                if passed:  # what was passed stays as it was
                    k.setdefault(ADDED, []).append({"after": passed, "text": d["evidence"] + (f" (commit {d['commit']})" if d.get("commit") else "")})
                else:
                    k.update(evidence=d["evidence"], commit=d.get("commit"))
                    for f in ("evidence_note", ADDED):
                        k.pop(f, None)
            elif t == "task_done":
                k.update(status="done", done_at=ts, done_by=a)
            elif t == "task_block":
                k.update(status="blocked", block_reason=d["reason"])
            elif t == "task_reopen":
                k.update(status="todo", reopen_reason=d["reason"])
                for f in ("evidence", "evidence_note", ADDED, "done_at", "started_by", "started_seq"):
                    k.pop(f, None)
            elif t == "task_amend":
                k.update(d["new"])
                k.setdefault("amended", []).append({"decision": d["decision"], "ts": ts, "changed": sorted(d["new"])})
                if "accept" in d["new"]:
                    k["accept_seq"] = e["seq"]
        elif t == "decision":
            S["decisions"].append(dict(d, actor=a, ts=ts, session=e["session"]))
        elif t == "note":
            S["notes"].append(dict(d, actor=a, ts=ts))
        elif t == "question":
            S["questions"][d["id"]] = dict(d, actor=a, ts=ts, answer=None)
        elif t == "answer" and d["id"] in S["questions"]:
            S["questions"][d["id"]].update(answer=d["text"], answered_at=ts)
        elif t == "review_request":
            S["review_requests"].append(dict(d, actor=a, ts=ts, seq=e["seq"]))
        elif t == "review":
            S["reviews"].append(dict(d, actor=a, ts=ts, seq=e["seq"]))
            k = S["tasks"].get(d["target"].removeprefix("task:"))
            if k and d["verdict"] == "pass":  # it is for all that is on file by now; what came after somebody else's pass waits for that one's next
                added = [dict(x, after=[w for w in x["after"] if w != a]) for x in k.pop(ADDED, [])]
                k["evidence"] = "\n".join(filter(None, [k.get("evidence"), *(x["text"] for x in added if not x["after"])]))
                added = [x for x in added if x["after"]]
                k.pop("evidence_note", None)
                if added:
                    k[ADDED] = added
                elif not k["evidence"]:
                    k["evidence_note"] = "no evidence was on file at the pass"
        elif t == "gate_pass" and d["id"] in S["gates"]:
            S["gates"][d["id"]].update(status="passed", passed_at=ts, passed_by=a)
        elif t == "run_start":
            S["runs"][d["run_id"]] = dict(d, actor=a, started=ts, status="running")
        elif t == "run_end" and d["run_id"] in S["runs"]:
            r, how = S["runs"][d["run_id"]], "ok" if d["exit"] == 0 else "failed"
            if r["status"] == "running":
                r.update(status=how, ended=ts, exit=d["exit"], seconds=d["seconds"], files=d["files"], metrics=d.get("metrics"),
                         api_calls=d.get("api_calls"), logged_calls=d.get("logged_calls"), cost_usd=d.get("cost_usd"), stopped=d.get("stopped"))
            else:  # the first end stands, and C4 reports the second; the files are as the second one left them
                r.update(second_end=how, files=d["files"])
        elif t == "data_add":
            S["data"][d["path"]] = dict(d, actor=a, ts=ts)
        elif t == "freeze":
            S["freezes"][d["name"]] = dict(d, active=True, ts=ts, actor=a)
        elif t == "freeze_lift" and d["name"] in S["freezes"]:
            S["freezes"][d["name"]].update(active=False, lifted=d["decision"])
        elif t == "claim":
            S["claims"][d["id"]] = dict(d, actor=a, ts=ts)
        elif t == "assets":
            S["assets"].append(dict(d, actor=a, ts=ts))
        elif t == "ref":
            S["refs"][d["key"]] = dict(d, actor=a, ts=ts)
        elif t == "budget_set":
            S["budget"]["caps"][d["kind"]] = d["cap"]
        elif t == "spend":
            S["budget"]["spend"][d["kind"]] = round(S["budget"]["spend"].get(d["kind"], 0) + d["usd"], 4)
            S["budget"]["entries"].append(dict(d, actor=a, ts=ts))
        elif t == "handover":
            ss["handovers"].append(dict(d, actor=a, ts=ts, seq=e["seq"]))
        elif t == "waive":
            S["waivers"][d["finding"]] = dict(d, actor=a, ts=ts)
    return S


def latest_reviews(S, target: str) -> dict:
    out = {}
    for r in S["reviews"]:
        if r["target"] == target:
            out[r["actor"]] = r
    return out


def is_pass(task: dict, r) -> bool:
    """A pass is for the work since the task's start, and for the acceptance text that the reviewer read."""
    return bool(r) and r["verdict"] == "pass" and r["seq"] >= max(task.get("started_seq", 0), task.get("accept_seq", 0))


def deps_open(S, task) -> list[str]:
    return [d for d in task.get("deps", []) if S["tasks"].get(d, {}).get("status") != "done"]


def decision_fault(S, did, what: str) -> str:
    """Why the decision did is no ground for what (a task, a run, an arm, a claim), or ''. Its file has to name it; that holds its task field too."""
    d = next((d for d in S["decisions"] if d["id"] == did), None)
    if not d:
        return f"decision {did} does not exist" if did else "no decision is given"
    f = ROOT / d["file"]  # if it is gone, C2 says so
    return "" if f.is_file() and mentions(f.read_text(encoding="utf-8"), what) else f"{did} does not name {what}, so it is about something else"


def save_state(render_too=True) -> dict:
    S = build_state()
    frozen = sorted({p for f in S["freezes"].values() if f["active"] for p in f["paths"]})
    write_atomic(STATE, json.dumps({"frozen_paths": frozen, "head": S["head"], "events": S["events"], "updated": now()}, indent=1))
    if render_too:
        try:
            do_render(S)
        except Exception as ex:  # the tracker must never block a ledger write
            print(f"warning: render failed: {ex}", file=sys.stderr)
    return S


# ---------------------------------------------------------------- commands: basics
def c_init(a):
    if read_events():
        die("ledger already initialised")
    harness_tree, n = tree_hash(policy().get("harness_paths", []))
    append("init", a.actor, {"kit": KIT_VERSION, "harness_tree": harness_tree, "harness_files": n})
    save_state()
    print(f"ledger initialised; harness tree {harness_tree[:12]} over {n} files")


def c_kit(a):
    need_actor(a.actor, names=["hari"])
    tree, n = tree_hash(policy().get("harness_paths", []))
    append("kit_update", a.actor, {"harness_tree": tree, "harness_files": n, "reason": a.reason})
    save_state()
    print(f"harness approved at tree {tree[:12]} over {n} files")


def c_note(a):
    need_actor(a.actor)
    append("note", a.actor, {"text": a.text, "task": a.task})
    save_state()
    print("noted")


def c_handover(a):
    need_actor(a.actor)
    text = Path(a.file).read_text(encoding="utf-8") if a.file else None
    if not (a.summary or text):
        die("give --summary and --next, or --file")
    summary = a.summary or text
    if len(summary) < 80:
        die("handover summary is too thin; say what changed, what was verified, and what is uncertain (80+ chars)")
    if not a.next:
        die("--next is required: the exact first action for whoever resumes")
    append("handover", a.actor, {"summary": summary, "next": a.next, "risks": a.risks or ""})
    save_state()
    print("handover recorded")


def not_signed(seq, qid: str) -> str:
    """Why event seq does not carry Hari's yes to question qid; '' if it does (his words of 28 December: "all in one go")."""
    e = next((e for e in read_events() if e.get("seq") == seq), {})
    if e.get("actor") != "hari" or e["type"] not in ("kit_update", "note"):  # his answer to one question may name another that he left open
        return f"event {seq} is no kit approval or note of Hari's"
    if e["hash"] != event_hash(e["prev"], {x: e[x] for x in HASHED}) or not hari_verify(e["hash"], e.get("sshsig", ""), e["data"].get("signer", "")):
        return f"event {seq} carries no valid signature of Hari's"
    said = f"{e['data'].get('text', '')} {e['data'].get('reason', '')}"
    return "" if mentions(said, qid) else f"event {seq} does not name {qid}"


def c_question(a):
    S = build_state()
    if a.sub == "add":
        need_actor(a.actor)
        print(append("question", a.actor, lambda S: {"id": f"Q-{len(S['questions']) + 1:03d}", "text": a.text, "blocking": a.blocking or ""})["data"]["id"])
    else:
        need_actor(a.actor, names=["hari", "lead"])
        if a.id not in S["questions"]:
            die(f"no question {a.id}")
        data = {"id": a.id, "text": a.text}
        if a.actor == "lead":
            why = f"{a.id} is already answered" if S["questions"][a.id]["answer"] else not_signed(a.signed, a.id)
            if why:
                die(f"{why}. The lead closes an open question only with --signed <seq>, a kit approval or note that Hari signed and that names it")
            data["signed"] = a.signed
        append("answer", a.actor, data)
        print("answered")
    save_state()


# ---------------------------------------------------------------- commands: tasks
def c_task(a):
    S = build_state()
    if a.sub == "list":
        for t in S["tasks"].values():
            if (a.phase and str(t.get("phase")) != a.phase) or (a.status and t["status"] != a.status) or (a.owner and t.get("owner") != a.owner):
                continue
            print(f"{t['id']:7} {t['status']:12} {t.get('owner', ''):20} {t['title']}")
        return
    if a.sub == "ready":
        for t in S["tasks"].values():
            if t["status"] == "todo" and not deps_open(S, t) and (not t.get("needs_gate") or S["gates"].get(t["needs_gate"], {}).get("status") == "passed"):
                print(f"{t['id']:7} {t.get('owner', ''):20} {t['title']}")
        return
    if a.sub == "add":
        need_actor(a.actor, names=["lead", "hari"])
        if a.id in S["tasks"]:
            die(f"task {a.id} exists")
        task = {"id": a.id, "phase": a.phase, "title": a.title, "owner": a.owner, "deps": [x for x in (a.deps or "").split(",") if x],
                "accept": a.accept, "review": [x for x in (a.review or "").split(",") if x]}
        if a.gate:
            task["gate"] = a.gate
        tj = load_json(TASKS, {"tasks": []})
        tj["tasks"].append(task)
        write_atomic(TASKS, json.dumps(tj, indent=1, ensure_ascii=False) + "\n")
        append("task_add", a.actor, {"task": task, "reason": a.reason})
        save_state()
        print(f"added {a.id}")
        return
    t = S["tasks"].get(a.id) or die(f"no task {a.id}")
    if a.sub == "show":
        print(json.dumps(t, indent=1, ensure_ascii=False))
        for who, r in latest_reviews(S, f"task:{a.id}").items():
            print(f"review {who}: {r['verdict']} {r['file']}")
        return
    if a.sub == "amend":
        need_actor(a.actor, names=["lead", "hari"])
        if t["status"] == "done":
            die(f"{a.id} is done, under the text that its reviewers passed; add a new task instead")
        why = decision_fault(S, a.decision, a.id)
        if why:
            die(why)
        split = lambda s: [x for x in s.split(",") if x]
        new = {k: v for k, v in (("accept", a.accept or None), ("deps", None if a.deps is None else split(a.deps)),
                                 ("review", None if a.review is None else split(a.review))) if v is not None}
        unknown = [x for x in new.get("deps", []) if x not in S["tasks"]] + [x for x in new.get("review", []) if x not in policy().get("actors", {})]
        if unknown or not new:
            die(f"unknown: {', '.join(unknown)}" if unknown else "give what changes: --accept, --deps or --review")
        if a.actor != "hari" and set(t.get("review", [])) - set(new.get("review", t.get("review", []))):
            die("only Hari takes a reviewer off a task; ask him with ./h question add")
        append("task_amend", a.actor, {"id": a.id, "decision": a.decision, "old": {k: t.get(k) for k in new}, "new": new})
        tj = load_json(TASKS, {"tasks": []})
        for x in tj["tasks"]:
            if x["id"] == a.id:
                x.update(new)
        write_atomic(TASKS, json.dumps(tj, indent=1, ensure_ascii=False) + "\n")
        save_state()
        print(f"{a.id} amended under {a.decision}: {', '.join(new)}")
        return
    need_actor(a.actor)
    if a.sub == "start":
        if t["status"] not in ("todo", "blocked"):
            die(f"{a.id} is {t['status']}")
        if deps_open(S, t):
            die(f"{a.id} waits on {', '.join(deps_open(S, t))}")
        g = t.get("needs_gate")
        if g and S["gates"].get(g, {}).get("status") != "passed":
            die(f"{a.id} needs gate {g} to pass first")
        append("task_start", a.actor, {"id": a.id})
    elif a.sub == "block":
        append("task_block", a.actor, {"id": a.id, "reason": a.reason})
    elif a.sub == "reopen":
        need_actor(a.actor, names=["lead", "hari"] + policy().get("board", []))
        append("task_reopen", a.actor, {"id": a.id, "reason": a.reason})
    elif a.sub == "done":
        if t["status"] not in ("in_progress", "review"):
            die(f"{a.id} is {t['status']}; start it first")
        if t["status"] == "in_progress" or a.evidence or a.commit:
            if not a.evidence or len(a.evidence) < 40:
                die("--evidence is required (40+ chars): what was run, where the output is, what it showed")
            if a.commit and _git(["cat-file", "-e", a.commit + "^{commit}"], cwd=ROOT) is None:
                die(f"commit {a.commit} not found")
            append("task_submit", a.actor, {"id": a.id, "evidence": a.evidence, "commit": a.commit})
            S = build_state()
            t = S["tasks"][a.id]
        missing = []
        revs = latest_reviews(S, f"task:{a.id}")
        for who in t.get("review", []):
            r = revs.get(who)
            if not is_pass(t, r):
                missing.append(who)
            elif r["actor"] == t.get("started_by"):
                die(f"{who} did the work on {a.id} and cannot also review it")
        if missing:
            save_state()
            print(f"{a.id} is awaiting a passing review from: {', '.join(missing)}. Run this command again after it is filed.")
            return
        append("task_done", a.actor, {"id": a.id})
    save_state()
    print(f"{a.id}: {a.sub} recorded")


# ---------------------------------------------------------------- commands: decisions
def c_decision(a):
    S = build_state()
    if a.sub == "list":
        for d in S["decisions"]:
            print(f"{d['id']} {d['ts'][:10]} {d['actor']:18} {d['title']}{'  [needs Hari]' if d.get('needs_hari') else ''}")
        return
    need_actor(a.actor)
    if a.supersedes and a.supersedes not in {d["id"] for d in S["decisions"]}:
        die(f"{a.supersedes} does not exist")
    for field in ("context", "options", "choice", "why"):
        if len(getattr(a, field) or "") < 20:
            die(f"--{field} is too thin (20+ chars). A decision record must let a stranger see what was weighed.")

    def file_it(S):
        did = f"D-{len(S['decisions']) + 1:04d}"
        path = DOCS / "decisions" / f"{did}-{slug(a.title)}.md"
        body = (f"# {did}: {a.title}\n\n- Date: {now()}\n- Actor: {a.actor}\n- Session: {session_label()}\n- Task: {a.task or 'n/a'}\n"
                f"- Reversible: {'no' if a.irreversible else 'yes'}\n- Needs Hari: {'yes' if a.needs_hari else 'no'}\n"
                f"- Supersedes: {a.supersedes or 'n/a'}\n\n## Context\n\n{a.context}\n\n## Options considered\n\n{a.options}\n\n"
                f"## Decision\n\n{a.choice}\n\n## Why\n\n{a.why}\n\n## How we would know it was wrong\n\n{a.wrong_if or 'Not stated.'}\n")
        write_atomic(path, body)
        return {"id": did, "title": a.title, "file": rel(path), "sha": sha_file(path), "task": a.task,
                "needs_hari": bool(a.needs_hari), "irreversible": bool(a.irreversible), "supersedes": a.supersedes, "choice": a.choice[:400]}
    d = append("decision", a.actor, file_it)["data"]
    save_state()
    print(f"{d['id']} recorded at {d['file']}")


# ---------------------------------------------------------------- commands: reviews and gates
REVIEW_HEADINGS = ("## Evidence checked", "## Findings", "## Questions", "## Verdict")


def c_review(a):
    S = build_state()
    target = f"gate:{a.gate}" if a.gate else f"task:{a.task}" if a.task else die("give --gate or --task")
    if a.gate and a.gate not in S["gates"]:
        die(f"no gate {a.gate}")
    if a.task and a.task not in S["tasks"]:
        die(f"no task {a.task}")
    if a.sub == "request":
        need_actor(a.actor, names=["lead"])
        append("review_request", a.actor, {"target": target, "scope": a.scope})
        save_state()
        want = S["gates"][a.gate]["reviewers"] if a.gate else S["tasks"][a.task].get("review", [])
        print(f"review requested for {target}; reviewers: {', '.join(want)}")
        return
    need_actor(a.actor)
    allowed = S["gates"][a.gate]["reviewers"] if a.gate else S["tasks"][a.task].get("review", [])
    if a.actor not in allowed:
        die(f"{a.actor} is not a reviewer for {target}; reviewers: {', '.join(allowed)}")
    if a.task and S["tasks"][a.task].get("started_by") == a.actor:
        die("you did the work on this task; someone else must review it")
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    lacking = [h for h in REVIEW_HEADINGS if h not in text]
    if lacking or len(text) < 600:
        die(f"report rejected: needs the sections {', '.join(REVIEW_HEADINGS)} and real content (600+ chars). Missing: {', '.join(lacking) or 'length'}")
    if a.verdict == "pass" and re.search(r"(?im)^\s*[-*]\s*\[?blocking\]?", text.split("## Findings", 1)[1].split("## Questions", 1)[0]):
        die("a report that lists a blocking finding cannot carry the verdict 'pass'")

    def file_it(S):
        n = sum(1 for r in S["reviews"] if r["target"] == target and r["actor"] == a.actor) + 1
        path = DOCS / "reviews" / f"{target.replace(':', '-')}__{a.actor}__r{n}.md"
        write_atomic(path, f"<!-- {target} | reviewer: {a.actor} | verdict: {a.verdict} | {now()} | {session_label()} -->\n" + text.rstrip() + "\n")
        return {"target": target, "verdict": a.verdict, "file": rel(path), "sha": sha_file(path), "round": n}
    r = append("review", a.actor, file_it)["data"]
    save_state()
    print(f"{a.verdict} recorded at {r['file']}")


def gate_blockers(S, gid: str) -> list[str]:
    g, out = S["gates"][gid], []
    for dep in g.get("after", []):
        if S["gates"][dep]["status"] != "passed":
            out.append(f"gate {dep} has not passed")
    for t in S["tasks"].values():
        if t.get("gate") == gid and t["status"] != "done":
            out.append(f"task {t['id']} is {t['status']}")
    revs = latest_reviews(S, f"gate:{gid}")
    for who in g["reviewers"]:
        r = revs.get(who)
        if not r:
            out.append(f"no review from {who}")
        elif r["verdict"] != "pass":
            out.append(f"{who} says {r['verdict']} ({r['file']})")
    return out


def c_gate(a):
    S = build_state()
    if a.sub == "status":
        for g in S["gates"].values():
            if a.id and g["id"] != a.id:
                continue
            b = [] if g["status"] == "passed" else gate_blockers(S, g["id"])
            print(f"{g['id']} {g['status']:7} {g['title']}{'  [Hari signs]' if g.get('human') else ''}")
            for x in b:
                print(f"     - {x}")
        return
    g = S["gates"].get(a.id) or die(f"no gate {a.id}")
    need_actor(a.actor, names=["hari"] if g.get("human") else ["lead", "hari"])
    if g["status"] == "passed":
        die(f"{a.id} already passed")
    b = gate_blockers(S, a.id)
    fails = [r for r in run_checks(S, deep=True) if r[0] == "FAIL"]
    b += [f"integrity check {r[1]} fails: {r[2]}" for r in fails]
    if b:
        die(f"{a.id} cannot pass yet:\n  - " + "\n  - ".join(b))
    append("gate_pass", a.actor, {"id": a.id})
    save_state()
    print(f"{a.id} passed")


# ---------------------------------------------------------------- commands: registered runs
def code_dirty(here: Path) -> list[str]:
    """What lies here otherwise than in the commit: every file of the code paths and, at the first level, every file that Python could
    load in place of ours, since python -m looks there before it looks in the environment, and uv.toml, which uv reads. The files are
    compared with the commit itself. git status is silent about what an ignore file names and about what it was told not to look at. A link
    counts as changed, because Python follows it. What lies in the environment itself is not seen here."""
    paths, tree = policy().get("code_paths", []), _git(["ls-tree", "-r", "-z", "HEAD"], cwd=here)
    if tree is None:
        return ["git cannot say whether the code is clean"]
    have = {name: meta[-40:] for meta, _, name in (x.partition("\t") for x in tree.split("\0"))}  # mode, "blob", hash, a tab, path
    spots = [f for p in paths for f in (here / p, *(here / p).rglob("*"))]
    spots += [f for f in (*here.glob("*"), *here.glob("*/__init__.*")) if f.suffix in (".py", ".pyc", ".so") or f.name == "uv.toml"]
    there = {n: f for n, f in ((f.relative_to(here).as_posix(), f) for f in spots) if f.is_symlink() or f.is_file() and not CACHES.fullmatch(n)}
    gone = [n for n in have if n not in there and any(n == p or n.startswith(f"{p}/") for p in paths)]
    return [f"{n} is missing" for n in gone] + [f"{n} is not in the commit as it lies here" for n, f in sorted(there.items())
                                                if f.is_symlink() or have.get(n) != sha_git(f.read_bytes())]


def run_files(d: Path) -> dict:
    """The files and links of a run by their path in its folder d. A remote run's manifest and what the Finder leaves behind are not the run's."""
    return {f.relative_to(d).as_posix(): f for f in sorted(d.rglob("*"))
            if (f.is_file() or f.is_symlink()) and f != d / "run_manifest.json" and f.name != ".DS_Store"}


def sha_run_file(f: Path) -> str:
    """A link to a folder, or to nothing, has the hash of where it leads."""
    return sha_file(f) if f.is_file() else sha_bytes(os.readlink(f).encode())


def hash_run_dir(d: Path) -> dict:
    blob = policy().get("blob_bytes", 20_000_000)
    files = {}
    for name, f in run_files(d).items():
        n = f.stat().st_size if f.is_file() else 0
        files[name] = {"sha": sha_run_file(f), "bytes": n, **({"blob": True} if n > blob else {})}
    return files


def run_command(cmd: list, env: dict, log, begin) -> tuple:
    """Runs cmd with its output in log. Returns its exit code, its seconds, and the name of the signal that stopped it or None.
    Ctrl-C, SIGTERM and SIGHUP go to cmd and to all that it has started, not to us, so that the run's end is recorded with what
    it spent (Q-032). begin() records the start, when a signal can no longer come between it and the end."""
    got, child, code = [], None, 0

    def tell(num) -> bool:  # False if nobody is left to tell; macOS answers EPERM for processes that have just ended
        try:
            if child:
                os.killpg(child.pid, num)
            return bool(child)
        except (ProcessLookupError, PermissionError):
            return False

    def take(num, _frame):
        got.append(num)
        if tell(num) and len(got) == 1:
            signal.alarm(STOP_SECONDS)
    signal.signal(signal.SIGALRM, lambda *_: tell(signal.SIGKILL))
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        if signal.getsignal(s) != signal.SIG_IGN:  # one that nohup or a background shell has switched off stays off
            signal.signal(s, take)
    begin()
    t0 = time.time()
    if not got:
        try:
            child = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                                     pass_fds=[log.fileno()])  # so it holds the lock on the log even if it writes elsewhere
        except OSError as ex:
            print(f"the command did not start: {ex}", file=log, flush=True)
            code = 127
        if got and tell(got[0]):  # it came while the command was starting
            signal.alarm(STOP_SECONDS)
        code = child.wait() if child else code
        until = time.time() + STOP_SECONDS + 5  # in a container where nobody collects the dead, the group never looks empty
        while got and tell(0) and time.time() < until:  # what the command had started may still be writing
            time.sleep(0.1)
    child, seconds = None, round(time.time() - t0, 1)
    signal.alarm(0)
    return (code or 128 + got[0], seconds, signal.Signals(got[0]).name) if got else (code, seconds, None)


def still_runs(r: dict):
    """True while a process of the run holds the lock on its log, which ./h run exec takes and the command inherits; False when none
    does. None if no lock can tell: a copy of ./h from before the patch took none, and named no checkout; or the log is gone."""
    try:
        with open(RESULTS / r["run_id"] / "stdout.log") as log:
            fcntl.flock(log, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    except OSError:
        return None
    return False if r.get("checkout") else None


def result_of(rid: str) -> dict:
    res = load_json(RESULTS / rid / "result.json")
    return res if isinstance(res, dict) else {}


def logged_calls(d: Path):
    """The calls in a run's log, one a line, without those that were refused and never sent (experiments/llm_client.py); None without a log."""
    try:
        with open(d / "llm_calls.jsonl", "rb") as f:
            return sum(b'"event": "budget_stop"' not in line for line in f)
    except OSError:
        return None


def end_of_run(rid: str, code, seconds, stopped) -> dict:
    res = result_of(rid)
    return {"run_id": rid, "exit": code, "seconds": seconds, "files": hash_run_dir(RESULTS / rid), "metrics": res.get("metrics"),
            "api_calls": res.get("api_calls"), "logged_calls": logged_calls(RESULTS / rid), "cost_usd": res.get("cost_usd"), **({"stopped": stopped} if stopped else {})}


def record_end(actor: str, rid: str, end):
    append("run_end", actor, end)
    res = result_of(rid)
    if res.get("cost_usd"):
        append("spend", actor, {"kind": res.get("cost_kind", "api"), "usd": float(res["cost_usd"]), "note": f"run {rid}", "run": rid})
    save_state()


def outside_main(r: dict) -> bool:
    """True unless the record says that the command started in the top folder of the main checkout of the lab, or of the clone, that made
    the run. Anywhere else python -m loads the code that lies there, and git can be told to call another folder the top."""
    return not r.get("root") or {r.get("cwd"), r.get("checkout")} != {r["root"]}


def trial_fault(r: dict) -> str:
    """Why nobody could make this run's numbers again, or ''. An official run is refused at the start then; any other is a trial, which
    anybody may make and which backs no claim."""
    return "is not on record as started in the main checkout's top folder" if outside_main(r) else \
        "ran with code that was not in the commit" if r.get("dirty") else ""


def run_faults(r: dict) -> list[str]:
    """What the record of a run that has ended says against it. The run backs nothing then, and no repair can end that."""
    out = [f"has two ends on record, first {r['status']}, then {r['second_end']}; the first one stands"] if r.get("second_end") else []
    if r["kind"] != "official" or r["status"] == "running":
        return out
    if outside_main(r):
        out.append("is official but was not started in the main checkout's top folder")
    if any(r["arm"].startswith(p) for p in policy().get("llm_arm_prefixes", [])):
        # a run that failed may have made no call, or one more than its log holds: the one that was under way
        calls, lines, ok = r.get("api_calls") or 0, r.get("logged_calls") or 0, r["status"] == "ok"
        if type(calls) is not int or calls - lines not in ((0,) if ok else (0, 1)) or ok and not lines:
            out.append(f"calls a model, but its result.json counts {calls} calls and its llm_calls.jsonl {lines}")
    return out


def file_faults(rid: str, r: dict, deep: bool, large: list, kept: list) -> list[str]:
    """What the folder of a run that has ended shows against it. A missing file that is forgiven goes on one of the two lists."""
    out, files = [], r.get("files") or {}
    home = r.get("imported_to") or r.get("root")  # the lab that holds its files; runs from before the patch do not say
    for f, m in files.items():
        p = RESULTS / rid / f
        if not os.path.lexists(p):
            stays_out = any(fnmatch.fnmatch(f"{rid}/{f}", x) for x in policy().get("kept_out_of_git", []))
            if home == str(ROOT) or not (stays_out or m.get("blob")):
                out.append(f"{rid}/{f} missing")
            else:
                (large if m.get("blob") else kept).append(f"{rid}/{f}")
        elif (p.stat().st_size != m["bytes"]) if (m.get("blob") and not deep and p.is_file()) else (sha_run_file(p) != m["sha"]):
            out.append(f"{rid}/{f} changed after the run")
    return out + [f"{rid}/{f} was added after the run" for f in run_files(RESULTS / rid) if f not in files]


def refusals(S, r: dict, dirty=()) -> list[str]:
    """Why a run with the start r may not go on record: one list for ./h run exec and ./h run import."""
    pol, froz, worlds, arm = policy(), r.get("freezes") or {}, r.get("worlds"), r["arm"]
    if r["kind"] != "official":
        return [f"{worlds} worlds are sealed: only --kind official may touch them"] if worlds in SEALED and r["kind"] != "analysis" else []
    out = [why for no, why in (
        (outside_main(r), f"started in {r.get('cwd')}, in the checkout {r.get('checkout')}; official runs start in the main checkout's top folder, {r.get('root')}"),
        (r.get("mock"), "a mock run cannot be official"),
        (r["commit"] == "nogit", "not a git repository"),
        (r.get("dirty"), f"uncommitted code changes: {'; '.join(dirty[:4])}"),
        (not r.get("config"), "--config is required")) if no]
    out += [f"freeze '{need}' is not active" for need in pol.get("official_requires_freezes", []) if need not in froz]
    if worlds in SEALED:
        g = pol.get("test_worlds_require_gate")
        if g and S["gates"].get(g, {}).get("status") != "passed":
            out.append(f"gate {g} has not passed")
        if f"arm:{arm}" not in froz:
            out.append(f"arm '{arm}' is not frozen (./h freeze add arm:{arm} ...)")
        if not r.get("campaign"):
            out.append(f"--campaign is required for {worlds}-world runs")
        # one campaign per arm and world family (protocol 4.1)
        camps = {x.get("campaign") for x in S["runs"].values() if x["arm"] == arm and x["kind"] == "official" and x.get("worlds") == worlds}
        if r.get("campaign") and r["campaign"] not in camps and len(camps) >= pol.get("max_test_campaigns_per_arm", 1):
            why = decision_fault(S, r.get("decision"), arm)
            if why:
                out.append(f"arm '{arm}' already used its {worlds}-world evaluation ({', '.join(sorted(camps))}); a further one needs --decision D-xxxx, "
                           f"which names the arm, and is reported in the paper: {why}")
    return out


def c_run(a):
    S = build_state()
    if a.sub == "list":
        for r in S["runs"].values():
            if a.arm and r["arm"] != a.arm or a.kind and r["kind"] != a.kind:
                continue
            print(f"{r['run_id']} {r['status']:8} {r['kind']:9} {r['arm']:22} worlds={r.get('worlds') or '-':6} seed={r.get('seed')} {'MOCK' if r.get('mock') else ''}")
        return
    if a.sub == "show":
        print(json.dumps(S["runs"].get(a.id) or die(f"no run {a.id}"), indent=1))
        return
    need_actor(a.actor)
    if a.sub == "import":
        src = Path(a.src).resolve()
        man = load_json(src / "run_manifest.json") or die("no run_manifest.json in that folder; remote runs must use ./h run exec --remote")
        rid = man["start"]["run_id"]
        if rid in S["runs"]:
            die(f"{rid} is already in the ledger")
        bad = [f for f, m in man["end"]["files"].items() if not os.path.lexists(src / f) or sha_run_file(src / f) != m["sha"]]
        bad += [f for f in run_files(src) if f not in man["end"]["files"]]  # C4 would report it for ever
        if bad:
            die(f"files differ from the remote manifest, refusing import: {', '.join(bad[:5])}")
        why = refusals(S, man["start"])
        if why:
            die("import refused:\n  - " + "\n  - ".join(why))
        dst = RESULTS / rid
        if src != dst:
            shutil.copytree(src, dst, symlinks=True)
        append("run_start", a.actor, dict(man["start"], imported=True, imported_to=str(ROOT)))
        append("run_end", a.actor, dict(man["end"], imported=True, logged_calls=logged_calls(dst)))
        if a.cost_usd:
            append("spend", a.actor, {"kind": a.cost_kind, "usd": a.cost_usd, "note": f"run {rid}", "run": rid})
        save_state()
        print(f"imported {rid}")
        return
    if a.sub == "close":
        if a.id not in S["runs"]:
            die(f"no run {a.id}")
        alive = still_runs(S["runs"][a.id])
        if alive:
            die(f"{a.id} still runs: a process holds its log. Stop that first; lsof -t results/{a.id}/stdout.log gives its number")
        if alive is None and not a.process_gone:
            die(f"no lock can tell whether {a.id} still runs: an older ./h started it, or its log is gone. Look for its process with ps; if there is none, say so with --process-gone")

        def close(S):
            if S["runs"][a.id]["status"] != "running":
                die(f"{a.id} has ended already")
            return end_of_run(a.id, None, None, f"closed by {a.actor}{', who found no process of it' if a.process_gone else ''}: {a.reason}")
        record_end(a.actor, a.id, close)
        print(f"{a.id} closed as failed")
        return
    # exec
    cmd = a.cmdline[1:] if a.cmdline[:1] == ["--"] else a.cmdline
    if not cmd:
        die("nothing to run; put the command after --")
    throwaway = os.environ.get("HARNESS_HOME") and Path(tempfile.gettempdir()).resolve() in ROOT.parents  # a lab of the tests may set them
    # shortcut: reads the command's own words, not a file or a script that sets them; the runner compares them with the ledger
    if not throwaway and re.search(r"(?<![\w$])HARNESS_\w*=(?!=)|(\s-u|--unset|\bunset)[\s=]*HARNESS_|\benv\s+-i?\s", " ".join(cmd)):
        die("the command sets or clears a HARNESS_ variable. They tell the program which kind of run and which worlds are on record; use --kind, --worlds, --seed or --config")
    here = Path(_git(["rev-parse", "--show-toplevel"]) or os.getcwd()).resolve()  # the checkout whose code runs: the main one or a worktree
    cfg = here / a.config if a.config else None
    if cfg and not cfg.is_file():
        die(f"config {a.config} not found in {here}")
    dirty = code_dirty(here)
    commit = _git(["rev-parse", "HEAD"], cwd=here) or "nogit"
    froz = {n: f["tree"] for n, f in S["freezes"].items() if f["active"]}
    if a.kind == "analysis" and not a.inputs:
        die("--inputs R-...,R-... is required for analysis runs")
    inputs = [x for x in (a.inputs or "").split(",") if x]
    for rid in inputs:
        if rid not in S["runs"]:
            die(f"input run {rid} is not in the ledger")
    rid = f"R-{dt.datetime.now(dt.timezone.utc):%Y%m%d-%H%M%S}-{secrets.token_hex(3)}"
    start = {"run_id": rid, "arm": a.arm, "kind": a.kind, "worlds": a.worlds, "seed": a.seed, "task": a.task, "campaign": a.campaign,
             "config": a.config, "config_sha": sha_file(cfg) if cfg else None, "commit": commit, "dirty": bool(dirty), "checkout": str(here), "root": str(ROOT),
             "cwd": os.getcwd(), "cmd": cmd, "inputs": inputs, "mock": bool(a.mock), "freezes": froz, "decision": a.decision,
             "host": platform.node(), "python": platform.python_version(), "remote": bool(a.remote)}
    problems = refusals(S, start, dirty)
    if a.kind == "official":
        problems += [f"frozen files have changed: {n}" for n, f in S["freezes"].items() if f["active"] and tree_hash(f["paths"])[0] != f["tree"]]
    if problems:
        die(f"{a.kind} run refused:\n  - " + "\n  - ".join(problems))
    rd = RESULTS / rid
    rd.mkdir(parents=True)

    def begin():
        if not a.remote:
            append("run_start", a.actor, start)
            save_state(render_too=False)
    env = dict(os.environ, HARNESS_RUN_ID=rid, HARNESS_RUN_DIR=str(rd), HARNESS_RUN_KIND=a.kind, HARNESS_WORLDS=a.worlds or "",
               HARNESS_SEED=str(a.seed if a.seed is not None else ""), HARNESS_CONFIG=a.config or "", HARNESS_MOCK="1" if a.mock else "0",
               HARNESS_INPUTS=",".join(inputs))
    with open(rd / "stdout.log", "w") as log:
        fcntl.flock(log, fcntl.LOCK_EX)  # until the end is on record; the command inherits it (see still_runs)
        end = end_of_run(rid, *run_command(cmd, env, log, begin))
        if a.remote:
            write_atomic(rd / "run_manifest.json", json.dumps({"start": start, "end": end}, indent=1))
        else:
            record_end(a.actor, rid, end)
    print(f"{rid} exit={end['exit']} dir={rd.relative_to(ROOT)} (log: stdout.log)")
    sys.exit(0 if end["exit"] == 0 else 3)


# ---------------------------------------------------------------- commands: data, freezes, claims, refs, budget
def c_data(a):
    S = build_state()
    if a.sub == "verify":
        bad = [r for r in run_checks(S) if r[1] == "C5-data" and r[0] != "PASS"]
        print("\n".join(f"{r[0]} {r[2]}" for r in bad) or "data manifest verified")
        sys.exit(1 if any(r[0] == "FAIL" for r in bad) else 0)
    need_actor(a.actor)
    homes = {"public-real": "data/raw/", "derived": "data/derived/", "simulated": "data/simulated/"}
    files = list_files([a.path]) or die(f"nothing at {a.path}")
    if a.origin == "public-real" and not (a.source_url and a.license):
        die("public-real data needs --source-url and --license (the terms as read at the source)")
    if a.origin == "derived" and not (a.parents and a.script):
        die("derived data needs --parents (paths it was computed from) and --script")
    if a.origin == "simulated" and not (a.generator and a.seed is not None):
        die("simulated data needs --generator and --seed")
    for f in files:
        r = rel(f)
        if not r.startswith(homes[a.origin]):
            die(f"{r}: {a.origin} data must live under {homes[a.origin]} so that nobody can mistake one kind for another")
        if a.origin == "derived":
            for p in a.parents.split(","):
                if p not in S["data"]:
                    die(f"parent {p} is not in the manifest")
        append("data_add", a.actor, {"path": r, "sha": sha_file(f), "bytes": f.stat().st_size, "origin": a.origin, "source_url": a.source_url,
                                     "license": a.license, "parents": a.parents, "script": a.script, "generator": a.generator, "seed": a.seed, "note": a.note})
    save_state()
    print(f"registered {len(files)} file(s) as {a.origin}")


def c_freeze(a):
    S = build_state()
    if a.sub == "verify":
        ok = True
        for n, f in S["freezes"].items():
            if f["active"]:
                same = tree_hash(f["paths"])[0] == f["tree"]
                ok &= same
                print(f"{'intact ' if same else 'CHANGED'} {n} v{f['version']} {' '.join(f['paths'])}")
        sys.exit(0 if ok else 1)
    need_actor(a.actor, names=["lead", "hari"])
    if a.sub == "add":
        if a.name in S["freezes"] and S["freezes"][a.name]["active"]:
            die(f"'{a.name}' is already frozen; lift it with a decision first")
        tree, n = tree_hash(a.paths)
        if n == 0:
            die("no files match those paths")
        ver = S["freezes"].get(a.name, {}).get("version", 0) + 1
        append("freeze", a.actor, {"name": a.name, "paths": a.paths, "tree": tree, "files": n, "version": ver})
        print(f"froze '{a.name}' v{ver}: {n} files, tree {tree[:12]}")
    else:
        if a.name not in S["freezes"] or not S["freezes"][a.name]["active"]:
            die(f"'{a.name}' is not frozen")
        if a.decision not in {d["id"] for d in S["decisions"]}:
            die(f"decision {a.decision} does not exist; record why the freeze must be lifted first")
        append("freeze_lift", a.actor, {"name": a.name, "decision": a.decision})
        rests = ("analysis made under it, and every official run that plays no episode, such as the calibration,"
                 if a.name in policy().get("freezes_no_arm_reads", []) else "official run whose arm uses it")
        print(f"lifted '{a.name}'. Once its files have changed, every {rests} is stale and must be rerun.")
    save_state()


def run_is_citable(S, rid: str) -> str | None:
    r = S["runs"].get(rid)
    if not r:
        return f"{rid} is not in the ledger"
    if r.get("mock"):
        return f"{rid} is a mock run"
    if r["status"] != "ok":
        return f"{rid} status is {r['status']}"
    if run_faults(r):
        return f"{rid} {run_faults(r)[0]}"
    if rid in S["waivers"]:
        return f"{rid} is under a waiver"
    if r["kind"] == "official":
        return None
    if r["kind"] == "analysis":
        if trial_fault(r):
            return f"{rid} {trial_fault(r)}"
        for i in r.get("inputs", []):
            why = run_is_citable(S, i)
            if why:
                return f"{rid} input: {why}"
        return None
    return f"{rid} is a {r['kind']} run; only official runs and analyses of them can back a claim"


def run_is_design(S, rid: str) -> str | None:
    """Why a run cannot back a design figure (Q-041), or None: it and every input down the chain names no sealed worlds and
    finished, with no mock, before the first official run on a sealed world started, and none is a smoke run or a trial. An imported
    run started when its ID says, not when it was imported."""
    def started(r):
        m = re.match(r"R-(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d)-", r["run_id"])
        return min(r["started"], "{}-{}-{}T{}:{}:{}Z".format(*m.groups())) if m else r["started"]
    first = min([started(r) for r in S["runs"].values() if r["kind"] == "official" and r.get("worlds") in SEALED], default="9999")
    todo, seen = [rid], set()
    while todo:
        x = todo.pop()
        r = S["runs"].get(x)
        why = ("is not in the ledger" if not r else "is a mock run" if r.get("mock") else f"status is {r['status']}" if r["status"] != "ok"
               else run_faults(r)[0] if run_faults(r) else "is under a waiver" if x in S["waivers"]
               else "is of kind smoke, which backs nothing" if r["kind"] == "smoke"
               else f"names {r['worlds']} worlds" if r.get("worlds") in SEALED
               else f"ended after the first official run on a test, shift or variant world started ({first})" if r["ended"] >= first else trial_fault(r))
        if why:
            return f"{x} {why}"
        seen.add(x)
        todo += [i for i in r.get("inputs") or [] if i not in seen]
    return None


def claim_fault(S, c: dict) -> str | None:
    """Why a claim cannot stand, or None. The decision behind a design figure names the claim, or any number of a dev run would do."""
    if c.get("design"):
        return decision_fault(S, c["design"], c["id"]) or run_is_design(S, c["run"])
    return run_is_citable(S, c["run"])


def c_claim(a):
    S = build_state()
    if a.sub == "list":
        for c in S["claims"].values():
            print(f"{c['id']:28} {str(c['value']):>14}  {c['run']}  " + (f"[{DESIGN}, {c['design']}] " if c.get("design") else "") + c["text"][:70])
        return
    if a.sub == "export":
        need_actor(a.actor)
        bad = [f"{c['id']}: {claim_fault(S, c)}" for c in S["claims"].values() if claim_fault(S, c)]
        if bad:
            die("claims not backed by citable runs:\n  - " + "\n  - ".join(bad))
        write_atomic(ROOT / "paper" / "generated" / "claims.tex", claims_tex(S))
        save_state()
        print(f"wrote paper/generated/claims.tex with {len(S['claims'])} claims")
        return
    need_actor(a.actor)
    why = claim_fault(S, {"id": a.id, "run": a.run, "design": a.design})
    if why:
        die(f"claim refused: {why}")
    f = RESULTS / a.run / "claims.json"
    vals = load_json(f) or die(f"{rel(f)} missing or unreadable; the analysis script must write it")
    if a.key not in vals:
        die(f"key {a.key} not in {rel(f)}")
    rec = S["runs"][a.run]["files"].get("claims.json", {})
    if rec.get("sha") != sha_file(f):
        die("claims.json has changed since the run ended")
    append("claim", a.actor, {"id": a.id, "run": a.run, "key": a.key, "value": vals[a.key], "text": a.text, "file_sha": rec["sha"], **({"design": a.design} if a.design else {})})
    save_state()
    print(f"claim {a.id} = {vals[a.key]}")


def claims_tex(S) -> str:
    lines = ["% GENERATED by ./h claim export. Do not edit. Every number in the paper comes from here.",
             "\\makeatletter", "\\providecommand{\\claim}[1]{\\@ifundefined{claim@#1}{\\textbf{??#1??}}{\\@nameuse{claim@#1}}}"]
    for c in sorted(S["claims"].values(), key=lambda c: c["id"]):
        v = str(c["value"]).replace("%", "\\%").replace("_", "\\_") + (f" ({DESIGN})" if c.get("design") else "")
        lines.append(f"\\@namedef{{claim@{c['id']}}}{{{v}}}% {c['run']}")
    return "\n".join(lines + ["\\makeatother", ""])


def c_paper(a):
    S = build_state()
    need_actor(a.actor)
    why = run_is_citable(S, a.run)
    if why:
        die(f"assets refused: {why}")
    out, src = {}, RESULTS / a.run
    for sub in ("tables", "figures"):
        for f in sorted((src / sub).glob("*")) if (src / sub).is_dir() else []:
            recorded = S["runs"][a.run]["files"].get(f"{sub}/{f.name}", {}).get("sha")
            if recorded != sha_file(f):
                die(f"{sub}/{f.name} changed since the run ended")
            dst = ROOT / "paper" / "generated" / sub / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            out[rel(dst)] = recorded
    if not out:
        die("that run has no tables/ or figures/")
    append("assets", a.actor, {"run": a.run, "files": out})
    save_state()
    print(f"copied {len(out)} assets from {a.run}")


def c_ref(a):
    S = build_state()
    if a.sub == "verify":
        bad = [r for r in run_checks(S) if r[1] == "C9-citations" and r[0] != "PASS"]
        print("\n".join(f"{r[0]} {r[2]}" for r in bad) or "all citations verified")
        sys.exit(1 if any(r[0] == "FAIL" for r in bad) else 0)
    need_actor(a.actor)
    if a.verified == "yes" and not (a.url and a.checked):
        die("a verified citation needs --url and --checked (what you compared against the fetched page: title, authors, year, the numbers we quote)")
    append("ref", a.actor, {"key": a.key, "url": a.url, "title": a.title, "year": a.year, "verified": a.verified == "yes", "checked": a.checked or ""})
    save_state()
    print(f"citation {a.key} recorded")


def c_budget(a):
    S = build_state()
    b = S["budget"]
    if a.sub == "show":
        for k in sorted(set(b["caps"]) | set(b["spend"])):
            print(f"{k:5} spent ${b['spend'].get(k, 0):.2f} of ${b['caps'].get(k, 0):.2f}")
        return
    if a.sub == "set":
        need_actor(a.actor, names=["hari"])
        append("budget_set", a.actor, {"kind": a.kind, "cap": a.cap})
    else:
        need_actor(a.actor)
        append("spend", a.actor, {"kind": a.kind, "usd": a.usd, "note": a.note, "run": a.run})
    save_state()
    print("budget updated")


def c_waive(a):
    need_actor(a.actor, names=["integrity-auditor", "hari"])
    if len(a.reason) < 30:
        die("give a real reason (30+ chars)")
    data, S = {"finding": a.finding, "reason": a.reason}, build_state()
    r = S["runs"].get(a.finding)
    if a.finding.startswith("R-"):  # all that stands against a run today, and nothing that may come later
        if r and r["status"] != "running":
            data["faults"] = file_faults(a.finding, r, True, [], []) + [f"{a.finding} {x}" for x in run_faults(r)]
        if not data.get("faults"):
            die(f"nothing stands against {a.finding} that a waiver covers")
        added = [x for x in data["faults"] if x.endswith("was added after the run")]
        if added:  # else anybody could put a result away that he does not like
            die(f"{few(added)}. No waiver covers that: the file has to go. Hari takes it away, because results/ is closed to agents")
    if a.decision or r and r["kind"] == "official":
        why = decision_fault(S, a.decision, a.finding)
        if why:
            die(f"{why}. An official run is put aside only under a decision that names it: --decision D-xxxx")
        data["decision"] = a.decision
    append("waive", a.actor, data)
    save_state()
    print("\n  - ".join(["waived", *data.get("faults", [])]))


# ---------------------------------------------------------------- integrity checks
SCAN_RULES = [
    ("HIGH", r"(?i)\b(placeholder|dummy|fake[d]?|fabricat\w+|made[- ]up|lorem ipsum)\b"),
    ("HIGH", r"(?i)\b(results?|scores?|returns?|profits?|metrics?|rewards?)\w*\s*=\s*[\[(]\s*-?\d+\.?\d*\s*,"),
    ("HIGH", r"(?i)(TODO|FIXME|XXX)[^\n]{0,60}(real|actual|replace|number|result|data)"),
    ("MED", r"(?i)\bsynthetic\b"),
    ("MED", r"(?i)\bmock\w*\b"),
    ("MED", r"(?i)hard-?coded"),
]


def scan() -> list[dict]:
    pol, out = policy(), []
    skip = pol.get("scan_exempt", [])
    for base in pol.get("scan_paths", []):
        for f in list_files([base]):
            r = rel(f)
            if f.suffix not in (".py", ".tex", ".md", ".yaml", ".yml", ".json", ".sh") or any(fnmatch.fnmatch(r, s) for s in skip):
                continue
            try:
                lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            for i, line in enumerate(lines, 1):
                for sev, rx in SCAN_RULES:
                    if re.search(rx, line):
                        fid = sha_bytes(f"{r}|{line.strip()}".encode())[:10]
                        out.append({"id": fid, "sev": sev, "file": r, "line": i, "text": line.strip()[:140]})
                        break
    return out


def number_lint() -> list[tuple[str, str]]:
    out = []
    allow = set()
    af = ROOT / "paper" / "numbers_allowlist.tsv"
    if af.exists():
        allow = {ln.split("\t")[0].strip() for ln in af.read_text().splitlines() if ln.strip() and not ln.startswith("#")}
    for f in sorted((ROOT / "paper").rglob("*.tex")) if (ROOT / "paper").is_dir() else []:
        r = rel(f)
        if "/generated/" in r or "/templates/" in r or f.name in policy().get("number_lint_exempt", []):
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            line = re.sub(r"(?<!\\)%.*", "", line)
            line = re.sub(r"\\(ref|cite\w*|label|input|include\w*|claim|url|href|eqref|cref|Cref|autoref|bibliography\w*|usepackage|documentclass|begin|end|vspace|hspace|setlength|includegraphics)(\[[^\]]*\])?\{[^}]*\}", " ", line)
            for m in re.finditer(r"(?<![\w.])-?\d+(?:[.,]\d+)?\s*(?:\\%|%|\\times|x\b)?", line):
                tok = m.group(0).strip()
                bare = re.sub(r"[^\d.]", "", tok)
                if tok in allow or bare in allow:
                    continue
                is_result = "." in bare or "%" in tok or "times" in tok
                if is_result:
                    out.append(("FAIL", f"{r}:{i}: '{tok}' is typed by hand; use \\claim{{...}} or add it to paper/numbers_allowlist.tsv with a reason"))
                elif len(bare) >= 2 and not re.fullmatch(r"(19|20)\d\d", bare):
                    out.append(("WARN", f"{r}:{i}: integer '{tok}' is not from a claim or the allowlist"))
    return out


def ledger_in_git(deep=False) -> tuple[bool, str, str]:
    """C16 (T0.10): the hash chain cannot show that its last events were cut off, or cut off and written again. Git can: every
    version of the ledger that it holds, on any branch or in its own log of what the branches were, must be the beginning of the
    present file. What was found good is kept beside a proof made with the ledger's key, because hashing every version takes longer
    with each commit.
    shortcut: git forgets a commit that was taken back after 30 days; the copy on GitHub does not, once it is pushed."""
    cid, name = "C16-git-ledger", LEDGER.relative_to(ROOT).as_posix()
    if (ROOT / ".git" / "shallow").exists():
        return False, cid, "cannot be checked in a shallow clone, which holds only a part of the history. Fetch the rest: git fetch --unshallow"
    if (ROOT / ".git" / "info" / "grafts").exists():
        return False, cid, ".git/info/grafts hides a part of the history from git; delete that file"
    log = (_git(["--no-replace-objects", "log", "--all", "--reflog", "--full-history", "-m", "--format=%h", "--raw", "--no-abbrev", "--", name], cwd=ROOT)
           if (ROOT / ".git").exists() else "")
    first, commit = {}, ""  # each version's git hash, and the oldest commit that has it; the log starts with the newest
    for line in (log or "").splitlines():
        if line.startswith(":"):
            first.update((blob, commit) for blob in line.split()[2:4] if blob.strip("0"))
        else:
            commit = line or commit
    present, key = LEDGER.read_bytes() if LEDGER.exists() else b"", key_bytes() or b""

    def proof(size, blobs):
        return hmac.new(key, (sha_bytes(present[:size]) + canon(blobs)).encode(), "sha256").hexdigest()
    old = {} if deep else load_json(VERSIONS, {})
    known = old["blobs"] if old.get("proof") == proof(old.get("size"), old.get("blobs")) else []
    new = [b for b in first if b not in known]
    sizes = _git(["cat-file", "--batch-check=%(objectname) %(objectsize)"], cwd=ROOT, stdin="\n".join(new)) if new else ""
    if log is None or sizes is None:
        return False, cid, "git cannot say which versions of the ledger it holds"
    bad = []
    for blob, size in (x.split()[:2] for x in sizes.splitlines()):
        n = int(size) if size.isdigit() else -1
        if sha_git(present[:n]) != blob:
            bad.append(first[blob])
    if bad:
        return False, cid, (f"the present ledger does not begin with what git holds since commit {bad[-1]} ({len(bad)} of {cnt(len(first), 'version')} differ): "
                            "events were cut off or written again, or this checkout is older than another branch")
    if new:
        try:
            write_atomic(VERSIONS, canon({"size": len(present), "blobs": list(first), "proof": proof(len(present), list(first))}))
        except OSError:
            pass  # where nothing can be written, every version is hashed each time
    return True, cid, f"{cnt(len(first), 'version')} of the ledger in git, each the beginning of the present one" if first else "git holds no version of the ledger"


def run_checks(S=None, deep=False) -> list[tuple[str, str, str]]:
    S = S or build_state()
    pol, R = policy(), []
    evs = read_events()

    def add(ok, cid, msg, warn=False):
        R.append(("PASS" if ok else "WARN" if warn else "FAIL", cid, msg))

    # C1 ledger chain
    prev, bad, k = GENESIS, None, key_bytes()
    for i, e in enumerate(evs, 1):
        if "_corrupt" in e:
            bad = f"line {e['_corrupt']} is not valid JSON"
            break
        body = {x: e[x] for x in HASHED}
        if e["seq"] != i or e["prev"] != prev or e["hash"] != event_hash(prev, body):
            bad = f"event {i} breaks the hash chain (edited, removed or reordered)"
            break
        if k and e.get("mac") != hmac.new(k, e["hash"].encode(), "sha256").hexdigest():
            bad = f"event {i} was not written by the harness (bad signature)"
            break
        prev = e["hash"]
    add(not bad, "C1-ledger", bad or f"{cnt(len(evs), 'event')}, chain intact{', signed' if k else ''}")
    # C0 harness files
    init = next((e for e in reversed(evs) if e.get("type") in ("init", "kit_update")), None)
    if init:
        tree, _ = tree_hash(pol.get("harness_paths", []))
        add(tree == init["data"]["harness_tree"], "C0-harness",
            "harness, hooks, agents and rules are as Hari last approved them" if tree == init["data"]["harness_tree"]
            else "harness files changed since they were approved (CLI, hooks, agents, skills or policy). Hari re-approves with: ./h kit approve --actor hari --reason ...")
    # C2 decisions, C3 reviews
    for cid, items in (("C2-decisions", S["decisions"]), ("C3-reviews", S["reviews"])):
        bad = [x["file"] for x in items if not (ROOT / x["file"]).is_file() or sha_file(ROOT / x["file"]) != x["sha"]]
        add(not bad, cid, f"{cnt(len(items), 'file')} on record, unchanged since filing" if not bad else f"changed or missing after filing: {', '.join(bad[:4])}")
    # C4 runs
    bad, warn, gone = [], [], []
    for rid, r in S["runs"].items():
        if r["status"] == "running":
            continue
        waived = S["waivers"].get(rid, {}).get("faults", [])
        bad += [x for x in file_faults(rid, r, deep, warn, gone) + [f"{rid} {x}" for x in run_faults(r)] if x not in waived]
        if r["kind"] == "official" and (r.get("dirty") or r.get("mock")):
            bad.append(f"{rid} is official but dirty or mock")
        if r["kind"] == "official" and r["commit"] != "nogit" and _git(["cat-file", "-e", r["commit"] + "^{commit}"], cwd=ROOT) is None:
            bad.append(f"{rid} commit {r['commit'][:10]} is not in this repository")
    extra = [d.name for d in sorted(RESULTS.iterdir()) if d.is_dir() and d.name not in S["runs"]] if RESULTS.is_dir() else []
    bad += [f"results/{x} is not a registered run" for x in extra]
    waived = [f"{few(w['faults'])}. Waived by {w['actor']}{under(w)}: {w['reason']}" for w in S["waivers"].values() if w.get("faults")]
    add(not bad, "C4-runs", f"{cnt(len(S['runs']), 'run')} on record, outputs unchanged{' but for what was waived' if waived else ''}" if not bad else "; ".join(bad[:5]))
    if warn:
        R.append(("WARN", "C4-runs", f"{len(warn)} large files are stored elsewhere: {warn[0]} missing"))
    if gone:  # single items stay out of git (Q-039), so a clone lacks them
        R.append(("WARN", "C4-runs", f"{cnt(len(gone), 'file')} kept out of git {'is' if len(gone) == 1 else 'are'} not on this machine: {gone[0]}"))
    R += [("WARN", "C4-runs", x) for x in waived]
    fetched = [m.parent.relative_to(ROOT).as_posix() for m in sorted((ROOT / "ops" / "incoming").rglob("run_manifest.json")) if m.parent.name not in S["runs"]]
    if fetched:
        R.append(("WARN", "C4-runs", f"{cnt(len(fetched), 'fetched run')} not imported (./h run import): {', '.join(fetched[:4])}"))
    # an arm's own freeze concerns no other arm's episodes (Q-038), and some freezes concern no episode, only the analyses and the official
    # runs that play none: whoever plays one names its worlds, and the calibration is known by its campaign, since it may name worlds too.
    # An input is on record before the run that reads it, so one pass finds all that rests on a stale run
    beside, stale = set(pol.get("freezes_no_arm_reads", [])), []
    for rid, r in S["runs"].items():
        moved = {n for n, t in (r.get("freezes") or {}).items() if S["freezes"].get(n, {}).get("tree") != t}
        others = {n for n in moved if n.startswith("arm:") and n != f"arm:{r['arm']}"}
        spared = beside if r.get("worlds") and not (r.get("campaign") or "").startswith("calibration-") else set()
        if (r["kind"] == "official" and moved - spared - others
                or r["kind"] == "analysis" and (moved & beside or any(i in stale for i in r.get("inputs") or []))):
            stale.append(rid)
    old = [x for x in stale if S["runs"][x]["kind"] == "official"]
    if old:
        R.append(("WARN", "C4-runs", f"{len(old)} official runs predate the current freezes and cannot back claims: {', '.join(old[:4])}"))
    # C5 data
    bad, absent = [], []
    for p, d in S["data"].items():
        f = ROOT / p
        if not f.is_file():
            absent.append(p)
        elif sha_file(f) != d["sha"]:
            bad.append(f"{p} changed since it was registered")
    if absent:
        R.append(("WARN", "C5-data", f"{cnt(len(absent), 'registered data file')} not on this machine (raw data is not committed; fetch with make data): {absent[0]}"))
    if (ROOT / "data").is_dir():
        bad += [f"{rel(f)} is not in the manifest" for f in list_files(["data"]) if rel(f) not in S["data"] and f.name not in (".gitkeep", "README.md")]
    add(not bad, "C5-data", f"{cnt(len(S['data']), 'data file')} registered and unchanged" if not bad else "; ".join(bad[:5]))
    # C6 freezes
    bad = [n for n, f in S["freezes"].items() if f["active"] and tree_hash(f["paths"])[0] != f["tree"]]
    add(not bad, "C6-freezes", f"{cnt(sum(f['active'] for f in S['freezes'].values()), 'freeze')} in force, files unchanged" if not bad else f"frozen files changed: {', '.join(bad)}")
    # C7 claims
    bad, lost = [], []

    def fault(c):  # of a claim, and in the same words of a file that was copied into the paper
        return claim_fault(S, c) or (  # a design figure cannot be made again: its time is over
            "rests on runs made before the current freeze" if c["run"] in stale and not c.get("design") else None)
    for c in S["claims"].values():
        why = fault(c)
        f = RESULTS / c["run"] / "claims.json"
        cur = load_json(f, {}) or {}
        if why:
            bad.append(f"{c['id']}: {why}")
        elif not f.is_file() or sha_file(f) != c["file_sha"] or cur.get(c["key"]) != c["value"]:
            bad.append(f"{c['id']}: value no longer matches {c['run']}/claims.json")
    ct = ROOT / "paper" / "generated" / "claims.tex"
    if S["claims"] and ct.exists() and ct.read_text(encoding="utf-8") != claims_tex(S):
        bad.append("paper/generated/claims.tex is out of date or edited; run ./h claim export")
    copies = {p: (sha, asset["run"]) for asset in S["assets"] for p, sha in asset["files"].items()}  # of each file the last copy counts
    for p, (sha, rid) in copies.items():
        if not (ROOT / p).is_file():
            lost.append(("WARN", "C7-claims", f"{p}, copied from {rid}, is no longer there"))
            continue
        why = fault({"run": rid})
        if sha_file(ROOT / p) != sha:
            bad.append(f"{p} differs from the run that produced it")
        elif why:
            bad.append(f"{p}: {why}")
    gen = ROOT / "paper" / "generated"
    known = set(copies) | {"paper/generated/claims.tex"}
    bad += [f"{rel(f)} was not produced by the harness" for f in list_files(["paper/generated"]) if rel(f) not in known and f.name != ".gitkeep"] if gen.is_dir() else []
    add(not bad, "C7-claims", f"{cnt(len(S['claims']), 'claim')} registered, each traced to citable runs" if not bad else "; ".join(bad[:5]))
    R += lost
    # C8 numbers typed by hand
    nl = number_lint()
    fails = [m for s, m in nl if s == "FAIL"]
    add(not fails, "C8-paper-numbers", "no hand-typed result numbers in the paper" if not fails else f"{len(fails)} hand-typed numbers, first: {fails[0]}")
    if [m for s, m in nl if s == "WARN"]:
        R.append(("WARN", "C8-paper-numbers", f"{sum(s == 'WARN' for s, _ in nl)} integers to justify, first: {[m for s, m in nl if s == 'WARN'][0]}"))
    # C9 citations
    bib = ROOT / "paper" / "refs.bib"
    keys = re.findall(r"@\w+\{\s*([^,\s]+)\s*,", bib.read_text(encoding="utf-8", errors="replace")) if bib.exists() else []
    bad = [k for k in keys if not S["refs"].get(k, {}).get("verified")]
    add(not bad, "C9-citations", f"{cnt(len(keys), 'bibliography entry').replace('entrys', 'entries')} checked against the source" if not bad else f"unverified citations: {', '.join(bad[:8])}")
    # C10 tasks, C11 gates
    bad = []
    for t in S["tasks"].values():
        if t["status"] == "done":
            revs = latest_reviews(S, f"task:{t['id']}")
            if not (t.get("evidence") or t.get(ADDED)):
                bad.append(f"{t['id']} done without evidence")
            for who in t.get("review", []):
                if revs.get(who, {}).get("verdict") != "pass" or who == t.get("started_by"):
                    bad.append(f"{t['id']} done without an independent pass from {who}")
    add(not bad, "C10-tasks", f"{cnt(sum(t['status'] == 'done' for t in S['tasks'].values()), 'completed task')} with evidence and independent review" if not bad else "; ".join(bad[:5]))
    bad = []
    for g in S["gates"].values():
        if g["status"] == "passed":
            revs = latest_reviews(S, f"gate:{g['id']}")
            bad += [f"{g['id']} passed without {w}" for w in g["reviewers"] if revs.get(w, {}).get("verdict") != "pass"]
            if g.get("human") and g.get("passed_by") != "hari":
                bad.append(f"{g['id']} needs Hari's sign-off")
    add(not bad, "C11-gates", f"{cnt(sum(g['status'] == 'passed' for g in S['gates'].values()), 'passed gate')} with every required signature" if not bad else "; ".join(bad))
    # C12 budget
    over = [f"{k}: ${v:.2f} of ${S['budget']['caps'].get(k, 0):.2f}" for k, v in S["budget"]["spend"].items() if v > S["budget"]["caps"].get(k, 0)]
    add(not over, "C12-budget", "spend is within the caps" if not over else "over budget, " + "; ".join(over))
    # C13 tripwires
    open_high = [x for x in scan() if x["sev"] == "HIGH" and x["id"] not in S["waivers"]]
    add(not open_high, "C13-tripwires", "no untriaged fabrication tripwires" if not open_high else f"{len(open_high)} to triage (./h scan), first: {open_high[0]['file']}:{open_high[0]['line']}")
    # C14 sealed worlds
    bad = []
    sealed = [r for r in S["runs"].values() if r.get("worlds") in SEALED]
    for arm, family in sorted({(r["arm"], r["worlds"]) for r in sealed}):
        runs = [r for r in sealed if (r["arm"], r["worlds"], r["kind"]) == (arm, family, "official")]
        unexplained = {r.get("campaign") for r in runs} - {r.get("campaign") for r in runs if not decision_fault(S, r.get("decision"), arm)}
        if len(unexplained) > pol.get("max_test_campaigns_per_arm", 1):
            bad.append(f"{arm} was evaluated on {family} worlds in {len(unexplained)} campaigns without a decision that names it")
    bad += [f"{r['run_id']} touched {r['worlds']} worlds outside an official run" for r in sealed if r["kind"] not in ("official", "analysis")]
    add(not bad, "C14-test-seal", "test, shift and variant worlds were used only by registered official evaluations" if not bad else "; ".join(bad))
    # C15 Hari's SSH signatures (T0.8): from his first signed event on, every hari event must verify against harness/hari.pub
    # ponytail: runs ssh-keygen once per signed hari event on every check; cache verified hashes if that gets slow
    first = next((i for i, e in enumerate(evs) if e.get("actor") == "hari" and "signer" in (e.get("data") or {})), None)
    bad = [] if first is None else [str(e.get("seq")) for e in evs[first:] if e.get("actor") == "hari" and not hari_verify(
        e.get("hash", ""), e.get("sshsig", ""), (e.get("data") or {}).get("signer", ""))]
    add(not bad, "C15-hari-sig", "no SSH-signed hari event yet" if first is None else
        f"every hari event from seq {evs[first].get('seq')} on carries a valid signature by the key in harness/hari.pub" if not bad
        else f"hari events without a valid signature by the key in harness/hari.pub: seq {', '.join(bad[:6])}")
    add(*ledger_in_git(deep))
    return R


def c_check(a):
    S = build_state()
    R = run_checks(S, deep=a.deep)
    if a.json:
        print(json.dumps([{"status": s, "check": c, "detail": m} for s, c, m in R], indent=1))
    else:
        for s, c, m in R:
            print(f"{s:4} {c:18} {m}")
    sys.exit(1 if any(s == "FAIL" for s, _, _ in R) or (a.strict and any(s == "WARN" for s, _, _ in R)) else 0)


def c_scan(a):
    S = build_state()
    for x in scan():
        w = " (waived)" if x["id"] in S["waivers"] else ""
        if a.all or (x["sev"] == "HIGH" and not w):
            print(f"{x['sev']:4} {x['id']} {x['file']}:{x['line']}{w}  {x['text']}")


# ---------------------------------------------------------------- brief, render, sessions, hooks
def phase_of(S) -> str:
    for g in S["gates"].values():
        if g["status"] != "passed" and not g.get("optional"):
            return f"{g.get('phase', '?')} (working towards {g['id']}: {g['title']})"
    return "complete"


def brief(S=None, checks=None) -> str:
    S = S or build_state()
    checks = checks or [{"status": s, "check": k, "detail": m} for s, k, m in run_checks(S)]
    T = S["tasks"]
    L = [f"== LAB BRIEF {now()} | session {session_label()} | phase {phase_of(S)} ==",
         f"Tasks: {sum(t['status'] == 'done' for t in T.values())}/{len(T)} done. Ledger: {S['events']} events."]
    prog = [t for t in T.values() if t["status"] in ("in_progress", "review", "blocked")]
    if prog:
        L.append("In flight:")
        L += [f"  {t['id']} [{t['status']}] {t.get('started_by', t.get('owner'))}: {t['title']}" + (f" -- BLOCKED: {t['block_reason'][:100]}" if t["status"] == "blocked" else "") for t in prog]
    yesterday = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    long = [f"  {r['run_id']} {r['kind']} {r['arm']}, started {r['started']}" for r in S["runs"].values() if r["status"] == "running" and r["started"] < yesterday]
    if long:
        L += ["Runs without an end for more than a day (if nothing of one runs any more: ./h run close <ID> --actor <who> --reason ...):"] + long
    ready = [t for t in T.values() if t["status"] == "todo" and not deps_open(S, t) and (not t.get("needs_gate") or S["gates"].get(t["needs_gate"], {}).get("status") == "passed")]
    L.append("Ready to start (dependencies met):")
    L += [f"  {t['id']} {t.get('owner', ''):18} {t['title']}" for t in ready[:10]] or ["  none"]
    hs = [h for s in S["sessions"].values() for h in s["handovers"]]
    if hs:
        h = hs[-1]
        L += [f"Last handover ({h['ts']} by {h['actor']}):", f"  {h['summary'][:700]}", f"  NEXT: {h['next'][:400]}"] + ([f"  RISKS: {h['risks'][:300]}"] if h.get("risks") else [])
    open_rev = [f"  {r['target']} {r['actor']}: {r['verdict']} ({r['file']})" for tgt in {r["target"] for r in S["reviews"]} for r in latest_reviews(S, tgt).values() if r["verdict"] != "pass"]
    if open_rev:
        L += ["Reviews not yet passed:"] + open_rev[:8]
    qs = [q for q in S["questions"].values() if not q["answer"]]
    if qs:
        L += ["Waiting on Hari:"] + [f"  {q['id']} {q['text'][:160]}" for q in qs]
    b = S["budget"]
    L.append("Budget: " + ", ".join(f"{k} ${b['spend'].get(k, 0):.0f}/${b['caps'].get(k, 0):.0f}" for k in sorted(b["caps"])))
    bad = [f"{c['check']}: {c['detail']}" for c in checks if c["status"] == "FAIL"]
    L += (["INTEGRITY FAILURES (fix before anything else):"] + [f"  {x[:220]}" for x in bad]) if bad else ["Integrity: all checks pass."]
    L += ["Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; "
          "never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md."]
    return "\n".join(L)


def c_brief(a):
    print(brief())


def session_md(S, s) -> str:
    L = [f"# Session {s['id']}", "", f"- First event: {s['first']}", f"- Last event: {s['last']}", f"- Ledger events: {s['events']}",
         "", "Generated from the ledger by `./h render`. Do not edit; add to it with `./h note`, `./h decision add` and `./h handover`.", ""]
    L += ["## Handover notes", ""]
    for h in s["handovers"] or []:
        L += [f"### {h['ts']} by {h['actor']}", "", h["summary"], "", f"**Next:** {h['next']}", ""] + ([f"**Risks and doubts:** {h['risks']}", ""] if h.get("risks") else [])
    if not s["handovers"]:
        L += ["None written in this session.", ""]
    L += ["## Timeline", "", "| Time (UTC) | Who | What |", "|---|---|---|"]
    L += [f"| {x['ts'][11:16]} | {x['actor']} | {x['text'].replace('|', '/').replace(chr(10), ' ')} |" for x in s["timeline"]]
    return "\n".join(L) + "\n"


CHECK_CACHE = H / ".checks.json"


def cached_checks(S, fresh: bool) -> list[dict]:
    c = load_json(CHECK_CACHE, None)
    if not fresh and c and time.time() - c["at"] < policy().get("check_cache_seconds", 120) and c["head"] == S["head"]:
        return c["checks"]
    checks = [{"status": s, "check": k, "detail": m} for s, k, m in run_checks(S)]
    write_atomic(CHECK_CACHE, json.dumps({"at": time.time(), "head": S["head"], "checks": checks}))
    return checks


def do_render(S=None, fresh=False):
    S = S or build_state()
    checks = cached_checks(S, fresh)
    for s in S["sessions"].values():
        write_atomic(DOCS / "sessions" / f"{s['id']}.md", session_md(S, s))
    if S["sessions"]:
        last = list(S["sessions"].values())[-1]
        write_atomic(DOCS / "sessions" / "LATEST.md", f"Latest session: [{last['id']}]({last['id']}.md)\n\n```\n{brief(S, checks)}\n```\n")
    rows = ["# Tasks", "", "Generated by `./h render` from harness/tasks.json and the ledger. Do not edit.", "", "| ID | Status | Owner | Title | Reviewers | Gate |", "|---|---|---|---|---|---|"]
    rows += [f"| {t['id']} | {t['status']} | {t.get('owner', '')} | {t['title']} | {', '.join(t.get('review', []))} | {t.get('gate', '')} |" for t in S["tasks"].values()]
    write_atomic(DOCS / "TASKS.md", "\n".join(rows) + "\n")
    if TEMPLATE.exists():
        gates = [dict(g, blockers=[] if g["status"] == "passed" else gate_blockers(S, g["id"]),
                      reviews=[{"who": w, "verdict": latest_reviews(S, f"gate:{g['id']}").get(w, {}).get("verdict", "none"),
                                "file": latest_reviews(S, f"gate:{g['id']}").get(w, {}).get("file")} for w in g["reviewers"]]) for g in S["gates"].values()]
        data = {"project": policy().get("project"), "title": policy().get("title"), "updated": now(), "phase": phase_of(S), "head": S["head"], "events": S["events"],
                "tasks": list(S["tasks"].values()), "gates": gates, "decisions": S["decisions"], "reviews": S["reviews"],
                "runs": [{k: v for k, v in r.items() if k not in ("files", "cmd", "freezes")} | {"n_files": len(r.get("files") or {})} for r in S["runs"].values()],
                "claims": list(S["claims"].values()), "refs": list(S["refs"].values()), "questions": list(S["questions"].values()),
                "data": list(S["data"].values()), "freezes": [dict(f, name=n) for n, f in S["freezes"].items()], "budget": S["budget"], "checks": checks,
                "sessions": [{k: v for k, v in s.items() if k != "timeline"} | {"timeline": s["timeline"][-40:]} for s in S["sessions"].values()],
                "phases": policy().get("phases", [])}
        blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        write_atomic(STATUS, TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", blob))


def c_render(a):
    do_render(fresh=True)
    print(f"rendered {STATUS.relative_to(ROOT)}, docs/sessions/, docs/TASKS.md")


def open_session(claude_session: str, source: str):
    cur = load_json(SESSION, None)
    if cur and cur.get("claude_session") == claude_session:
        return
    n = (cur["n"] if cur else max([int(k[2:]) for k in build_state()["sessions"]] or [0])) + 1
    write_atomic(SESSION, json.dumps({"n": n, "claude_session": claude_session, "opened": now()}))
    append("session_open", "lead", {"claude_session": claude_session[:12], "source": source})


def c_hook(a):
    try:
        inp = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        inp = {}
    if not read_events():
        if a.event == "sessionstart":
            print("Lab harness is not initialised. Read START_HERE.md, then run: ./h init --actor lead")
        return
    if a.event == "sessionstart":
        open_session(inp.get("session_id", "unknown"), inp.get("source", "startup"))
        S = save_state()
        print(brief(S))
    elif a.event == "precompact":
        S = build_state()
        fly = ", ".join(t["id"] for t in S["tasks"].values() if t["status"] in ("in_progress", "review")) or "none"
        print(f"Keep in the summary: lab session {session_label()}; tasks in flight: {fly}; any review or gate you were waiting on; "
              "decisions made but not yet recorded with ./h decision add; and the instruction to run ./h brief first after compaction.")
    elif a.event == "stop":
        S = save_state()
        if inp.get("stop_hook_active"):
            return
        evs = [e for e in read_events() if "_corrupt" not in e and e["session"] == session_label()]
        said = " ".join(e["data"].get("text", "") + e["data"].get("summary", "") + e["data"].get("next", "") for e in evs if e["type"] in ("note", "handover"))
        live = [k for k, v in (load_json(ROOT / "ops" / "vast_instances.json", {}) or {}).items() if v.get("status") == "up" and f"instance {k}" not in said]
        if live:
            print(json.dumps({"decision": "block", "reason": (
                f"vast.ai instance(s) {', '.join(live)} are still up and billing. Either have run-operator sync and bring them down "
                "(bash tools/vast.sh sync <id>, then down <id>), or, if a registered job is meant to keep running, record it: "
                "./h note --actor lead \"instance <id> left running for <job> until <time>; next check at <time>\".")}))
            return
        last = max([e["seq"] for e in evs if e["type"] == "handover"] or [0])
        since = [e for e in evs if e["seq"] > last and e["type"] in ("task_submit", "task_done", "decision", "review", "gate_pass", "run_end", "claim", "freeze", "freeze_lift", "task_block")]
        if len(since) >= policy().get("handover_after_events", 6) or any(e["type"] in ("gate_pass", "task_done", "task_block") for e in since):
            print(json.dumps({"decision": "block", "reason": (
                f"{len(since)} recorded events since the last handover note. Before stopping, write one so the next session can resume cold:\n"
                "./h handover --actor lead --summary \"<what changed, what was verified and how, what is still uncertain>\" "
                "--next \"<the exact first action>\" --risks \"<doubts, open review points>\"\nThen commit: git add -A && git commit -m 'lab: handover'.")}))
    elif a.event == "sessionend":
        save_state()


# ---------------------------------------------------------------- argument parsing
def A(*names, **kw):
    return names, kw


def build_parser():
    p = argparse.ArgumentParser(prog="h", description=__doc__.splitlines()[0])
    top = p.add_subparsers(dest="cmd", required=True)
    groups = {}

    def add(path, fn, *args, actor=False):
        parts = path.split()
        if len(parts) == 1:
            q = top.add_parser(parts[0])
        else:
            if parts[0] not in groups:
                groups[parts[0]] = top.add_parser(parts[0]).add_subparsers(dest="sub", required=True)
            q = groups[parts[0]].add_parser(parts[1])
        if actor:
            q.add_argument("--actor", required=True)
        for names, kw in args:
            q.add_argument(*names, **kw)
        q.set_defaults(fn=fn)

    add("init", c_init, actor=True)
    add("kit approve", c_kit, A("--reason", required=True), actor=True)
    add("brief", c_brief)
    add("render", c_render)
    add("check", c_check, A("--json", action="store_true"), A("--strict", action="store_true"), A("--deep", action="store_true"))
    add("scan", c_scan, A("--all", action="store_true"))
    add("waive", c_waive, A("--finding", required=True), A("--reason", required=True), A("--decision"), actor=True)
    add("note", c_note, A("text"), A("--task"), actor=True)
    add("handover", c_handover, A("--summary"), A("--next"), A("--risks"), A("--file"), actor=True)
    add("question add", c_question, A("text"), A("--blocking"), actor=True)
    add("question answer", c_question, A("id"), A("text"), A("--signed", type=int), actor=True)
    add("task list", c_task, A("--phase"), A("--status"), A("--owner"))
    add("task ready", c_task)
    add("task show", c_task, A("id"))
    add("task start", c_task, A("id"), actor=True)
    add("task done", c_task, A("id"), A("--evidence"), A("--commit"), actor=True)
    add("task block", c_task, A("id"), A("--reason", required=True), actor=True)
    add("task reopen", c_task, A("id"), A("--reason", required=True), actor=True)
    add("task add", c_task, A("--id", required=True), A("--title", required=True), A("--phase", required=True), A("--owner", required=True),
        A("--deps"), A("--accept", required=True), A("--review"), A("--gate"), A("--reason", required=True), actor=True)
    add("task amend", c_task, A("id"), A("--decision", required=True), A("--accept"), A("--deps"), A("--review"), actor=True)
    add("decision list", c_decision)
    add("decision add", c_decision, A("--title", required=True), A("--context", required=True), A("--options", required=True),
        A("--choice", required=True), A("--why", required=True), A("--wrong-if", dest="wrong_if"), A("--task"), A("--supersedes"),
        A("--irreversible", action="store_true"), A("--needs-hari", dest="needs_hari", action="store_true"), actor=True)
    add("review request", c_review, A("--gate"), A("--task"), A("--scope", required=True), actor=True)
    add("review submit", c_review, A("--gate"), A("--task"), A("--verdict", required=True, choices=["pass", "revise", "fail"]), A("--file", required=True), actor=True)
    add("gate status", c_gate, A("id", nargs="?"))
    add("gate pass", c_gate, A("id"), actor=True)
    add("run list", c_run, A("--arm"), A("--kind"))
    add("run show", c_run, A("id"))
    add("run import", c_run, A("--from", dest="src", required=True), A("--cost-usd", dest="cost_usd", type=float), A("--cost-kind", dest="cost_kind", default="gpu"), actor=True)
    add("run exec", c_run, A("--arm", required=True), A("--kind", required=True, choices=["smoke", "dev", "tune", "official", "analysis"]),
        A("--config"), A("--seed", type=int), A("--worlds", choices=["train", "dev", "test", "shift"]), A("--task"), A("--campaign"),
        A("--inputs"), A("--decision"), A("--remote", action="store_true"), A("--mock", action="store_true"), A("cmdline", nargs=argparse.REMAINDER), actor=True)
    add("run close", c_run, A("id"), A("--reason", required=True), A("--process-gone", dest="process_gone", action="store_true"), actor=True)
    add("data add", c_data, A("--path", required=True), A("--origin", required=True, choices=["public-real", "derived", "simulated"]), A("--source-url", dest="source_url"),
        A("--license"), A("--parents"), A("--script"), A("--generator"), A("--seed", type=int), A("--note"), actor=True)
    add("data verify", c_data)
    add("freeze add", c_freeze, A("name"), A("--paths", nargs="+", required=True), actor=True)
    add("freeze lift", c_freeze, A("name"), A("--decision", required=True), actor=True)
    add("freeze verify", c_freeze)
    add("claim add", c_claim, A("--id", required=True), A("--run", required=True), A("--key", required=True), A("--text", required=True), A("--design", metavar="D-xxxx"), actor=True)
    add("claim export", c_claim, actor=True)
    add("claim list", c_claim)
    add("paper assets", c_paper, A("--run", required=True), actor=True)
    add("ref add", c_ref, A("--key", required=True), A("--url"), A("--title", required=True), A("--year"), A("--verified", required=True, choices=["yes", "no"]), A("--checked"), actor=True)
    add("ref verify", c_ref)
    add("budget show", c_budget)
    add("budget set", c_budget, A("--kind", required=True), A("--cap", type=float, required=True), actor=True)
    add("budget spend", c_budget, A("--kind", required=True), A("--usd", type=float, required=True), A("--note", required=True), A("--run"), actor=True)
    add("hook", c_hook, A("event", choices=["sessionstart", "stop", "precompact", "sessionend"]))
    return p


def main():
    args = build_parser().parse_args()
    if args.cmd not in ("init", "hook", "brief", "render", "check", "scan") and not read_events():
        die("ledger not initialised; run ./h init --actor lead")
    args.fn(args)


if __name__ == "__main__":
    main()
