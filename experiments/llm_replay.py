"""Rebuilds every prompt in the call log of a language-model arm's run and compares its hash with the logged one
(T4.2a; for T4.9's audit). It calls no model.

    ./h run exec --actor ACTOR --arm smoke --kind analysis --inputs R-...[,R-...] --task TASK -- \\
        uv run --locked --no-editable python -m experiments.llm_replay [--world W.json ...]

For each input run it reads llm_calls.jsonl, result.json's llm_config and episodes.jsonl from the run's folder. It
builds each episode's simulator again and puts each message together itself, not through the arm: the recorded prompt
text and the installed wrapper's rules, the rendered observation, and the notes that the logged replies left. The
replies step the simulator. --world names the runs' world files; without it the world is world.json in the run's
folder. Finished and stopped runs both work.

result.json: metrics with log_lines, prompts_equal, lines_lost (the attempts that the run's result.json counts, its
api_calls, less those in the log), episodes (finished ones) and episodes_with_days_missing (a finished episode with a day
that has no final line in the log), and per run the first lines that differ. It fails unless, in every input run, there
is a line, every line's hash is equal, no line is lost and no day is missing. A run killed during a request fails by one
line: the client books the attempt before it sends it, and logs it after.

Limits: a later change to storegym's rules text or rendering makes old runs differ. The seal serves test and shift
worlds to runs of kind official only (env_spec 14.7), so an analysis run cannot replay those.
"""
import argparse
import json
import os
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

import storegym
from experiments.arms.llm import kept, parse
from experiments.llm_client import prompt_sha256
from storegym.text import RULES, render


def prompts(config, world, seed, lines):
    """Each line of one episode's call log with the messages it must have sent (protocol 9.2, 9.3)."""
    env = storegym.StoreEnv(world=world)
    (obs, _), notes = env.reset(seed=seed), ""
    for c in lines:
        yield c, [{"role": "system", "content": config["prompt_text"] + "\n" + RULES},
                  {"role": "user", "content": render(obs, config["event_names"]) + "\nYour notes:\n" + notes}]
        if c["counted_as"]:                                      # the day's last attempt
            action, report = parse(c["reply"] if c["counted_as"] == "ok" else None, obs, env.action_space)
            if report["parsed"]:
                notes = kept(report["notes"])
            obs, *_ = env.step(action)


def replay(folder, world_files):
    lines, episodes = ([json.loads(x) for x in (folder / f).read_text().splitlines()] for f in ("llm_calls.jsonl", "episodes.jsonl"))
    result = json.loads((folder / "result.json").read_text())
    worlds = {w["world_id"]: w for w in (json.loads(f.read_text()) for f in world_files or [folder / "world.json"])}
    days, differ = Counter(), []
    for (world_id, seed), its in groupby(lines, lambda c: (c["context"]["world_id"], c["context"]["seed"])):
        for c, messages in prompts(result["llm_config"], worlds[world_id], seed, its):
            days[world_id, seed] += c["counted_as"] is not None
            if prompt_sha256(messages) != c["prompt_sha256"]:
                differ.append({"world_id": world_id, "seed": seed, "day": c["context"]["day"], "attempt": c["attempt"]})
    return {"log_lines": len(lines), "prompts_equal": len(lines) - len(differ),
            "lines_lost": result["api_calls"] - sum(c["event"] != "budget_stop" for c in lines), "episodes": len(episodes),
            "episodes_with_days_missing": sum(days[e["world_id"], e["eval_seed"]] != e["days_run"] for e in episodes)}, differ[:5]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--world", nargs="+", type=Path, default=[])
    a = p.parse_args(argv)
    run_dir = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))
    inputs = [x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x] or sys.exit("--inputs names no run")
    runs = {rid: replay(run_dir.parent / rid, a.world) for rid in inputs}
    total = {k: sum(m[k] for m, _ in runs.values()) for k in next(iter(runs.values()))[0]}
    out = {"metrics": total, "runs": {rid: m | {"first_differences": d} for rid, (m, d) in runs.items()}}
    (run_dir / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    bad = [rid for rid, (m, _) in runs.items()
           if m["lines_lost"] or m["episodes_with_days_missing"] or not 0 < m["prompts_equal"] == m["log_lines"]]
    if bad:
        sys.exit(f"{', '.join(bad)}: the folder does not give every prompt that was sent")


if __name__ == "__main__":
    main()
