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
RO = r"(\./h\b|python3? tools/harness\.py\b|git (log|show|diff|status|blame|ls-files|rev-parse|cat-file|tag -l|branch( -a| -v)?$|describe)\b|ls\b|cat\b|head\b|tail\b|wc\b|grep\b|rg\b|find\b|jq\b|sort\b|uniq\b|cut\b|sed -n\b|awk\b|diff\b|sha256sum\b|python3? -m pytest\b|pytest\b|uv run( --(locked|frozen|no-editable|no-sync))* pytest\b|make (check|test[\w-]*)\b|echo\b|true\b|cd\b|pwd\b|nl\b|tr\b|column\b|stat\b|du\b|file\b|tree\b|test\b|\[)"
WRITEY = r"(^|[\s;&|(])(rm|mv|cp|tee|truncate|dd|chmod|chown|ln|touch|install|rsync|scp|shred|unlink)\b|sed\s+(-\w*\s+)*-\w*i|perl\s+-\w*i|>>?|<<|python3?\s+-c|git\s+(checkout|restore|rm|clean|stash|apply|mv)\b"
# what a board member may run in a copy of its own (Q-030): Python, pytest and uv, on the copy's files and with the copy's environment
COPY_RUN = (r"(?!.* --(project|directory|active)\b)((?!UV_|GIT_|HARNESS_|VIRTUAL_ENV)\w+=\S* +)*(nice( -n \d+)? +)?(uv (sync|venv)\b"
            r"|(uv run( +-\S+)* +)?([^\s=]*/)?(python3?(\.\d+)?|pytest)(?=\s|$)(?!( +-\S+)* +(/|~|\S*\.\.)))")
# uv as the program of a command, and what may be asked of it in the main checkout, whose environment everybody uses (D-0147). Here and
# below 99 words are more than anybody types; without an end to the count a long made-up command takes longer than the hook has
UV = r"(?:^|\s--\s+)(?:[({!]\s*|(?:\w+=\S*|-\S+|\d[^\s=]*|env|nice|nohup|time|g?timeout|exec|caffeinate|xargs|if|then|do|else)\s+){0,99}(?:\S*/)?uv(?:\s+-\S+){0,99}(?:\s+(.*)|$)"
UV_SAFE = r"(lock|tree|export|build|cache|help|python (find|list|dir))\b"
OWN_LOG = r"\b(core\.logallrefupdates|gc\.(\S{0,99}\.)?reflogexpire(unreachable)?)"  # the settings of git's own log, which C16 reads


def block(msg):
    print(f"BLOCKED by the lab harness: {msg}", file=sys.stderr)
    sys.exit(2)


def checkout_root(p: Path):
    for d in [p] + list(p.parents):
        if os.path.exists(d / ".git"):  # False, too, where nobody may look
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
              "./h decision add ... then ./h freeze lift <name> --decision D-xxxx (lead only). Every run that rests on it must then be made again.")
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


def placed(cmd: str, cwd):
    """Each command in cmd with the folder that it runs in: cwd, or where a cd before it led, or None if the text does not say."""
    def plain(m):
        t = m.group()
        if t[0] in "'\"":  # a quoted path is still a path
            return t[1:-1] if re.fullmatch(r"[\w./~+:@%=,-]+", t[1:-1]) else " Q "
        return t if t[0] == "\\" and t[1] != "\n" else m.group(1) or " "  # a comment goes, and so does the break in a line that goes on
    text = re.sub(r"(^|\s)#.*|'[^']*'|\"(?:\\[\s\S]|[^\"\\])*\"|\\[\s\S]", plain, cmd)
    parts = re.split(r"(&&|\|\||;|\||\n|(?<![>&])&(?![>&]))", text)
    folder, before = os.path.realpath(cwd), ""
    for seg, after in zip(parts[::2], parts[1::2] + [""]):
        seg = seg.strip()
        if seg:
            yield seg, folder
        cd = re.match(r"cd\b\s*(.*)", seg)
        if cd:
            to = os.path.expanduser(cd.group(1))
            folder = os.path.realpath(os.path.join(folder or "/", to)) if folder or os.path.isabs(to) else None
            if not re.fullmatch(r"[\w./+:@%=,-]+", to) or to == "-" or not os.access(f"{folder}/.", os.X_OK) or "|" in (before, after) or after == "&":
                folder = None  # a variable, a cd that fails, or one that happens in a process of its own
        before = after


def own_copy(path: str, agent: str) -> bool:
    """True for a folder with agent's name in the session's scratch directory, and what is in it, outside every checkout."""
    p = os.path.realpath(path)
    return bool(re.search(r"/claude-\d+/(.+/)?scratchpad/" + re.escape(agent) + r"[^/]*(/|$)", p)) and checkout_root(Path(p)) is None


