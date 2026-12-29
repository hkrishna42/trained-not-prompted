"""Constructed runs for the tests of analysis/ (T3.7b, D-0305): a ledger, the brief's lists and the run folders, in the
harness's and the runner's own formats. Nothing here is a result. Every profit was chosen by hand before the code ran
(docs/review_responses/T3.7b-expected.md, section 7), and every file carries the key `constructed`."""
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

WORLDS = ("S1-100-1", "S2-100-1")
SEEDS = (0, 1, 2, 3)
PPO = tuple(range(100, 110))
BY_SKU = ("naive", "heuristic", "oracle", "oracle-list", "hindsight")
SEALED = "worlds/sealed"  # D-0333
START = ["uv", "run", "--locked", "--no-editable", "python", "-m", "experiments.evaluate"]
CONFIG_SHA, PROMPT_SHA = "c" * 64, "d" * 64
COUNTS = ("demand_units", "sales_units", "lost_units", "sku_days", "stockout_sku_days", "received_units", "spoiled_units",
          "price_change_sku_days", "above_list_sku_days", "median_sku_price_changes_per_week", "peak_stock_value",
          "mean_stock_value", "price_clips", "order_clips", "fallback_days_parse", "fallback_days_refusal",
          "fallback_days_timeout", "fallback_days_transport", "fallback_days_exception", "fallback_sku_fields",
          "notes_truncations", "api_calls", "input_tokens", "output_tokens", "served_model_mismatches", "cost_usd",
          "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty",
          "terminal_adjustment", "purchase_cost")
NULLS = ("held_input_days", "untrained_input_days", "clip_input_days", "clip_input_days_by_field", "order_qmax_setdowns",
         "unstocked_sku_days_by_class", "hindsight_bound", "received_units_by_class", "spoiled_units_by_class", "order_clips_by_class")


PLAIN = {"base_world_id": None, "pricing_regime": "free", "variant": None, "shift_family": None, "shift_level": None}


def profit(arm, i, k=0):
    """Section 7's profits: pair i = 0 to 7 in W8's order, training seed 100 + k. The last four are section 9's. oracle-list has a
    round number, since no expected answer of T3.7b reads it."""
    return {"naive": 100.0, "oracle": 200.0, "oracle-list": 180.0, "hindsight": 240.0, "heuristic": 150.0 - i, "pto": 140.0 - i,
            "ppo": 165.5 + k, "llm-A": 120.0 - i, "llm-A-practice": 130.0 - i, "pac-A": 110.0 - i, "sft-small": 160.0 - i,
            "sft-base": 100.0}[arm]


def place(world, seed):
    return WORLDS.index(world) * len(SEEDS) + seed if world in WORLDS else 0


def sha(data):
    return hashlib.sha256(data).hexdigest()


def path_of(world, family="test"):
    """D-0308, V4: S8's worlds have family test and a folder of their own."""
    return f"{SEALED}/{'constrained' if world.endswith('.constrained') else family}/{world}.json"


def trajectory(value):
    """The trajectory of an episode unless a test gives another one: the nine arrays of 5.1, three days by two SKUs. The profit stands in `sales`."""
    return {name: np.full((3, 2), value if name == "sales" else 5) for name in (
        "action_price", "action_order", "price_index", "price", "order_placed", "sales", "lost", "spoiled", "on_hand_end")}


def bytes_of(world):
    """The sha256 of a world's file. There is no file: the kit writes what the runner would take from it (5.1)."""
    return sha(f"constructed {world}".encode())


FROZEN = {path_of(w): bytes_of(w) for w in WORLDS}  # the files under the test-worlds freeze, and the tree that the harness gives them
TREE = sha("".join(f"{path}\0{digest}\n" for path, digest in sorted(FROZEN.items())).encode())


