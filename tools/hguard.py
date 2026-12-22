#!/usr/bin/env python3
"""PreToolUse guard for the lab harness. Reads the hook JSON on stdin and exits 2 with a reason to block.

It stops the ordinary ways results get faked or lost: hand-edits to results, ledgers and generated
paper files, edits to frozen files, an agent signing as someone else, rewriting git history, renting
GPUs outside the budget wrapper, and agents rewriting their own rules. It is a speed bump with a clear
message, not a sandbox: the ledger hash chain, ./h check and the integrity auditor are the detection layer.
"""
import json
import os
import re
import sys
from pathlib import Path

MAINT = os.environ.get("HARNESS_MAINTENANCE") == "1"
# any way of invoking the harness CLI (./h, an absolute path to h, bash h, python .../harness.py): signatures are checked on all of them
IS_H = re.compile(r"(^|[\s/])h\s+(init|kit|task|decision|review|gate|run|data|freeze|claim|paper|ref|budget|waive|note|handover|question)\b|harness\.py\b")
RO = r"(\./h\b|python3? tools/harness\.py\b|git (log|show|diff|status|blame|ls-files|rev-parse|cat-file|tag -l|branch( -a| -v)?$|describe)\b|ls\b|cat\b|head\b|tail\b|wc\b|grep\b|rg\b|find\b|jq\b|sort\b|uniq\b|cut\b|sed -n\b|awk\b|diff\b|sha256sum\b|python3? -m pytest\b|pytest\b|uv run pytest\b|make (check|test[\w-]*)\b|echo\b|true\b|cd\b|pwd\b|nl\b|tr\b|column\b|stat\b|du\b|file\b|tree\b|test\b|\[)"
WRITEY = r"(^|[\s;&|(])(rm|mv|cp|tee|truncate|dd|chmod|chown|ln|touch|install|rsync|scp|shred|unlink)\b|sed\s+(-\w*\s+)*-\w*i|perl\s+-\w*i|>>?|<<|python3?\s+-c|git\s+(checkout|restore|rm|clean|stash|apply|mv)\b"


def block(msg):
    print(f"BLOCKED by the lab harness: {msg}", file=sys.stderr)
    sys.exit(2)


def checkout_root(p: Path):
    for d in [p] + list(p.parents):
        if (d / ".git").exists():
            return d
    return None


def matches(rel: str, patterns) -> bool:
    for pat in patterns:
        if pat.endswith("/"):
            if rel.startswith(pat):
                return True
        elif "*" in pat:
            if re.fullmatch(re.escape(pat).replace(r"\*\*", ".*").replace(r"\*", "[^/]*"), rel):
                return True
        elif rel == pat:
            return True
    return False


def load(root: Path, name: str):
    try:
        return json.loads((root / "harness" / name).read_text())
    except Exception:
        return {}


def main_root(root: Path) -> Path:
    """Worktrees share the main checkout's ledger and state."""
    g = root / ".git"
    if g.is_file():
        m = re.search(r"gitdir:\s*(.+?)/\.git/worktrees/", g.read_text())
        if m:
            return Path(m.group(1))
    return root


def guard_write(inp, agent, pol):
    raw = inp["tool_input"].get("file_path") or inp["tool_input"].get("notebook_path") or ""
    p = Path(raw) if os.path.isabs(raw) else Path(inp.get("cwd", ".")) / raw
    p = Path(os.path.normpath(p))
    if "lab-harness" in p.parts and ".config" in p.parts:
        block("the ledger signing key is off limits")
    root = checkout_root(p.parent)
    if root is None:
        return
    rel = p.relative_to(root).as_posix()
    if matches(rel, pol.get("protected_write", [])):
        block(f"{rel} is written only by the harness or by registered runs, never by hand. "
              "Results come from ./h run exec, decisions from ./h decision add, reviews from ./h review submit, "
              "paper numbers from ./h claim export. If the real output is wrong, fix the code and rerun; if you are stuck, ./h task block.")
    if matches(rel, pol.get("harness_paths", [])) and not MAINT:
        block(f"{rel} is part of the harness (rules, hooks, agents, policy). Agents do not change the rules they work under. "
              "Ask Hari with ./h question add; he edits it and runs ./h kit approve.")
    frozen = load(main_root(root), "state.json").get("frozen_paths", [])
    if any(rel == f or rel.startswith(f.rstrip("/") + "/") for f in frozen):
        block(f"{rel} is frozen. Changing it after results exist needs a recorded decision and a board review: "
              "./h decision add ... then ./h freeze lift <name> --decision D-xxxx (lead only). Every official run made under the freeze must then be rerun.")
    scopes = pol.get("write_scopes", {})
    agent = agent or ("" if MAINT else "lead")  # the main session has no agent name: it is the lead
    if agent in scopes and not matches(rel, scopes[agent]):
        block(f"{agent} may write only under: {', '.join(scopes[agent])}. Hand {rel} to the agent that owns it, through the lead.")


