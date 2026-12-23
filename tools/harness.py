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
import subprocess
import sys
import tempfile
import time
from pathlib import Path

KIT_VERSION = "1.0.0"
GENESIS = "0" * 64


# ---------------------------------------------------------------- paths
def _git(args, cwd=None):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=60)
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
HARI_PUB = H / "hari.pub"  # T0.8: Hari's SSH public key. The private key stays in his ~/.ssh, passphrase-protected
SSH_NS = "lab-harness"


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


def append(etype: str, actor: str, data: dict) -> dict:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        evs = read_events()
        prev = evs[-1]["hash"] if evs else GENESIS
        pub = hari_pub() if actor == "hari" else ""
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
        "decision": lambda: f"decision {d['id']}: {d['title']}",
        "note": lambda: f"note: {d['text'][:240]}",
        "question": lambda: f"question for Hari {d['id']}: {d['text'][:200]}",
        "answer": lambda: f"Hari answered {d['id']}: {d['text'][:200]}",
        "review_request": lambda: f"review requested for {d['target']}",
        "review": lambda: f"review of {d['target']}: {d['verdict'].upper()} ({d['file']})",
        "gate_pass": lambda: f"GATE {d['id']} PASSED",
        "run_end": lambda: f"run {d['run_id']} ended exit={d['exit']} in {d['seconds']}s",
        "run_start": lambda: f"run {d['run_id']} started: arm={d['arm']} kind={d['kind']} worlds={d.get('worlds')} seed={d.get('seed')}",
        "data_add": lambda: f"data registered: {d['path']} ({d['origin']})",
        "freeze": lambda: f"froze '{d['name']}' v{d['version']} ({d['files']} files)",
        "freeze_lift": lambda: f"lifted freeze '{d['name']}' under {d['decision']}",
        "claim": lambda: f"claim {d['id']} = {d['value']} from {d['run']}",
        "assets": lambda: f"paper assets copied from {d['run']} ({len(d['files'])} files)",
        "ref": lambda: f"citation {d['key']} recorded (verified={d['verified']})",
        "budget_set": lambda: f"budget cap {d['kind']} set to ${d['cap']}",
        "spend": lambda: f"spend {d['kind']} ${d['usd']}: {d.get('note', '')}",
        "handover": lambda: f"handover: {d['summary'][:200]}",
        "waive": lambda: f"waived scan finding {d['finding']}: {d['reason'][:120]}",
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
        ss["timeline"].append({"ts": ts, "actor": a, "type": t, "text": describe(e), "seq": e["seq"]})
        if t == "task_add":
            S["tasks"].setdefault(d["task"]["id"], dict(d["task"], status="todo"))
        elif t.startswith("task_") and d.get("id") in S["tasks"]:
            k = S["tasks"][d["id"]]
            if t == "task_start":
                k.update(status="in_progress", started_by=a, started_at=ts, started_seq=e["seq"])
                k.pop("block_reason", None)
            elif t == "task_submit":
                k.update(status="review", evidence=d["evidence"], commit=d.get("commit"), submitted_at=ts)
            elif t == "task_done":
                k.update(status="done", done_at=ts, done_by=a)
            elif t == "task_block":
                k.update(status="blocked", block_reason=d["reason"])
            elif t == "task_reopen":
                k.update(status="todo", reopen_reason=d["reason"])
                for f in ("evidence", "done_at", "started_by", "started_seq"):
                    k.pop(f, None)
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
        elif t == "gate_pass" and d["id"] in S["gates"]:
            S["gates"][d["id"]].update(status="passed", passed_at=ts, passed_by=a)
        elif t == "run_start":
            S["runs"][d["run_id"]] = dict(d, actor=a, started=ts, status="running")
        elif t == "run_end" and d["run_id"] in S["runs"]:
            S["runs"][d["run_id"]].update(status="ok" if d["exit"] == 0 else "failed", ended=ts, exit=d["exit"],
                                          seconds=d["seconds"], files=d["files"], metrics=d.get("metrics"))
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


def deps_open(S, task) -> list[str]:
    return [d for d in task.get("deps", []) if S["tasks"].get(d, {}).get("status") != "done"]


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