def names_checkout(raw: str, folder: str) -> str:
    """The first path in raw, quoted or not, that lies in a checkout of git for a command that runs in folder; '' if there is none."""
    for path in re.findall(r"(?<![\w.~+@%-])[\w.~+@%-]*/[\w./+@%-]*", os.path.expandvars(raw)):
        if checkout_root(Path(os.path.realpath(os.path.join(folder, os.path.expanduser(path))))):
            return path
    return ""


def on_own_copy(seg: str, folder, agent: str) -> bool:
    """Q-030: board members copy tracked files into a scratch folder of their own and run them there, never in a checkout."""
    made = re.fullmatch(r"(?:mkdir -p|tar -x -C) (\S+)", seg)
    return bool(made and own_copy(made.group(1), agent) or re.fullmatch(r"git archive( [\w.][\w./*^~-]*)+", seg)
                or folder and own_copy(folder, agent) and re.match(COPY_RUN, seg))


def guard_bash(inp, agent, pol, cwd, lab):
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
    if re.search(r"\bgit\s+(push\s+(.*\s)?(--force\S*|-f)\b|reset\s+--hard|rebase\b|commit\s+(.*\s)?--amend|filter-branch|filter-repo|gc\s+--prune)"
                 r"|\bgit\s+(-\S+\s+([^-\s]\S*\s+)?){0,99}(update-ref|reflog\s+(expire|delete|drop))\b", bare):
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
    for seg, folder in placed(cmd, cwd):
        low = seg.lower()
        if re.search(OWN_LOG, low) and re.search(r"\bgit[\s_]", low) and not re.search(r"\bconfig\s+((--)?get\s+)?" + OWN_LOG + r"(\s+\d?>\S*)*$", low):
            block("core.logAllRefUpdates and gc.reflogExpire stay as they are: they say how long git keeps a log of its own, which shows when the history was rewritten (C16).")
        uv = re.search(UV, seg)
        runs = re.search(r"(^|[\s/])uv\s+(-\S+\s+([^-\s]\S*\s+)?){0,99}(run|sync)\b((\s+-\S+)*)", seg)
        bad = "--no-editable" not in runs.group(5) and not re.search(r"\bUV_NO_EDITABLE=1\b", bare) if runs else uv and uv.group(1) and not re.match(UV_SAFE, uv.group(1))
        if bad and folder and checkout_root(Path(folder)) == Path(os.path.realpath(lab)):
            block("in the main checkout uv may do nothing that changes the environment, because everybody uses it (D-0147). Allowed are uv run and "
                  "uv sync with --no-editable directly behind them (without it uv puts an editable install in place of the built one), and uv lock, "
                  "tree, export, build, cache, help and python find. Try a package in a worktree; to add one, change pyproject.toml, run uv lock and "
                  "then uv sync --locked --no-editable.")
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
        for seg, folder in placed(cmd, cwd):
            if not (re.match(RO, seg) or on_own_copy(seg, folder, expected)) or re.search(r"-delete\b|-exec\b|(?<![<\d&])>>?(?!\s*/dev/null)(?!&)", seg):
                block(f"board members read, question and verify; they do not change files. '{seg[:60]}' is not on the read-only list. "
                      "Put what you need changed in your review findings. To run code, make a copy in your scratch directory: "
                      f"mkdir -p <scratchpad>/{expected}-<task> && git archive HEAD <paths> | tar -x -C <that folder>. "
                      "Then, in a second command: cd <that folder> && uv run --locked --no-editable pytest ... (or python in place of pytest).")
            path = names_checkout(raw, folder) if folder and own_copy(folder, expected) and re.match(COPY_RUN, seg) else ""
            if path:
                block(f"a command that runs something in your copy may not name a path in the lab, and '{path[:80]}' is one. Read lab files in a command "
                      "of their own. If your program needs one, copy it first: git archive HEAD <path> | tar -x -C <your folder>.")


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
    text, tool = sys.stdin.read(), ""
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
            guard_bash(inp, agent, pol, cwd, main_root(root))
        elif tool in ("Read", "Grep", "Glob"):
            guard_read(inp, agent, pol)
    except SystemExit:
        raise
    except Exception as ex:  # fail closed: on every command, and on another call when a protected area is plausibly involved
        if tool == "Bash" or re.search(r"results/|harness/ledger|paper/generated|data/raw|\.claude/|tools/h", text):
            block(f"guard error ({ex!r}), so nobody has judged this call. Put it in other words, and tell Hari.")
        print(f"lab guard warning: {ex!r}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