class Lab:
    """One constructed laboratory: events in order, one minute apart, and the folders of its runs."""

    def __init__(self, root, profit=profit):
        self.root, self.runs, self.ledger = Path(root), Path(root) / "runs", Path(root) / "events.jsonl"
        self.now, self.events, self.profit, self.made = dt.datetime(2027, 3, 1, 8), [], profit, 0
        self.left_out = {}  # episode: the decision that leaves it out
        self.lines, self.moved = {}, {w: dict(PLAIN) for w in (*WORLDS, "S3-100-1")}
        self.config = {"constructed": True, "lists": {}, "decisions": [], "stale": {}, "lost_remote": [],
                       "models": {"llm-A": {"name": "model-a-1", "date": "2027-02-01", "config": CONFIG_SHA,
                                            "prompt": PROMPT_SHA}},
                       "h1": ["llm-A"], "h3": [], "h3_descriptive": False, "held": ["d_L up"], "test_worlds": dict(FROZEN),
                       "declined": {}, "family_reports": {}, "standing": {}, "p_llm": 8}
        self.runs.mkdir(parents=True)
        self.config["sensitivity"] = dict.fromkeys(("H2", "H1"), self.decision("What H2 and H1 can detect is on record (7.8)."))

    def event(self, kind, actor, data):
        self.now += dt.timedelta(minutes=1)
        prev = self.events[-1]["hash"] if self.events else "0" * 64
        e = {"seq": len(self.events) + 1, "ts": f"{self.now:%Y-%m-%dT%H:%M:%SZ}", "actor": actor, "session": "S-0000",
             "type": kind, "data": data, "prev": prev, "constructed": True}
        self.events.append(e | {"hash": sha(json.dumps(e, sort_keys=True).encode()), "mac": ""})
        return self.events[-1]

    # -- the brief's lists -------------------------------------------------------------------------------------------
    def line(self, block, arm, world, seeds, *, campaign, tseed=None, cap=None, family="test", **identity):
        self.moved[world] = PLAIN | identity
        self.lines.setdefault(block, []).append({
            "label": f"{arm}.{world}.{seeds[0]}.{tseed}", "arm": arm, "campaign": campaign, "constructed": True,
            "cmd": self.command(arm, [path_of(world, family)], seeds, campaign, tseed, cap),
            "episodes": [{"world_file": path_of(world, family), "world_id": world, "eval_seed": s, "train_seed": tseed,
                          **self.moved[world]} for s in seeds]})

    def write_list(self, block, name=None):
        """The block's list as it stands, on file and named by a decision."""
        text = "".join(json.dumps(x) + "\n" for x in self.lines[block]).encode()
        file = self.root / (name or f"block{block}.jsonl")
        file.write_bytes(text)
        self.config["lists"].setdefault(str(block), []).append(str(file))
        self.decision(f"The list of block {block} has the sha256 {sha(text)}.")
        return sha(text)

    @staticmethod
    def command(arm, paths, seeds, campaign, tseed=None, cap=None):
        return [*START, "--arm", arm, "--world", *paths, "--seeds", *map(str, seeds), "--campaign", campaign,
                *([] if tseed is None else ["--train-seed", str(tseed)]), *([] if cap is None else ["--cap-usd", str(cap)])]

    # -- events ------------------------------------------------------------------------------------------------------
    def decision(self, choice, title="constructed"):
        n = sum(e["type"] == "decision" for e in self.events) + 1
        self.event("decision", "lead", {"id": f"D-{n:04d}", "title": title, "choice": choice[:400], "file": "none", "sha": "",
                                        "task": None, "needs_hari": True, "irreversible": False, "supersedes": None})
        return f"D-{n:04d}"

    def cut(self, *ran):
        """10.9: one decision for all family-directions that did not run."""
        d = self.decision("The other family-directions are cut (10.9).")
        planned = [f"{f} {way}" for f in ("s_b", "s_D", "d_L", "f_S", "s_c") for way in ("down", "up") if (f, way) != ("d_L", "down")]
        self.config["cut"] = {x: d for x in planned if x not in ran}

    def note(self, text, actor="run-operator", **more):
        return self.event("note", actor, {"text": text, "task": "T3.7", **more})

    def decline(self, block, actor="hari", **more):
        """10.3: Hari does not raise the cap, in a signed note that names the block."""
        text = more.pop("text", f"The cap is not raised for block {block}.")
        self.config["declined"][str(block)] = self.note(text, actor, **{"signer": "constructed", **more})["seq"]

    def retry(self, run, kind="RETRY 10.4", plays="all", cause="machine-lost", files="ledger", actor="run-operator", arm=None,
              **more):
        extra = "".join(f" | {k}={v}" for k, v in more.items())
        return self.note(f"{kind} | arm={arm or run['arm']} | failed={run['run_id']} | plays={plays} | cause={cause} | "
                         f"shown=log | files={files}{extra}\nIn words: constructed.", actor)

    def ask(self, answered=True):
        n = sum(e["type"] == "question" for e in self.events) + 1
        self.event("question", "run-operator", {"id": f"Q-{n:03d}", "text": "May the cap be raised?", "blocking": ""})
        if answered:
            self.event("answer", "hari", {"id": f"Q-{n:03d}", "text": "yes"})
        return f"Q-{n:03d}"

    def leave_out(self, episode):
        """10.4: the decision on the second failure of an episode, which leaves it missing. Its ID, for the note on the run and the closing note."""
        self.left_out[episode] = d = self.decision(f"The cause of the second failure of {episode}, which is not played again (10.4).")
        self.config["decisions"].append({"id": d, "stop": "10.4", "runs": [], "episode": episode, "outcome": "the episode is missing", "known": False})
        return d

    def reviewed(self, decision):
        """10.6: the review of a repair's decision, which has to be on file before the first new run. Its decision, for `stale`."""
        if decision not in self.config.setdefault("reviewed", {}):
            self.config["reviewed"][decision] = self.note("The repair is right. Constructed.", "prof-stats")["seq"]
        return decision

    def close(self, block, excused="none",actor="integrity-auditor", listed=None, after=None, read=False):
        """read: whether the decision in `after` says that a score or a profit of the block had been read. An episode that leave_out() left out gets its decision
        if `excused` names none, as 10.3 asks."""
        if after:
            self.config.setdefault("corrected", {})[after] = read
        excused = ",".join(item + (f"+{self.left_out[name]}" if (name := item.rpartition(":")[0]) in self.left_out and "+" not in item else "")
                           for item in excused.split(","))
        listed = listed or sha(Path(self.config["lists"][str(block)][-1]).read_bytes())
        return self.note(f"CLOSED {block} | list={listed} | excused={excused}{f' | after={after}' if after else ''}\nIn words: constructed.", actor)

    # -- runs --------------------------------------------------------------------------------------------------------
    def record(self, arm, world, seed, tseed, run_id, campaign, declared, family):
        k = 0 if tseed is None else tseed - 100
        value = self.profit(arm, place(self.moved[world]["base_world_id"] or world, seed), k)
        return {"arm": arm, "run_id": run_id, "campaign": campaign, "world_id": world, "declared_worlds": declared,
                "world_family": family, "eval_seed": seed, "train_seed": tseed, "privileged": arm in ("oracle", "oracle-list", "hindsight"),
                "world_sha256": bytes_of(world),
                "days_run": 180, "profit": value, "profit_before_tail": value, "revenue": value, **dict.fromkeys(COUNTS, 0), **dict.fromkeys(NULLS),
                **self.moved[world], "constructed": True,
                **({"hindsight_bound": value + 10} if arm == "hindsight" else {})}

    def run(self, arm, world=WORLDS[0], seeds=SEEDS, *, campaign="tier1-v1", declared="test", family="test", tseed=None,
            fails_in=None, how="lost", ended=True, folder=True, written=True, cap=None, path=None, change=None,
            freezes=None, imported=False, kind="official", cmd=None, config_sha=None, live=True, label=None, says=None, days=None, leaves=None, gone=()):
        """One run in the harness's format. fails_in is the place in its order of the episode that was lost. `says` changes result.json.
        `days` gives an episode's trajectory, days by SKUs, from its record. `leaves` puts further files into the folder, and those named in `gone` are
        removed once the ledger has their hashes."""
        self.now += dt.timedelta(minutes=1)
        self.made += 1
        rid = f"R-{self.now:%Y%m%d-%H%M%S}-{self.made:06x}"
        model = arm.startswith(("llm-", "sft-"))
        cap = 5.0 if cap is None and model else cap
        start = {"run_id": rid, "arm": label or arm, "kind": kind, "worlds": declared, "seed": None, "task": "T3.7",
                 "campaign": campaign, "config": f"configs/{arm}.json", "config_sha": config_sha or CONFIG_SHA, "commit": "0" * 40,
                 "dirty": False, "cmd": cmd or self.command(arm, [path or path_of(world, family)], seeds, campaign, tseed, cap),
                 "inputs": [], "mock": False, "freezes": freezes if freezes is not None else {f"arm:{arm}": f"tree-{arm}",
                 "test-worlds": TREE}, "decision": None, "host": "constructed", "python": "3.12.13", "remote": imported}
        if not imported:
            self.event("run_start", "run-operator", start)
        played = seeds if fails_in is None else seeds[:fails_in]
        records = [self.record(arm, world, s, tseed, rid, campaign, declared, family) for s in played]
        skus = [{k: r[k] for k in ("arm", "run_id", "campaign", "world_id", "declared_worlds", "world_family", "base_world_id",
                                   "shift_family", "shift_level", "variant", "eval_seed", "train_seed", "world_sha256", "privileged")}
                | {"profit_by_sku": [r["profit"] / 2] * 2, "constructed": True,
                   "static_profit": [[None, None, *range(9)]] * 2 if arm == "naive" else None, "reference_report": {
                    "bound": r["profit"] + 10, "skus": [{"bound": r["profit"] / 2 + 5, "status": 0} for _ in range(2)]}
                   if arm == "hindsight" else None} for r in records]
        if change:
            change(records, skus)
        d = self.runs / rid
        if folder:
            (d / "trajectories").mkdir(parents=True)
            if written:
                (d / "episodes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
                if arm in BY_SKU:
                    (d / "by_sku.jsonl").write_text("".join(json.dumps(r) + "\n" for r in skus))
            for r in records if written else []:
                np.savez_compressed(d / "trajectories" / f"{world}__seed{r['eval_seed']}.npz", **(days(r) if days else trajectory(r["profit"])))
            answer = {"constructed": True, "metrics": {"episodes": len(records)}} if fails_in is None else {"constructed": True}
            if model:
                answer |= {"llm_config": {}, "prompt_file_sha256": PROMPT_SHA, "llm": {"mock": not live, "budget_stop": how == "budget"},
                           "playing": None if fails_in is None else {"world": path_of(world), "seed": seeds[fails_in]}}
                answer |= {"infrastructure_failure": {"cause": "provider outage"}} if how == "outage" and fails_in is not None else {}
            if says:
                says(answer)
            if fails_in is None or model:
                (d / "result.json").write_text(json.dumps(answer))
            if leaves:
                leaves(d)
        end ={"run_id": rid, "exit": 0 if fails_in is None else 1, "seconds": 30.0, "metrics": None, "api_calls": None,
               "cost_usd": None, "files": {f.relative_to(d).as_posix(): {"sha": sha(f.read_bytes()), "bytes": f.stat().st_size}
                                           for f in sorted(d.rglob("*")) if f.is_file()} if folder else {}}
        for name in gone:
            (d / name).unlink()
        if imported:
            return start | {"start": start, "end": end}
        if ended:
            self.event("run_end", "run-operator", end)
        return start

    def file_import(self, run):
        self.event("run_start", "run-operator", run["start"] | {"imported": True})
        self.event("run_end", "run-operator", run["end"] | {"imported": True})

    # -- what the analysis is given ----------------------------------------------------------------------------------
    def save(self):
        self.ledger.write_text("".join(json.dumps(e) + "\n" for e in self.events))
        return self.config


def lists(lab, arms=("naive", "oracle", "hindsight", "heuristic", "pto"), ppo=PPO, write=True):
    """Block 1 (one run for each world, and training seed), block 2 (pac-A, never played here) and block 3 (one episode each)."""
    for w in WORLDS:
        for arm in arms:
            lab.line(1, arm, w, SEEDS, campaign="tier1-v1")
        for k in ppo:
            lab.line(1, "ppo", w, SEEDS, campaign="tier1-v1", tseed=k)
        for s in SEEDS:
            lab.line(2, "pac-A", w, (s,), campaign="tier1-v1")
            lab.line(3, "llm-A", w, (s,), campaign="llm-v1", cap=5.0)
    if write:
        lab.config["cost_decision"] = lab.decision("The models and the comparisons that stay (T4.3).")
        for block in (1, 2, 3):
            lab.write_list(block)


def base(root, *, swap=None, later=None, excused=None, close=(1, 3), profit=profit, before=None, listed=lists):
    """Section 7's base campaign. `swap` maps a run, (arm or training seed, world) or ("llm-A", world, seed), to what is
    played in its place, or to None if nothing is; `later` comes before the closing notes."""
    lab, swap = Lab(root, profit), swap or {}

    def play(key, run):
        (swap[key] or (lambda lab: None))(lab) if key in swap else run()

    if before:
        before(lab)
    listed(lab)
    lab.event("gate_pass", "lead", {"id": "G2"})
    lab.event("freeze", "lead", {"name": "test-worlds", "paths": [SEALED], "tree": TREE, "files": len(FROZEN), "version": 1})
    for w in WORLDS:
        for arm in ("naive", "oracle", "hindsight", "heuristic", "pto"):
            play((arm, w), lambda arm=arm, w=w: lab.run(arm, w))
        for k in PPO:
            play((k, w), lambda k=k, w=w: lab.run("ppo", w, tseed=k))
    for w in WORLDS:
        for s in SEEDS:
            play(("llm-A", w, s), lambda w=w, s=s: lab.run("llm-A", w, (s,), campaign="llm-v1"))
    if later:
        later(lab)
    for block in close:
        lab.close(block, (excused or {}).get(block, "none"))
    return lab