def c_question(a):
    S = build_state()
    if a.sub == "add":
        need_actor(a.actor)
        qid = f"Q-{len(S['questions']) + 1:03d}"
        append("question", a.actor, {"id": qid, "text": a.text, "blocking": a.blocking or ""})
        print(qid)
    else:
        need_actor(a.actor, names=["hari"])
        if a.id not in S["questions"]:
            die(f"no question {a.id}")
        append("answer", a.actor, {"id": a.id, "text": a.text})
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
        if t["status"] == "in_progress":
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
            if not r or r["verdict"] != "pass" or r["seq"] < t.get("started_seq", 0):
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
    did = f"D-{len(S['decisions']) + 1:04d}"
    if a.supersedes and a.supersedes not in {d["id"] for d in S["decisions"]}:
        die(f"{a.supersedes} does not exist")
    for field in ("context", "options", "choice", "why"):
        if len(getattr(a, field) or "") < 20:
            die(f"--{field} is too thin (20+ chars). A decision record must let a stranger see what was weighed.")
    path = DOCS / "decisions" / f"{did}-{slug(a.title)}.md"
    body = (f"# {did}: {a.title}\n\n- Date: {now()}\n- Actor: {a.actor}\n- Session: {session_label()}\n- Task: {a.task or 'n/a'}\n"
            f"- Reversible: {'no' if a.irreversible else 'yes'}\n- Needs Hari: {'yes' if a.needs_hari else 'no'}\n"
            f"- Supersedes: {a.supersedes or 'n/a'}\n\n## Context\n\n{a.context}\n\n## Options considered\n\n{a.options}\n\n"
            f"## Decision\n\n{a.choice}\n\n## Why\n\n{a.why}\n\n## How we would know it was wrong\n\n{a.wrong_if or 'Not stated.'}\n")
    write_atomic(path, body)
    append("decision", a.actor, {"id": did, "title": a.title, "file": rel(path), "sha": sha_file(path), "task": a.task,
                                 "needs_hari": bool(a.needs_hari), "irreversible": bool(a.irreversible), "supersedes": a.supersedes,
                                 "choice": a.choice[:400]})
    save_state()
    print(f"{did} recorded at {rel(path)}")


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
    n = sum(1 for r in S["reviews"] if r["target"] == target and r["actor"] == a.actor) + 1
    path = DOCS / "reviews" / f"{target.replace(':', '-')}__{a.actor}__r{n}.md"
    write_atomic(path, f"<!-- {target} | reviewer: {a.actor} | verdict: {a.verdict} | {now()} | {session_label()} -->\n" + text.rstrip() + "\n")
    append("review", a.actor, {"target": target, "verdict": a.verdict, "file": rel(path), "sha": sha_file(path), "round": n})
    save_state()
    print(f"{a.verdict} recorded at {rel(path)}")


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
    fails = [r for r in run_checks(S) if r[0] == "FAIL"]
    b += [f"integrity check {r[1]} fails: {r[2]}" for r in fails]
    if b:
        die(f"{a.id} cannot pass yet:\n  - " + "\n  - ".join(b))
    append("gate_pass", a.actor, {"id": a.id})
    save_state()
    print(f"{a.id} passed")


# ---------------------------------------------------------------- commands: registered runs
def code_dirty() -> list[str]:
    paths = [p for p in policy().get("code_paths", []) if (ROOT / p).exists()]
    out = _git(["status", "--porcelain", "--", *paths], cwd=ROOT) if paths else ""
    return [] if not out else out.splitlines()


