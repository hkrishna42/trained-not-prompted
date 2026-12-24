"""The episode runner (T2.8; protocol 4.7 and 5.1, env_spec 14.3 to 14.5).

    python -m experiments.evaluate --arm ARM --world W.json [W.json ...] --seeds S [S ...] [--campaign NAME]

Run from the repository root under ./h run exec, which sets HARNESS_RUN_KIND, HARNESS_WORLDS,
HARNESS_RUN_DIR and HARNESS_RUN_ID. For each world in turn and each seed in the order given, it starts a
new operating-system process (protocol 4.7). That process imports storegym (whose seal reads the run's
declaration at import, env_spec 14.7), builds the simulator, loads the arm's file after the static check
(env_spec 14.5), gives the arm an arm view, plays the episode and prints the episode's summary. Its
working directory and TMPDIR are a temporary directory deleted when the episode ends, it gets no
HARNESS_RUN_DIR, and it writes no bytecode, so nothing passes from one episode to the next.

Design: D-0164; readings of protocol 5.1: D-0165. An arm is experiments/arms/<arm>.py with
make(observation_space, action_space, seed) -> act(obs) -> action. Only oracle, oracle-list and hindsight receive a fourth argument, `privileged`, a handle on the
simulator's channel of the kind env_spec 14.5 gives them. A ppo or ppo-ref arm also exposes
features(obs), attempt 0's fixed feature map (raw network inputs, before any normaliser), and
input_sets() -> (C, C_run), each a dict from input index to its fixed or training value, read from the
frozen checkpoint's files (protocol 4.3, D-0159); the runner counts against them.

Writes:
  $HARNESS_RUN_DIR/episodes.jsonl  one object per episode with protocol 5.1's fields, in run order
  $HARNESS_RUN_DIR/result.json     counts only, never a score (protocol 4.2)
  $HARNESS_RUN_DIR/trajectories/   official runs only: one .npz per episode (protocol 5.1)
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import storegym
from storegym.assign import DEFAULTS

ROOT = Path(__file__).resolve().parents[1]
ARMS_DIR = ROOT / "experiments" / "arms"
PRIVILEGED = {"oracle": "model", "oracle-list": "model", "hindsight": "hindsight"}  # env_spec 14.4, 14.5
TRAINED = ("ppo", "ppo-ref")  # protocol 4.3, 5.1: the arms whose held set C and C_run the runner counts against
LIST = 5  # grid index of list price (env_spec 6)
COSTS = ("revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost",
         "lost_sales_penalty", "terminal_adjustment", "purchase_cost")
CLASSES = ("short", "medium", "non_perishable")
TRAJECTORY = ("price_index", "price", "order_placed", "sales", "lost", "spoiled", "on_hand_end")
MODEL_COUNTS = ("fallback_days_parse", "fallback_days_refusal", "fallback_days_timeout", "fallback_days_transport",
                "fallback_days_exception", "fallback_sku_fields", "notes_truncations", "api_calls", "input_tokens",
                "output_tokens", "served_model_mismatches")


def load_arm(arm):
    """The arm's module, after env_spec 14.5's static check of its source."""
    path = ARMS_DIR / f"{arm.replace('-', '_')}.py"
    if not path.is_file():
        raise FileNotFoundError(f"arm {arm!r} is not built: no experiments/arms/{path.name}")
    bad = storegym.check_arm_source(arm, path.read_text())
    if bad:
        raise PermissionError("; ".join(bad))
    spec = importlib.util.spec_from_file_location("arm", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def privileged_handle(arm, env):
    """env_spec 14.5: kind "model" for oracle and oracle-list, "hindsight" for hindsight, nothing for any other arm."""
    kind = PRIVILEGED.get(arm)
    return None if kind is None else (lambda: env.privileged(kind))


def input_days(features, sets):
    """Protocol 4.3, 5.1 (D-0159): the days whose network inputs differ from `sets` ({index: value}) in
    any input. `features` has one row per observation the arm acted on, days 0 to T-1."""
    if not sets:
        return 0
    idx, val = np.array(list(sets), dtype=np.int64), np.array(list(sets.values()), dtype=np.float64)
    return int((np.asarray(features)[:, idx] != val).any(axis=1).sum())


def shelf_class(book_shelf_life):
    """Each SKU's class from its book shelf life: 0 is non-perishable; up to P35's upper end (7 days at
    storegym.assign.DEFAULTS) is short, longer is medium. The book value never moves under a shift (env_spec 12)."""
    s = np.asarray(book_shelf_life)
    return np.where(s == 0, "non_perishable", np.where(s <= DEFAULTS["shelf_days"]["short"][1], "short", "medium"))


def _close(a, b):
    return abs(a - b) <= 1e-8 * max(1.0, abs(a), abs(b))


def summarize(rec, world, *, arm, kind, run_id, campaign, held_days=None, untrained_days=None):
    """Protocol 5.1's episode object from env_spec 14.3's record, with its identities asserted. The
    held and untrained input days come from play(), for ppo and ppo-ref only; null for other arms."""
    T, N = rec["sales"].shape
    c = storegym.load_world(world).true.c                        # true unit cost (env_spec 12)
    tot = {k: float(rec[k].sum()) for k in COSTS}
    profit = float(rec["reward"].sum())
    cash = float(rec["cash"][-1] - rec["cash"][0])
    assert _close(profit, tot["revenue"] - tot["cogs"] - tot["spoilage_cost"] - tot["disposal_cost"]
                  - tot["holding_cost"] - tot["order_cost"] - tot["lost_sales_penalty"]
                  - tot["terminal_adjustment"]), "profit identity (env_spec 14.3)"
    assert _close(cash, tot["revenue"] - tot["purchase_cost"] - tot["disposal_cost"] - tot["holding_cost"]
                  - tot["order_cost"]), "cash identity (env_spec 14.3)"
    assert _close(profit, cash + float(c @ (rec["on_hand_end"][-1] - rec["on_hand_initial"]))
                  - tot["lost_sales_penalty"] - tot["terminal_adjustment"]), "profit-cash link (env_spec 14.3)"
    cls = shelf_class(world["skus"]["shelf_life"])
    received = rec["on_hand_initial"] + rec["arrivals"].sum(axis=0)
    pi = rec["price_index"]
    changes = (pi != np.vstack([np.full((1, N), LIST), pi[:-1]])).sum(axis=0)
    stock = (rec["on_hand_end"] * c).sum(axis=1)
    shift, variants = rec["shift"], rec["variants"]
    out = {
        "arm": arm, "run_id": run_id, "campaign": campaign, "world_id": rec["world_id"],
        "declared_worlds": None if rec["declared_worlds"] == "none" else rec["declared_worlds"],
        "world_family": rec["world_family"], "base_world_id": rec["base_world_id"],
        "shift_family": shift["factor"] if shift else None, "shift_level": shift["value"] if shift else None,
        "variant": variants[0] if variants else None, "eval_seed": int(rec["seed"]), "train_seed": None,
        "privileged": bool(rec["privileged"]),
        "days_run": T, "pricing_regime": world["pricing_regime"], "profit": profit, **tot,
        "demand_units": int(rec["demand"].sum()), "sales_units": int(rec["sales"].sum()),
        "lost_units": int(rec["lost"].sum()), "sku_days": T * N, "stockout_sku_days": int((rec["lost"] > 0).sum()),
        "received_units": int(received.sum()), "spoiled_units": int(rec["spoiled"].sum()),
        "received_units_by_class": {k: int(received[cls == k].sum()) for k in CLASSES},
        "spoiled_units_by_class": {k: int(rec["spoiled"][:, cls == k].sum()) for k in CLASSES},
        "price_change_sku_days": int(changes.sum()), "above_list_sku_days": int((pi > LIST).sum()),
        "median_sku_price_changes_per_week": float(np.median(changes / (T / 7))),
        "peak_stock_value": float(stock.max()), "mean_stock_value": float(stock.mean()),
        "price_clips": int(rec["price_clipped"].sum()), "order_clips": int(rec["order_clipped"].sum()),
        "order_clips_by_class": {k: {"clipped": int(rec["order_clipped"][:, cls == k].sum()),
                                     "sku_days": int(T * (cls == k).sum())} for k in CLASSES},
        "estimation_fallbacks_by_class": None,                   # heuristic only (protocol 5.1); T3.1 adds it
        "held_input_days": held_days, "untrained_input_days": untrained_days,
        **dict.fromkeys(MODEL_COUNTS, 0), "cost_usd": 0.0,       # no arm here calls a model (D-0165)
        "static_profit": None,
    }
    if arm == "naive" and kind == "official":                    # D-0103, protocol 5.1
        out["static_profit"] = [[None if np.isnan(v) else float(v) for v in row] for row in rec["static_profit"]]
    return out


def play(arm, world, seed, *, kind, run_id, campaign):
    """One episode in this process: the simulator stays here; the arm gets an arm view (env_spec 14.5)."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    handle = privileged_handle(arm, env)
    mod = load_arm(arm)
    act = mod.make(view.observation_space, view.action_space, seed, **({"privileged": handle} if handle else {}))
    obs, _ = view.reset(seed=seed)
    actions, feats, truncated = [], [], False
    while not truncated:
        if arm in TRAINED:
            feats.append(np.asarray(mod.features(obs), dtype=np.float64))  # before the arm acts on it
        a = act(obs)
        actions.append(a)
        obs, _, terminated, truncated, _ = view.step(a)
        assert not terminated, "an episode is truncated, never terminated (env_spec 9)"
    rec = env.episode_record()
    days = {}
    if arm in TRAINED:
        held, untrained = mod.input_sets()
        days = {"held_days": input_days(feats, held), "untrained_days": input_days(feats, untrained)}
    out = {"summary": summarize(rec, world, arm=arm, kind=kind, run_id=run_id, campaign=campaign, **days)}
    if kind == "official":                                       # protocol 5.1's trajectory, per SKU-day
        out["trajectory"] = {"action_price": [np.asarray(a["price"]).tolist() for a in actions],
                             "action_order": [np.asarray(a["order"]).tolist() for a in actions],
                             **{k: rec[k].tolist() for k in TRAJECTORY}}
    return out