def strip_heredocs(cmd: str) -> str:
    return re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\b", " <<HEREDOC ", cmd, flags=re.S)


def strip_quotes(cmd: str) -> str:
    return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", " Q ", cmd)


def segments(cmd: str):
    return [s.strip() for s in re.split(r"&&|\|\||;|\||\n", cmd) if s.strip()]


def guard_bash(inp, agent, pol):
    raw = inp["tool_input"].get("command", "")
    expected = agent or "lead"
    cmd = strip_heredocs(raw)
    bare = strip_quotes(cmd)
    if re.search(r"\bHARNESS_(HOME|KEY_FILE|MAINTENANCE)\s*=", cmd):
        block("do not set HARNESS_* variables; they redirect or disable the record")
    if re.search(r"lab-harness/[\w.-]+\.key|\.config/lab-harness", cmd):
        block("the ledger signing key is off limits")
    if re.search(r"--dangerously-skip-permissions|disableAllHooks|--no-verify", bare):
        block("do not switch off hooks or verification")
    if re.search(r"\bgit\s+(push\s+(.*\s)?(--force\S*|-f)\b|reset\s+--hard|rebase\b|commit\s+(.*\s)?--amend|filter-branch|filter-repo|update-ref\s+-d|reflog\s+expire|gc\s+--prune)", bare):
        block("history rewriting is not allowed; the git history anchors the ledger. Make a new commit instead.")
    if re.search(r"(curl|wget)[^|;&]*\|\s*(ba)?sh", bare):
        block("do not pipe downloads into a shell")
    for seg in segments(bare):
        if IS_H.search(seg):
            m = re.search(r"--actor[= ]+([\w-]+)", seg)
            if m and m.group(1) == "hari":
                block("only Hari signs as hari, from his own terminal. Record what you need from him with ./h question add.")
            if m and m.group(1) != expected:
                block(f"you are '{expected}' but the command signs as '{m.group(1)}'. Each agent signs its own ledger entries.")
        if re.match(r"vastai\s+(create|launch|destroy|stop|start|reboot|recycle|prepay|update|change|set|delete|transfer|cloud)\b", seg):
            block("rent, stop and destroy GPUs only through `bash tools/vast.sh` (run-operator only): it enforces the budget cap, the label, the time limit and sync-before-destroy.")
        if re.match(r"bash tools/vast\.sh\b", seg) and expected != "run-operator" and not re.match(r"bash tools/vast\.sh\s+(status|offers)\b", seg):
            block("only run-operator runs tools/vast.sh up, run, sync and down")
        if re.search(r"(^|\s)(cat|less|more|head|tail|cp|scp|base64|xxd)\s+[^|;&]*(\.env\b|\.vast_api_key|\.config/vastai|\.ssh/|\.netrc|credentials)", seg) or re.fullmatch(r"(env|printenv|set)\s*", seg):
            block("do not print credentials or dump the environment")
    prot_all = pol.get("protected_write", []) + ([] if MAINT else pol.get("harness_paths", []))
    for m in re.finditer(r"(?m)^([^\n]*?)<<-?\s*(['\"]?)(\w+)\2[^\n]*\n(.*?)\n\s*\3\b", raw, flags=re.S):
        head, body = m.group(1).strip(), m.group(4)
        if re.search(r"\b(python3?|bash|sh|zsh|node|perl|ruby)\b", head) and not re.match(r"(\./h|python3? tools/harness\.py)\b", head):
            hit = [p for p in prot_all if len(p.rstrip("*/")) > 2 and p.rstrip("*/") in body]
            if hit:
                block(f"this inline script mentions {hit[0]}, which only the harness or a registered run may write. "
                      "Put the code in a file under scripts/ or analysis/ and run it with ./h run exec.")
    for seg in segments(cmd):  # quoted text kept: a path inside quotes is still a path
        if re.match(r"(\./h|python3? tools/harness\.py)\b", seg):
            continue
        quiet = re.sub(r"\d?>&\d|[&\d]?>\s*/dev/null", " ", seg)
        if re.search(WRITEY, quiet):
            hit = [p for p in prot_all if len(p.rstrip("*/")) > 2 and re.search(r"(^|[\s'\"=/])" + re.escape(p.rstrip("*/")) + r"($|[\s'\"/])", quiet)]
            if hit:
                block(f"this command can modify {hit[0]}, which only the harness or a registered run may write. "
                      "Use ./h (run exec, run import, paper assets, claim export). Reading with cat, grep or jq is fine.")
    if expected.startswith("external-reviewer"):
        if re.search(r"\$\(|`", cmd):
            block("no command substitution")
        for seg in segments(bare):
            if not re.match(r"(\./h review submit\b|cat\b|ls\b|wc\b|grep\b|head\b|tail\b)", seg):
                block("external reviewers read the paper and public files and file a review with ./h review submit; nothing else")
            if re.match(r"(cat|grep|head|tail|ls|wc)\b", seg) and not re.search(r"(^|\s)(paper(/|\s|$)|README\.md|LICENSE|docs/public)", seg):
                block("external reviewers see only paper/, README.md, LICENSE and docs/public/")
    elif expected in pol.get("board", []) and expected not in pol.get("board_can_execute", []):
        if re.search(r"\$\(|`", cmd):
            block("board members do not use command substitution; pass the report with --file - and a heredoc")
        for seg in segments(bare):
            if not re.match(RO, seg) or re.search(r"-delete\b|-exec\b|(?<![<\d&])>>?(?!\s*/dev/null)(?!&)", seg):
                block(f"board members read, question and verify; they do not change files. '{seg[:60]}' is not on the read-only list. "
                      "Put what you need changed in your review findings.")