def hash_run_dir(d: Path) -> dict:
    blob = policy().get("blob_bytes", 20_000_000)
    files = {}
    for f in sorted(d.rglob("*")):
        if f.is_file() and f.name != "run_manifest.json":
            n = f.stat().st_size
            files[f.relative_to(d).as_posix()] = {"sha": sha_file(f), "bytes": n, **({"blob": True} if n > blob else {})}
    return files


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
        bad = [f for f, m in man["end"]["files"].items() if not (src / f).is_file() or sha_file(src / f) != m["sha"]]
        if bad:
            die(f"files differ from the remote manifest, refusing import: {', '.join(bad[:5])}")
        dst = RESULTS / rid
        if src != dst:
            shutil.copytree(src, dst)
        append("run_start", a.actor, dict(man["start"], imported=True))
        append("run_end", a.actor, dict(man["end"], imported=True))
        if a.cost_usd:
            append("spend", a.actor, {"kind": a.cost_kind, "usd": a.cost_usd, "note": f"run {rid}", "run": rid})
        save_state()
        print(f"imported {rid}")
        return
    # exec
    cmd = a.cmdline[1:] if a.cmdline[:1] == ["--"] else a.cmdline
    if not cmd:
        die("nothing to run; put the command after --")
    pol, cfg = policy(), (ROOT / a.config if a.config else None)
    if cfg and not cfg.is_file():
        die(f"config {a.config} not found")
    dirty = code_dirty()
    commit = _git(["rev-parse", "HEAD"], cwd=ROOT) or "nogit"
    froz = {n: f["tree"] for n, f in S["freezes"].items() if f["active"]}
    if a.worlds == "test" and a.kind not in ("official", "analysis"):
        die("test worlds are sealed: only --kind official may touch them")
    if a.kind == "official":
        problems = []
        if a.mock:
            problems.append("a mock run cannot be official")
        if commit == "nogit":
            problems.append("not a git repository")
        if dirty:
            problems.append(f"uncommitted code changes: {'; '.join(dirty[:4])}")
        if not cfg:
            problems.append("--config is required")
        for need in pol.get("official_requires_freezes", []):
            if need not in froz:
                problems.append(f"freeze '{need}' is not active")
        g = pol.get("test_worlds_require_gate")
        if a.worlds == "test":
            if g and S["gates"].get(g, {}).get("status") != "passed":
                problems.append(f"gate {g} has not passed")
            if f"arm:{a.arm}" not in froz:
                problems.append(f"arm '{a.arm}' is not frozen (./h freeze add arm:{a.arm} ...)")
            if not a.campaign:
                problems.append("--campaign is required for test-world runs")
            camps = {r.get("campaign") for r in S["runs"].values() if r["arm"] == a.arm and r["kind"] == "official" and r.get("worlds") == "test"}
            if a.campaign and a.campaign not in camps and len(camps) >= pol.get("max_test_campaigns_per_arm", 1) and not a.decision:
                problems.append(f"arm '{a.arm}' already used its test-world evaluation ({', '.join(sorted(camps))}); a further one needs --decision D-xxxx and is reported in the paper")
        bad = [n for n, f in S["freezes"].items() if f["active"] and tree_hash(f["paths"])[0] != f["tree"]]
        if bad:
            problems.append(f"frozen files have changed: {', '.join(bad)}")
        if problems:
            die("official run refused:\n  - " + "\n  - ".join(problems))
    if a.kind == "analysis" and not a.inputs:
        die("--inputs R-...,R-... is required for analysis runs")
    inputs = [x for x in (a.inputs or "").split(",") if x]
    for rid in inputs:
        if rid not in S["runs"]:
            die(f"input run {rid} is not in the ledger")
    rid = f"R-{dt.datetime.now(dt.timezone.utc):%Y%m%d-%H%M%S}-{secrets.token_hex(3)}"
    rd = RESULTS / rid
    rd.mkdir(parents=True)
    start = {"run_id": rid, "arm": a.arm, "kind": a.kind, "worlds": a.worlds, "seed": a.seed, "task": a.task, "campaign": a.campaign,
             "config": a.config, "config_sha": sha_file(cfg) if cfg else None, "commit": commit, "dirty": bool(dirty), "cmd": cmd,
             "inputs": inputs, "mock": bool(a.mock), "freezes": froz, "decision": a.decision,
             "host": platform.node(), "python": platform.python_version(), "remote": bool(a.remote)}
    if not a.remote:
        append("run_start", a.actor, start)
        save_state(render_too=False)
    env = dict(os.environ, HARNESS_RUN_ID=rid, HARNESS_RUN_DIR=str(rd), HARNESS_RUN_KIND=a.kind, HARNESS_WORLDS=a.worlds or "",
               HARNESS_SEED=str(a.seed if a.seed is not None else ""), HARNESS_CONFIG=a.config or "", HARNESS_MOCK="1" if a.mock else "0",
               HARNESS_INPUTS=",".join(inputs))
    t0 = time.time()
    with open(rd / "stdout.log", "w") as log:
        code = subprocess.run(cmd, cwd=os.getcwd(), env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    res = load_json(rd / "result.json", {}) or {}
    end = {"run_id": rid, "exit": code, "seconds": round(time.time() - t0, 1), "files": hash_run_dir(rd),
           "metrics": res.get("metrics"), "api_calls": res.get("api_calls"), "cost_usd": res.get("cost_usd")}
    if a.remote:
        write_atomic(rd / "run_manifest.json", json.dumps({"start": start, "end": end}, indent=1))
    else:
        append("run_end", a.actor, end)
        if res.get("cost_usd"):
            append("spend", a.actor, {"kind": res.get("cost_kind", "api"), "usd": float(res["cost_usd"]), "note": f"run {rid}", "run": rid})
        save_state()
    print(f"{rid} exit={code} dir={rd.relative_to(ROOT)} (log: stdout.log)")
    sys.exit(0 if code == 0 else 3)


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
        print(f"lifted '{a.name}'. Every official run made under it is now stale and must be rerun.")
    save_state()


def run_is_citable(S, rid: str) -> str | None:
    r = S["runs"].get(rid)
    if not r:
        return f"{rid} is not in the ledger"
    if r.get("mock"):
        return f"{rid} is a mock run"
    if r["status"] != "ok":
        return f"{rid} status is {r['status']}"
    if r["kind"] == "official":
        return None
    if r["kind"] == "analysis":
        for i in r.get("inputs", []):
            why = run_is_citable(S, i)
            if why:
                return f"{rid} input: {why}"
        return None
    return f"{rid} is a {r['kind']} run; only official runs and analyses of them can back a claim"


def c_claim(a):
    S = build_state()
    if a.sub == "list":
        for c in S["claims"].values():
            print(f"{c['id']:28} {str(c['value']):>14}  {c['run']}  {c['text'][:70]}")
        return
    if a.sub == "export":
        need_actor(a.actor)
        bad = [f"{c['id']}: {run_is_citable(S, c['run'])}" for c in S["claims"].values() if run_is_citable(S, c["run"])]
        if bad:
            die("claims not backed by citable runs:\n  - " + "\n  - ".join(bad))
        write_atomic(ROOT / "paper" / "generated" / "claims.tex", claims_tex(S))
        save_state()
        print(f"wrote paper/generated/claims.tex with {len(S['claims'])} claims")
        return
    need_actor(a.actor)
    why = run_is_citable(S, a.run)
    if why:
        die(f"claim refused: {why}")
    f = RESULTS / a.run / "claims.json"
    vals = load_json(f) or die(f"{rel(f)} missing or unreadable; the analysis script must write it")
    if a.key not in vals:
        die(f"key {a.key} not in {rel(f)}")
    rec = S["runs"][a.run]["files"].get("claims.json", {})
    if rec.get("sha") != sha_file(f):
        die("claims.json has changed since the run ended")
    append("claim", a.actor, {"id": a.id, "run": a.run, "key": a.key, "value": vals[a.key], "text": a.text, "file_sha": rec["sha"]})
    save_state()
    print(f"claim {a.id} = {vals[a.key]}")


def claims_tex(S) -> str:
    lines = ["% GENERATED by ./h claim export. Do not edit. Every number in the paper comes from here.",
             "\\makeatletter", "\\providecommand{\\claim}[1]{\\@ifundefined{claim@#1}{\\textbf{??#1??}}{\\@nameuse{claim@#1}}}"]
    for c in sorted(S["claims"].values(), key=lambda c: c["id"]):
        v = str(c["value"]).replace("%", "\\%").replace("_", "\\_")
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
    append("waive", a.actor, {"finding": a.finding, "reason": a.reason})
    save_state()
    print("waived")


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
        body = {x: e[x] for x in ("seq", "ts", "actor", "session", "type", "data")}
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
    bad, warn = [], []
    for rid, r in S["runs"].items():
        if r["status"] == "running":
            continue
        for f, m in (r.get("files") or {}).items():
            p = RESULTS / rid / f
            if not p.is_file():
                (warn if m.get("blob") else bad).append(f"{rid}/{f} missing")
            elif (p.stat().st_size != m["bytes"]) if (m.get("blob") and not deep) else (sha_file(p) != m["sha"]):
                bad.append(f"{rid}/{f} changed after the run")
        if r["kind"] == "official" and (r.get("dirty") or r.get("mock")):
            bad.append(f"{rid} is official but dirty or mock")
        if r["kind"] == "official" and r["commit"] != "nogit" and _git(["cat-file", "-e", r["commit"] + "^{commit}"], cwd=ROOT) is None:
            bad.append(f"{rid} commit {r['commit'][:10]} is not in this repository")
        if r["kind"] == "official" and r["status"] == "ok" and any(r["arm"].startswith(p) for p in pol.get("llm_arm_prefixes", [])) and not r.get("api_calls"):
            bad.append(f"{rid} is an LLM arm with no logged API calls")
    extra = [d.name for d in sorted(RESULTS.iterdir()) if d.is_dir() and d.name not in S["runs"]] if RESULTS.is_dir() else []
    bad += [f"results/{x} is not a registered run" for x in extra]
    add(not bad, "C4-runs", f"{cnt(len(S['runs']), 'run')} on record, outputs unchanged" if not bad else "; ".join(bad[:5]))
    if warn:
        R.append(("WARN", "C4-runs", f"{len(warn)} large files are stored elsewhere: {warn[0]}"))
    stale = [rid for rid, r in S["runs"].items() if r["kind"] == "official" and any(S["freezes"].get(n, {}).get("tree") != t for n, t in (r.get("freezes") or {}).items())]
    if stale:
        R.append(("WARN", "C4-runs", f"{len(stale)} official runs predate the current freezes and cannot back claims: {', '.join(stale[:4])}"))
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
    bad = []
    for c in S["claims"].values():
        why = run_is_citable(S, c["run"])
        f = RESULTS / c["run"] / "claims.json"
        cur = load_json(f, {}) or {}
        if why:
            bad.append(f"{c['id']}: {why}")
        elif not f.is_file() or sha_file(f) != c["file_sha"] or cur.get(c["key"]) != c["value"]:
            bad.append(f"{c['id']}: value no longer matches {c['run']}/claims.json")
        elif c["run"] in stale or any(i in stale for i in S["runs"][c["run"]].get("inputs", [])):
            bad.append(f"{c['id']}: rests on runs made before the current freeze")
    ct = ROOT / "paper" / "generated" / "claims.tex"
    if S["claims"] and ct.exists() and ct.read_text(encoding="utf-8") != claims_tex(S):
        bad.append("paper/generated/claims.tex is out of date or edited; run ./h claim export")
    for asset in S["assets"]:
        bad += [f"{p} differs from the run that produced it" for p, sha in asset["files"].items() if not (ROOT / p).is_file() or sha_file(ROOT / p) != sha]
    gen = ROOT / "paper" / "generated"
    known = {p for asset in S["assets"] for p in asset["files"]} | {"paper/generated/claims.tex"}
    bad += [f"{rel(f)} was not produced by the harness" for f in list_files(["paper/generated"]) if rel(f) not in known and f.name != ".gitkeep"] if gen.is_dir() else []
    add(not bad, "C7-claims", f"{cnt(len(S['claims']), 'claim')} registered, each traced to citable runs" if not bad else "; ".join(bad[:5]))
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
            if not t.get("evidence"):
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
    # C14 sealed test worlds
    bad = []
    for arm in {r["arm"] for r in S["runs"].values()}:
        runs = [r for r in S["runs"].values() if r["arm"] == arm and r["kind"] == "official" and r.get("worlds") == "test"]
        unexplained = {r.get("campaign") for r in runs} - {r.get("campaign") for r in runs if r.get("decision")}
        if len(unexplained) > pol.get("max_test_campaigns_per_arm", 1):
            bad.append(f"{arm} was evaluated on test worlds in {len(unexplained)} campaigns without a decision record")
    touched = [r["run_id"] for r in S["runs"].values() if r.get("worlds") == "test" and r["kind"] not in ("official", "analysis")]
    bad += [f"{x} touched test worlds outside an official run" for x in touched]
    add(not bad, "C14-test-seal", "test worlds were used only by registered official evaluations" if not bad else "; ".join(bad))
    # C15 Hari's SSH signatures (T0.8): from his first signed event on, every hari event must verify against harness/hari.pub
    # ponytail: runs ssh-keygen once per signed hari event on every check; cache verified hashes if that gets slow
    first = next((i for i, e in enumerate(evs) if e.get("actor") == "hari" and "signer" in (e.get("data") or {})), None)
    bad = [] if first is None else [str(e.get("seq")) for e in evs[first:] if e.get("actor") == "hari" and not hari_verify(
        e.get("hash", ""), e.get("sshsig", ""), (e.get("data") or {}).get("signer", ""))]
    add(not bad, "C15-hari-sig", "no SSH-signed hari event yet" if first is None else
        f"every hari event from seq {evs[first].get('seq')} on carries a valid signature by the key in harness/hari.pub" if not bad
        else f"hari events without a valid signature by the key in harness/hari.pub: seq {', '.join(bad[:6])}")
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


def brief(S=None) -> str:
    S = S or build_state()
    T = S["tasks"]
    L = [f"== LAB BRIEF {now()} | session {session_label()} | phase {phase_of(S)} ==",
         f"Tasks: {sum(t['status'] == 'done' for t in T.values())}/{len(T)} done. Ledger: {S['events']} events."]
    prog = [t for t in T.values() if t["status"] in ("in_progress", "review", "blocked")]
    if prog:
        L.append("In flight:")
        L += [f"  {t['id']} [{t['status']}] {t.get('started_by', t.get('owner'))}: {t['title']}" + (f" -- BLOCKED: {t['block_reason'][:100]}" if t["status"] == "blocked" else "") for t in prog]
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
    bad = [f"{c}: {m}" for s, c, m in run_checks(S) if s == "FAIL"]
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
        write_atomic(DOCS / "sessions" / "LATEST.md", f"Latest session: [{last['id']}]({last['id']}.md)\n\n```\n{brief(S)}\n```\n")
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
    add("waive", c_waive, A("--finding", required=True), A("--reason", required=True), actor=True)
    add("note", c_note, A("text"), A("--task"), actor=True)
    add("handover", c_handover, A("--summary"), A("--next"), A("--risks"), A("--file"), actor=True)
    add("question add", c_question, A("text"), A("--blocking"), actor=True)
    add("question answer", c_question, A("id"), A("text"), actor=True)
    add("task list", c_task, A("--phase"), A("--status"), A("--owner"))
    add("task ready", c_task)
    add("task show", c_task, A("id"))
    add("task start", c_task, A("id"), actor=True)
    add("task done", c_task, A("id"), A("--evidence"), A("--commit"), actor=True)
    add("task block", c_task, A("id"), A("--reason", required=True), actor=True)
    add("task reopen", c_task, A("id"), A("--reason", required=True), actor=True)
    add("task add", c_task, A("--id", required=True), A("--title", required=True), A("--phase", required=True), A("--owner", required=True),
        A("--deps"), A("--accept", required=True), A("--review"), A("--gate"), A("--reason", required=True), actor=True)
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
    add("data add", c_data, A("--path", required=True), A("--origin", required=True, choices=["public-real", "derived", "simulated"]), A("--source-url", dest="source_url"),
        A("--license"), A("--parents"), A("--script"), A("--generator"), A("--seed", type=int), A("--note"), actor=True)
    add("data verify", c_data)
    add("freeze add", c_freeze, A("name"), A("--paths", nargs="+", required=True), actor=True)
    add("freeze lift", c_freeze, A("name"), A("--decision", required=True), actor=True)
    add("freeze verify", c_freeze)
    add("claim add", c_claim, A("--id", required=True), A("--run", required=True), A("--key", required=True), A("--text", required=True), actor=True)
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