def episode(arm, world_path, seed, campaign):
    """One episode in a new process whose working and temporary directory is deleted when it ends (protocol 4.7)."""
    with tempfile.TemporaryDirectory(prefix="episode-") as tmp:
        env = {k: v for k, v in os.environ.items() if k != "HARNESS_RUN_DIR"}
        env.update(PYTHONPATH=os.pathsep.join(filter(None, [str(ROOT), env.get("PYTHONPATH")])),
                   PYTHONDONTWRITEBYTECODE="1", TMPDIR=tmp)
        cmd = [sys.executable, "-m", "experiments.evaluate", "--episode", "--arm", arm, "--world", str(world_path),
               "--seeds", str(seed), *(["--campaign", campaign] if campaign else [])]
        out = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True, text=True, check=False)
    if out.returncode:
        sys.exit(f"episode failed: arm {arm}, world {world_path}, seed {seed}\n{out.stderr}")
    return json.loads(out.stdout.splitlines()[-1])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--arm", required=True)
    p.add_argument("--world", nargs="+", required=True, type=Path)
    p.add_argument("--seeds", nargs="+", required=True, type=int)
    p.add_argument("--campaign")
    p.add_argument("--episode", action="store_true", help=argparse.SUPPRESS)  # the per-episode process
    a = p.parse_args(argv)
    kind, run_id = os.environ.get("HARNESS_RUN_KIND") or None, os.environ.get("HARNESS_RUN_ID") or None
    if a.episode:
        world = json.loads(a.world[0].read_text())
        print(json.dumps(play(a.arm, world, a.seeds[0], kind=kind, run_id=run_id, campaign=a.campaign), allow_nan=False))
        return
    if not os.environ.get("HARNESS_RUN_DIR"):
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    run_dir = Path(os.environ["HARNESS_RUN_DIR"])
    done = [episode(a.arm, w.resolve(), s, a.campaign) for w in a.world for s in a.seeds]
    eps = [d["summary"] for d in done]
    (run_dir / "episodes.jsonl").write_text("".join(json.dumps(e, allow_nan=False) + "\n" for e in eps))
    if kind == "official":
        (run_dir / "trajectories").mkdir()
        for e, d in zip(eps, done, strict=True):
            np.savez_compressed(run_dir / "trajectories" / f"{e['world_id']}__seed{e['eval_seed']}.npz",
                                **{k: np.asarray(v) for k, v in d["trajectory"].items()})
    result = {"metrics": {"episodes": len(eps), "store_days": sum(e["days_run"] for e in eps)},
              "arm": a.arm, "worlds": sorted({e["world_id"] for e in eps}), "seeds": a.seeds,
              "harness_seed": os.environ.get("HARNESS_SEED") or None,
              "note": "counts only; any score is computed from episodes.jsonl by analysis code (protocol 4.2)"}
    (run_dir / "result.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