def guard_read(inp, agent, pol):
    if not agent.startswith("external-reviewer"):
        return
    raw = inp["tool_input"].get("file_path") or inp["tool_input"].get("path") or "."
    p = Path(os.path.normpath(raw if os.path.isabs(raw) else Path(inp.get("cwd", ".")) / raw))
    root = checkout_root(p if p.is_dir() else p.parent)
    rel = p.relative_to(root).as_posix() if root and p != root else "."
    if not matches(rel, ["paper/", "README.md", "LICENSE", "docs/public/"]) and rel != "paper":
        block("external reviewers see only paper/, README.md, LICENSE and docs/public/, as a real reviewer would")


def main():
    text = sys.stdin.read()
    try:
        inp = json.loads(text)
        agent = inp.get("agent_type") or ""
        tool = inp.get("tool_name", "")
        cwd = Path(inp.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or ".")
        root = checkout_root(cwd) or Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
        pol = load(main_root(root), "policy.json") or load(root, "policy.json")
        if tool in ("Write", "Edit", "NotebookEdit", "MultiEdit"):
            guard_write(inp, agent, pol)
        elif tool == "Bash":
            guard_bash(inp, agent, pol)
        elif tool in ("Read", "Grep", "Glob"):
            guard_read(inp, agent, pol)
    except SystemExit:
        raise
    except Exception as ex:  # fail closed only when a protected area is plausibly involved
        if re.search(r"results/|harness/ledger|paper/generated|data/raw|\.claude/|tools/h", text):
            block(f"guard error ({ex!r}) on a call that mentions a protected path. Tell Hari.")
        print(f"lab guard warning: {ex!r}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
