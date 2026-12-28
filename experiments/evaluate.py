"""The episode runner (T2.8, T4.2d; protocol 4.1, 4.5, 4.7 and 5.1, env_spec 14.3 to 14.5).

    python -m experiments.evaluate --arm ARM --world W.json [W.json ...] --seeds S [S ...] [--campaign NAME]
                                   [--train-seed N]   (required for ppo and ppo-ref, refused for every other arm)
                                   [--cap-usd USD]    (required for llm-A, llm-B and llm-C)

Run from the repository root under ./h run exec, which sets HARNESS_RUN_KIND, HARNESS_WORLDS,
HARNESS_RUN_DIR and HARNESS_RUN_ID. For each world in turn and each seed in the order given, it starts a
new operating-system process (protocol 4.7), the episode's. That process imports storegym (whose seal reads the
run's declaration at import, env_spec 14.7), builds the simulator, starts the arm in a process of its own, plays the
episode and sends its summary back. The working directory and TMPDIR of each of the two are a temporary directory
deleted when the episode ends, neither gets HARNESS_RUN_DIR, and neither writes bytecode, so nothing passes from one
episode to the next. Each computes with one thread, whatever the shell says: OMP_NUM_THREADS is 1, and so is
VECLIB_MAXIMUM_THREADS, which Apple's Accelerate heeds, the library of numpy's matrix routines on the lab's Mac.
Decisions: D-0164 (design), D-0165, D-0300 and D-0322 (readings of protocol 5.1), D-0240 (the arm interface, superseding
D-0164's), D-0332 (the arm's process).

The arm's process (env_spec 14.5). It never holds the simulator. It starts with the arguments and the environment of
arm_start() and nothing of the operator's shell. Its directory holds the arm's own files under fixed names, byte for
byte: for a language-model arm config.json and prompt.md, for ppo and ppo-ref checkpoint.pt. On its input it gets the
shapes of the two spaces and a seed of its own (arm_seed()), then each morning the observation and info, a line of JSON
each, and it answers each with one line. Nothing it gets names the world, its file, its key, the evaluation seed, the
length of the episode, the run or the family. start_faults() refuses the start if an argument or a variable is not that of
the list, or if one contains the world file's path or sha256, the world ID or the run ID. The command line of its parent is
searched too, because an arm can read it. So the episode's process is started with --episode alone and gets what it plays
on its input.
- What the arm prints is a log, blobs/arm.log, and is never read as a result. That goes for the reference arms too.
- If the process ends by itself, or answers with anything but the one JSON object asked for, that is a programming error
  and the run fails. If a signal ends it that the runner did not send, that is protocol 10.4's failure. Nothing is played
  again, and nothing limits the time an arm takes: protocol 9.4's rules for model-written code come with T4.6.
- oracle, oracle-list and hindsight need the simulator's channel, so they play in the episode's process, loaded before the
  simulator exists. Then a clean process plays their recorded actions without any code of an arm. All that the two send
  back must be equal but for the record's `privileged`, or the run fails. The arm's report is handed to the clean process
  and comes back, so this vouches for what was played, not for the report or hindsight's bound (D-0345).

The arm interface. An arm is experiments/arms/<arm>.py (a hyphen becomes "_") with
    make(observation_space, action_space, seed) -> act, and act(obs) -> {"price": int[N], "order": int[N]}.
- oracle, oracle-list and hindsight get a fourth argument, `privileged`, a handle on the simulator's channel
  of the kind env_spec 14.5 gives them, and their act carries act.report() -> dict, kept in by_sku.jsonl as
  `reference_report`; hindsight's report()["bound"] is the value protocol 4.5 reports, the record's `hindsight_bound`
  (D-0200). No other arm gets the handle.
- ppo and ppo-ref load what they play from checkpoint.pt, and act carries act.checkpoint, that checkpoint as
  experiments/ppo/train.py builds it. Which one it is, --train-seed says (D-0267, D-0342): checkpoints/ppo/<seed>.pt,
  or checkpoints/ppo-ref/<factor>=<level>/<seed>.pt with the shift of the world that plays (protocol 8.8). git holds none.
  Before the first episode the run stops if a file stores another training seed. Only a test plays without a file. An
  official run is refused unless ./h finds the freeze arm:<arm> intact and it names the file or a folder above it. A
  training run plays its own checkpoints in the same way (protocol 4.3, D-0262): for each world and seed it calls
  episode(arm, world_file.resolve(), seed, campaign, run_dir, train_seed=N, checkpoint=read_checkpoint(file, N)), which
  returns the record as ["summary"] and what arm_process.jsonl keeps as ["process"]. Writing both is the caller's. The
  arm's process computes train.features(obs) on each of the T observations the arm acts on, before it acts, and at the end
  train.input_counts(days (T, N, d), act.checkpoint): protocol 5.1's held_input_days, untrained_input_days,
  clip_input_days and clip_input_days_by_field (4.3, D-0159, D-0170, D-0172). They are that process's word: the episode's
  checks only that they are whole numbers under these names (D-0332). The record's train_seed is --train-seed.
- llm-A, llm-B and llm-C (T4.2, T4.2a; D-0242, D-0250, D-0264, D-0265, D-0274) share experiments/arms/llm.py. make gets
  call= and config=, and act carries act.counts, protocol 9.4's counts and order_qmax_setdowns. The model client
  stays in this runner's process: each day's messages come up to it from the arm's process through the episode's, and the
  event goes back the same way. So the call log lands in the run folder, while neither of the two has the run folder, the
  API key or anything of another episode. The
  runner takes api_calls (attempts), the tokens as the provider reports them (0 where it reports none) and
  cost_usd (what the client booked) from the episode's lines in the log. fallback_sku_fields counts fields, not
  SKUs: a SKU with no usable price and no usable order adds 2. The model, provider, served names, prices,
  parameters, prompt file and event names come from the run's --config (HARNESS_CONFIG). The runner reads it and
  the prompt file once and hands both to every episode, so what result.json records (llm_config,
  prompt_file_sha256) is what every episode played. The cap comes from --cap-usd: at most what ./h budget show
  leaves of the API cap, less the caps of language-model runs in flight (D-0207), and at least the episodes'
  expected cost plus 38 reserves, or an outage can end as a budget stop.
  An infrastructure failure (protocol 10.4) stops the run at once: a reply served by another model, or transport
  fallbacks on more than a tenth of the episode's days (18 of 180). That episode has no record, so no profit is
  there to be seen before the retry is decided, and result.json has infrastructure_failure. The budget stop
  leaves llm.budget_stop. However a run ends, result.json's playing and not_started name the episode it was in
  and those it had not begun.
  An official run plays one episode, so no finished episode sits in a run that ends as failed, which the harness
  lets no claim rest on (D-0264). It is refused before any call unless its --config is configs/llm/<arm>.json and
  the harness finds the freeze arm:<arm> intact, with that file, the prompt it names and MODEL_CODE among its paths
  (D-0265). Whether a run is official is what the harness filed it as (D-0274).
- The static check (env_spec 14.5, D-0141, D-0328, D-0348) is a second line behind the arm's process. The episode's process reads
  the arm's file before it starts the arm. The arm's process reads it again, with every module under experiments/ that
  importing it adds. After the episode, the episode's process reads each module under experiments/ that the arm's says it
  loaded, those of make() and act() among them, and refuses the episode if one fails. It reads source files only: code
  built at run time (exec of a string, a module outside experiments/) is beyond it, as 14.5 says Python cannot be made
  airtight.

The run's record (D-0303). Before any episode the runner reads what the harness filed the run as (./h run show, by the
name of the run's folder, which must lie directly in the results/ of the lab whose ledger ./h reads). It refuses a run
of any arm that has ended, or whose run ID, kind, declared worlds, campaign, mock flag or, outside a mock run, arm is not
what it is about to play, and for llm-A, llm-B and llm-C whose configuration's hash is not. So a command that sets
HARNESS_RUN_ID, _RUN_KIND, _WORLDS, _MOCK or (for those three) _CONFIG to something else ends the run. HARNESS_SEED and
HARNESS_INPUTS are not compared; the seeds played are --seeds.
A run without a record plays only as a test: in a folder with no results/ anywhere above it, by the path given and by
where its links lead, with worlds undeclared, train or dev, and with no live model. A --remote run has no record while it
runs, so it is refused. So is a folder inside a run's own, whose files the harness would record as that run's.
The episode's process can be started without the runner. When test or shift worlds are declared, it makes the same
comparison itself, the configuration's hash aside, by HARNESS_RUN_ID.
Still possible (D-0303 and ledger note 2837 have the whole list, with what would notice each): --episode started by hand on
train and dev worlds compares nothing with the ledger, and plays them as official if told so, naive's static_profit
included; on a test or shift world it plays for the run ID, arm and campaign of a live official run that declares it;
HARNESS_RUN_DIR can point outside results/, where the runner plays as a test, and a command can copy or link those files
into a run's folder; HARNESS_HOME, or git's GIT_DIR or GIT_COMMON_DIR, can point ./h to another ledger. The ledger's cmd
shows it when a command did it; a plain shell leaves no cmd.
An official run of any arm is refused unless storegym is file for file src/storegym, both as the runner imports it and as
the episode's process does. The arm's process takes storegym from src/ itself.
A run of any kind is refused if Python would play other code for a source file of ours than it holds (D-0371, D-0377).
Python takes a compiled file (__pycache__/NAME.cpython-312.pyc, or the same in the folder that PYTHONPYCACHEPREFIX names) in
the source's place if that file's head says that it belongs to the source, and neither git, a freeze nor the run's record
shows one. Each source is judged where the process that loads it looks: this one and storegym for all three processes,
llm_client.py for llm-A, llm-B and llm-C, and, with the static check, every file of an arm. A compiled file that Python would
not take refuses nothing. Not caught: a compiled file of this module that leaves the check out. A run under -O or
PYTHONOPTIMIZE is refused too, since no assert of this module or of storegym would hold.

Writes, each episode before the next starts (its trajectory, then its lines in arm_process.jsonl and by_sku.jsonl, then its
line in episodes.jsonl, flushed):
  $HARNESS_RUN_DIR/episodes.jsonl  one object per episode with protocol 5.1's fields, in run order
  $HARNESS_RUN_DIR/arm_process.jsonl  every arm but the three reference arms: one object per episode with what the arm's
                                   process was given (its command line and its parent's, its whole environment, the sha256
                                   of each of its files and of the first morning's line) and that the check before the
                                   start passed
  $HARNESS_RUN_DIR/by_sku.jsonl    runs of naive, heuristic and the three reference arms only, of any kind: one object
                                   per episode with 5.1's figures by SKU. It holds true-parameter quantities, so on
                                   dev worlds protocol 10.1 says who may not open it
  $HARNESS_RUN_DIR/blobs/arm.log   what the arms printed, their errors too, also in an episode that failed; no file if they
                                   printed nothing. It can show single items of a store built from M5, so nothing of it
                                   goes into the run's own output, which git keeps (D-0307)
  $HARNESS_RUN_DIR/trajectories/   official runs only: <world_id>__seed<s>.npz, never overwritten
  $HARNESS_RUN_DIR/result.json     at the end only, so a run that failed part-way has none; counts only,
                                   never a score (protocol 4.2). For a language-model arm the client keeps
                                   its totals there from the first call, so there an unfinished run is one
                                   without "metrics"
"""
import argparse
import base64
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import storegym
from storegym.assign import DEFAULTS

ROOT = Path(__file__).resolve().parents[1]
ARMS_DIR = ROOT / "experiments" / "arms"
CHECKED = ROOT / "experiments"  # the static check reads every module under here that an arm loads (D-0240)
PRIVILEGED = {"oracle": "model", "oracle-list": "model", "hindsight": "hindsight"}  # env_spec 14.4, 14.5
BY_SKU = ("naive", "heuristic", *PRIVILEGED)  # protocol 5.1 (D-0289, D-0291): the arms whose runs write by_sku.jsonl
TRAINED = ("ppo", "ppo-ref")  # protocol 4.3, 5.1: the arms whose network inputs the runner counts
MODEL_ARMS = ("llm-A", "llm-B", "llm-C")  # protocol 4.1's prompted arms, one module: experiments/arms/llm.py
MODEL_CODE = ("experiments/arms/llm.py", "experiments/evaluate.py", "experiments/llm_client.py", "src/storegym/text.py")
OUTAGE = 18 / 180  # protocol 10.4: an outage is transport fallbacks on more than this share of the days
CHECKPOINT = "checkpoint.pt"  # what a trained arm plays, in its own directory, under this name whatever the seed, run or world
ARRAYS = [np.empty(0).__reduce__()[0], np.ndarray, np.dtype, *(type(np.dtype(t)) for t in (float, bool, str))]  # in a checkpoint
INPUT_COUNTS = ("held_input_days", "untrained_input_days", "clip_input_days", "clip_input_days_by_field")
LIST = 5  # grid index of list price (env_spec 6)
COSTS = ("revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost",
         "lost_sales_penalty", "terminal_adjustment", "purchase_cost")
CLASSES = ("short", "medium", "non_perishable")
IDENTITY = ("arm", "run_id", "campaign", "world_id", "declared_worlds", "world_family", "base_world_id", "shift_family",
            "shift_level", "variant", "eval_seed", "train_seed", "world_sha256", "privileged")  # protocol 5.1's first row
TRAJECTORY = ("price_index", "price", "order_placed", "sales", "lost", "spoiled", "on_hand_end")
MODEL_COUNTS = ("fallback_days_parse", "fallback_days_refusal", "fallback_days_timeout", "fallback_days_transport",
                "fallback_days_exception", "fallback_sku_fields", "notes_truncations", "api_calls", "input_tokens",
                "output_tokens", "served_model_mismatches")
TAIL = 28  # days: the last four weeks, protocol 4.7
SHAPES = ("N", "K_s", "F", "E", "n_dept", "A", "P", "H", "q_max")  # all that the two spaces are built from (env_spec 14.1)


class InfrastructureFailure(RuntimeError):
    """Protocol 10.4's failures that the runner sees: a served-model mismatch, a provider outage and a process ended by a
    signal that the runner did not send."""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def loaded_files(names):
    """The files under CHECKED from which the modules in `names` were loaded."""
    files = {Path(f).resolve() for name in names if (f := getattr(sys.modules.get(name), "__file__", None))}
    return sorted(f for f in files if f.is_relative_to(CHECKED.resolve()))


def other_code(files, prefix=None):
    """For which of these source files Python plays other code than they hold, and from where; empty if for none (D-0371). prefix is
    the sys.pycache_prefix of the process that loads them; None, as in every arm's process, is __pycache__ beside the source."""
    mine = sys.pycache_prefix, sys.dont_write_bytecode
    sys.pycache_prefix, sys.dont_write_bytecode = prefix, True   # get_code() looks there, and would leave a compiled file
    try:
        return [f"Python plays other code than {f} holds: delete {importlib.util.cache_from_source(f)}" for f in files
                if (x := SourceFileLoader("x", str(f))).get_code("x") != x.source_to_code(f.read_bytes(), str(f))]
    finally:
        sys.pycache_prefix, sys.dont_write_bytecode = mine


def check_files(arm, files):
    """env_spec 14.5's static check of what these files of an arm hold, and that it is what Python plays."""
    bad = ([f"{v} in {f.name}" for f in files for v in storegym.check_arm_source(arm, f.read_text())]
           or other_code(files, sys.pycache_prefix if arm in PRIVILEGED else None))  # a reference arm plays in this process
    if bad:
        raise PermissionError("; ".join(bad))


def check_modules(arm, names):
    """The static check on every module in `names` whose file lies under CHECKED."""
    check_files(arm, loaded_files(names))


def arm_path(arm):
    """The arm's own file, after the static check of it."""
    path = ARMS_DIR / ("llm.py" if arm in MODEL_ARMS else f"{arm.replace('-', '_')}.py")
    if not path.is_file():
        raise FileNotFoundError(f"arm {arm!r} is not built: no experiments/arms/{path.name}")
    check_files(arm, [path])
    return path


def load_arm(arm):
    """The arm's module, after env_spec 14.5's static check of its own source and of every experiments/
    module its import loads (for ppo and ppo-ref, experiments.ppo.train too, which the runner calls)."""
    path, before = arm_path(arm), set(sys.modules)
    spec = importlib.util.spec_from_file_location("arm", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if arm in TRAINED:
        importlib.import_module("experiments.ppo.train")
    check_modules(arm, set(sys.modules) - before)
    return mod


def privileged_handle(arm, env):
    """env_spec 14.5: kind "model" for oracle and oracle-list, "hindsight" for hindsight, nothing for any other arm."""
    kind = PRIVILEGED.get(arm)
    return None if kind is None else (lambda: env.privileged(kind))


def shelf_class(book_shelf_life):
    """Each SKU's class from its book shelf life: 0 is non-perishable; up to P35's upper end (7 days at
    storegym.assign.DEFAULTS) is short, longer is medium. The book value never moves under a shift (env_spec 12)."""
    s = np.asarray(book_shelf_life)
    return np.where(s == 0, "non_perishable", np.where(s <= DEFAULTS["shelf_days"]["short"][1], "short", "medium"))


def unstocked(rec, true):
    """Protocol 5.1, 13.5 (D-0300): a (T, N) mask of the SKU-days that begin with nothing on hand and nothing on order
    and on which the arm asks for nothing. The position is the one the arm sees before it orders. From the record it is
    the opening stock, plus what was then in transit (due on days 0 to L - 1) and every order since, less what was sold
    and written off."""
    T = len(rec["sales"])
    assert T >= true.L.max(), "the record does not show what was due after its last day"
    transit = np.where(np.arange(T)[:, None] < true.L, rec["arrivals"], 0).sum(axis=0)
    net = rec["order_placed"] * true.pack - rec["sales"] - rec["spoiled"]
    position = rec["on_hand_initial"] + transit + net.cumsum(axis=0) - net
    return (position == 0) & (rec["order_requested"] == 0)


def _close(a, b):
    return abs(a - b) <= 1e-8 * max(1.0, abs(a), abs(b))


def encode(x):
    """x as one line of JSON, numpy scalars and arrays made plain. Every float is read back as the same one."""
    return json.dumps(x, default=lambda o: o.tolist(), allow_nan=False)


def plain(x):
    """JSON-native copy of an arm's report (numpy scalars and arrays made plain)."""
    return json.loads(encode(x))


def summarize(rec, world, *, arm, kind, run_id, campaign, counts=None, train_seed=None, report=None,
              model=None, world_sha256=None):
    """Protocol 5.1's episode object from env_spec 14.3's record, with its identities asserted. counts and
    train_seed come from play() for ppo and ppo-ref, report for the three reference arms; each is null for
    every other arm. model is a language-model arm's act.counts. No field depends on kind since static_profit
    moved to by_sku.jsonl (D-0308); callers outside this file still pass it."""
    T, N = rec["sales"].shape
    true = storegym.load_world(world).true
    c = true.c                                                   # true unit cost (env_spec 12)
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
    if counts is not None:
        assert set(counts) == set(INPUT_COUNTS), f"input_counts must return exactly {INPUT_COUNTS}"
    if arm == "hindsight":
        assert report["bound"] >= profit - 1e-8 * max(1.0, abs(profit)), \
            "hindsight played a profit above its own bound (protocol 4.5, 10.6)"
    cls = shelf_class(world["skus"]["shelf_life"])
    bare = unstocked(rec, true)
    received = rec["on_hand_initial"] + rec["arrivals"].sum(axis=0)
    pi = rec["price_index"]
    changes = (pi != np.vstack([np.full((1, N), LIST), pi[:-1]])).sum(axis=0)
    stock = (rec["on_hand_end"] * c).sum(axis=1)
    shift, variants = rec["shift"], rec["variants"]
    return {
        "arm": arm, "run_id": run_id, "campaign": campaign, "world_id": rec["world_id"],
        "declared_worlds": None if rec["declared_worlds"] == "none" else rec["declared_worlds"],
        "world_family": rec["world_family"], "base_world_id": rec["base_world_id"],
        "shift_family": shift["factor"] if shift else None, "shift_level": shift["value"] if shift else None,
        "variant": variants[0] if variants else None, "eval_seed": int(rec["seed"]), "train_seed": train_seed,
        "world_sha256": world_sha256,                            # null only for a world from no file, as in a test
        "privileged": bool(rec["privileged"]),
        "days_run": T, "pricing_regime": world["pricing_regime"], "profit": profit,
        "profit_before_tail": float(rec["reward"][:-TAIL].sum()) if T > TAIL else None, **tot,
        "demand_units": int(rec["demand"].sum()), "sales_units": int(rec["sales"].sum()),
        "lost_units": int(rec["lost"].sum()), "sku_days": T * N, "stockout_sku_days": int((rec["lost"] > 0).sum()),
        "received_units": int(received.sum()), "spoiled_units": int(rec["spoiled"].sum()),
        "received_units_by_class": {k: int(received[cls == k].sum()) for k in CLASSES},
        "spoiled_units_by_class": {k: int(rec["spoiled"][:, cls == k].sum()) for k in CLASSES},
        "unstocked_sku_days_by_class": {k: int(bare[:, cls == k].sum()) for k in CLASSES},
        "price_change_sku_days": int(changes.sum()), "above_list_sku_days": int((pi > LIST).sum()),
        "median_sku_price_changes_per_week": float(np.median(changes / (T / 7))),
        "peak_stock_value": float(stock.max()), "mean_stock_value": float(stock.mean()),
        "price_clips": int(rec["price_clipped"].sum()), "order_clips": int(rec["order_clipped"].sum()),
        "order_clips_by_class": {k: {"clipped": int(rec["order_clipped"][:, cls == k].sum()),
                                     "sku_days": int(T * (cls == k).sum())} for k in CLASSES},
        **(counts or dict.fromkeys(INPUT_COUNTS)),               # ppo and ppo-ref only (protocol 5.1)
        "order_qmax_setdowns": None,                             # the language-model arms' runner writes it (D-0178)
        **dict.fromkeys(MODEL_COUNTS, 0), "cost_usd": 0.0,       # 0 for an arm that calls no model (D-0165)
        **(model or {}),
        "hindsight_bound": float(report["bound"]) if arm == "hindsight" else None,
    }


def by_sku(rec, summary, *, kind, report=None):
    """The episode's line of by_sku.jsonl (protocol 5.1): the identity fields of its record and its figures by SKU, in the
    world's order of SKUs. report is a reference arm's, null for naive and heuristic."""
    of = {k: rec[k].sum(axis=0) for k in COSTS}
    profit = (of["revenue"] - of["cogs"] - of["spoilage_cost"] - of["disposal_cost"] - of["holding_cost"]
              - of["order_cost"] - of["lost_sales_penalty"] - of["terminal_adjustment"])
    assert _close(float(profit.sum()), summary["profit"]), "the profits by SKU do not add up to the episode's (protocol 5.1)"
    out = {**{k: summary[k] for k in IDENTITY}, "profit_by_sku": profit.tolist(), "reference_report": plain(report),
           "static_profit": None}
    if summary["arm"] == "naive" and kind == "official":         # D-0103, D-0308: no tuning author sees a static optimum
        out["static_profit"] = [[None if np.isnan(v) else float(v) for v in row] for row in rec["static_profit"]]
    return out


@contextlib.contextmanager
def child(who, cmd, **kw):
    """Starts a process that answers each line of JSON with one, and gives ask(msg), its answer to msg. ask() without a msg closes
    the process's input and returns its last line. If anything fails here meanwhile, the process is ended."""
    with subprocess.Popen(cmd, **kw, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        def ended(status):
            return (InfrastructureFailure(f"{who} ended early, by signal {-status}, which the runner did not send (protocol 10.4)")
                    if status < 0 else RuntimeError(f"{who} ended early, with exit status {status}"))

        def ask(msg=None):
            with contextlib.suppress(BrokenPipeError):           # it has ended, so there is no answer either
                if msg is None:
                    p.stdin.close()
                else:
                    print(encode(msg), file=p.stdin, flush=True)
            if not (line := p.stdout.readline()):
                raise ended(p.wait())
            back = json.loads(line)
            if not isinstance(back, dict):
                raise TypeError(f"{who} answers with a {type(back).__name__}, not a JSON object")
            return back

        try:
            yield ask
        except BaseException:
            p.kill()
            raise
        finally:
            with contextlib.suppress(BrokenPipeError):
                p.stdin.close()
    if p.returncode:
        raise ended(p.returncode)


def upward():
    """In a process that child() started: say(msg), its line to the process above. Whatever else is printed here from now on goes
    to standard error, which is a log and never read as a result (env_spec 14.5)."""
    way = os.fdopen(os.dup(1), "w")
    os.dup2(2, 1)
    sys.stdout.reconfigure(line_buffering=True)                  # what was printed is in the log even if the process is ended
    return lambda msg: print(encode(msg), file=way, flush=True)


def hear():
    return json.loads(sys.stdin.readline())


def arm_process(arm):
    """The process that an arm has to itself in a scored episode (env_spec 14.5). apart() tells it the shapes of the two spaces and
    the arm's seed, then each morning the observation and info, and gets a line back for each. Nothing it is told names the
    world, the evaluation seed, the run or the length: the episode is over when the input ends."""
    say = upward()

    def call(messages, read):
        """The `call` of a language-model arm, which converse() answers, two processes up."""
        say({"messages": messages})
        back = hear()
        if "reply" in back:
            say({"outcome": read(back["reply"])})
            back = hear()
        return back["counted_as"]

    start, before = hear(), set(sys.modules)
    mod, given = load_arm(arm), {}
    if arm in MODEL_ARMS:
        config = json.loads(Path("config.json").read_bytes())
        given = {"call": call, "config": config | {"prompt_text": Path("prompt.md").read_bytes().decode()}}
    act = mod.make(*storegym.env.spaces(SimpleNamespace(**start["shapes"])), start["seed"], **given)
    train, days = sys.modules["experiments.ppo.train"] if arm in TRAINED else None, []
    say({"ready": True})
    for morning in sys.stdin:
        obs = {k: np.array(v, dtype=np.float64) for k, v in json.loads(morning)["obs"].items()}
        if train:
            days.append(np.asarray(train.features(obs)))         # the raw inputs, before the arm acts on them
        say({"action": act(obs)})
    counts = act.counts if arm in MODEL_ARMS else train.input_counts(np.stack(days), act.checkpoint) if train else None
    say({"counts": counts, "code": [str(f.relative_to(ROOT)) for f in loaded_files(set(sys.modules) - before)]})


def arm_seed(world, seed):
    """The seed that every arm gets (env_spec 14.5): the first 16 hexadecimal digits of h(arm, k|s), protocol 3.1's hash, with k the
    world key and s the evaluation seed. The number alone tells the arm neither, nor the family; an arm that brought a table of the
    dev worlds' seeds could tell those from others (T4.2d-expected.md, section 6). A shifted world keeps its base's key."""
    return int(sha256(f"prereg-v1|arm|{world['world_key']}|{seed}".encode())[:16], 16)


def arm_start(arm, tmp):
    """The arguments and the whole environment of an arm's process: the same in every episode of an arm but for tmp, its temporary
    directory. It takes storegym from src, which the harness checks, and with -P its own directory is not on the import path."""
    return ([sys.executable, "-P", "-m", "experiments.evaluate", "--arm-process", arm],
            {"PYTHONPATH": f"{ROOT}{os.pathsep}{ROOT / 'src'}", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
             "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "TMPDIR": tmp})


def start_faults(cmd, env, arm, tmp, secrets):
    """Why an arm's process may not be started so (env_spec 14.5); empty if it may. secrets has, by name, what no argument or value
    may contain. This process's own arguments are searched too, which the arm can read as its parent's. The list is compared with
    arm_start(), which made it, so in a run only the search can find anything; what the list has is held by the tests."""
    faults = [] if (cmd, env) == arm_start(arm, tmp) else ["it would get other arguments or variables than the runner's list has"]
    return faults + [f"{x} contains {what}" for what, secret in secrets.items() if secret
                     for x in (*cmd, *env.values(), *sys.orig_argv) if secret in x]


def whole(x):
    """The only counts that an arm's process may give back: a whole number, or a dict of them."""
    return type(x) is int or type(x) is dict and all(map(whole, x.values()))


@contextlib.contextmanager
def apart(arm, world, seed, given, secrets, up, log, checkpoint=None):
    """The arm in a process of its own (env_spec 14.5). Gives act(obs, info), and end(), which returns what summarize() takes from
    the arm and the runner's record of the process. up(msg) passes a language-model arm's message on to converse()."""
    with tempfile.TemporaryDirectory(prefix="arm-") as tmp:
        for name, text in given.items():                         # what the arm reads lies here, byte for byte, under a fixed name
            Path(tmp, name).write_bytes(text.encode())
        if checkpoint:
            Path(tmp, CHECKPOINT).write_bytes(checkpoint)
        own, (cmd, env) = arm_path(arm), arm_start(arm, tmp)
        files = {str(own.relative_to(ROOT)): own, **{f.name: f for f in Path(tmp).iterdir()}}
        files = {name: sha256(f.read_bytes()) for name, f in files.items()}
        if faults := start_faults(cmd, env, arm, tmp, secrets):
            raise PermissionError("the arm's process is not started: " + "; ".join(faults))
        process = {"command": cmd, "parent_command": sys.orig_argv, "environment": env, "checked": True, "files": files}
        context = {"purpose": "daily", "world_id": world["world_id"], "seed": seed, "day": -1, "days": world["T"]}  # not for the arm
        with child("the arm's process", cmd, cwd=tmp, env=env, stderr=log) as ask:
            def answer(keys, msg=None):
                back = ask(msg)
                while up and back.keys() in ({"messages"}, {"outcome"}):
                    back = ask(up(back | ({"context": context} if "messages" in back else {})))
                if back.keys() != keys:                          # what it did say is not repeated: git keeps the run's output (D-0307)
                    raise RuntimeError(f"the arm's process gives another answer than {sorted(keys)}")
                return back

            def act(obs, info):
                context["day"] += 1
                morning = {"obs": obs, "info": info}
                if context["day"] == 0:
                    process["first_message_sha256"] = sha256(encode(morning).encode())
                return answer({"action"}, morning)["action"]

            def end():
                last, code = answer({"counts", "code"}), {str(f.relative_to(ROOT)): f for f in CHECKED.rglob("*.py")}
                if not set(last["code"]) <= code.keys():
                    raise RuntimeError("the arm's process says it loaded a file that is not under experiments/")
                for name in last["code"]:                        # the modules that the arm loaded, those of make() and act() too
                    check_files(arm, [code[name]])
                    files[name] = sha256(code[name].read_bytes())
                if arm not in (*TRAINED, *MODEL_ARMS):
                    return {}, process
                counts, names = last["counts"], INPUT_COUNTS if arm in TRAINED else (*MODEL_COUNTS, "order_qmax_setdowns")
                if not (whole(counts) and set(counts) <= set(names)):
                    raise RuntimeError("the arm's process gives counts that protocol 5.1 does not have")
                return {"counts" if arm in TRAINED else "model": counts}, process

            shapes = {k: int(getattr(storegym.load_world(world).book, k)) for k in SHAPES}
            answer({"ready"}, {"shapes": shapes, "seed": arm_seed(world, seed)})
            yield act, end


def play(arm, world, seed, *, kind, run_id, campaign, given=None, world_sha256=None, train_seed=None, secrets=None, up=None,
         log=None, again=None, checkpoint=None):
    """One episode. The simulator is in this process, and the arm plays from one of its own (env_spec 14.5). oracle, oracle-list and
    hindsight need the simulator's channel, so they play in this one, loaded before the simulator exists, so that no code run by
    the import can find it. Then a new process, which gets what they did as `again`, plays it without any code of an arm."""
    mod = load_arm(arm) if arm in PRIVILEGED and not again else None
    loaded = set(sys.modules)
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    if again:
        moves = iter(again["actions"])
        player = contextlib.nullcontext((lambda obs, info: next(moves), lambda: ({"report": again["report"]}, None)))
    elif mod:
        theirs = mod.make(view.observation_space, view.action_space, arm_seed(world, seed), privileged=privileged_handle(arm, env))
        player = contextlib.nullcontext((lambda obs, info: theirs(obs), lambda: ({"report": plain(theirs.report())}, None)))
    else:
        if arm in MODEL_ARMS and json.loads(given["config.json"])["event_names"] is None and world["family"] != "small":
            raise ValueError("event_names is null: only small configurations print E1..E_cat (D-0143)")
        player = apart(arm, world, seed, given or {}, secrets or {}, up, log, checkpoint)
    with player as (act, end):
        obs, info = view.reset(seed=seed)
        actions, truncated = [], False
        while not truncated:
            a = act(obs, info)
            obs, _, terminated, truncated, info = view.step(a)
            actions.append({k: np.asarray(v).tolist() for k, v in a.items()})
            assert not terminated, "an episode is truncated, never terminated (env_spec 9)"
        if mod:
            check_modules(arm, set(sys.modules) - loaded)        # imports made inside make() or act()
        rec = env.episode_record()
        extra, process = end()
    if again:
        rec["privileged"] = again["privileged"]                  # the one field in which the two may differ (env_spec 14.5)
    out = {"summary": summarize(rec, world, arm=arm, kind=kind, run_id=run_id, campaign=campaign, train_seed=train_seed,
                                world_sha256=world_sha256, **extra)}
    if arm in BY_SKU:
        out["by_sku"] = by_sku(rec, out["summary"], kind=kind, report=extra.get("report"))
    if process:
        out["process"] = process
    if arm in PRIVILEGED:
        out["record_sha256"] = sha256(json.dumps(rec, default=lambda o: o.tolist()).encode())
        if not again:
            out["again"] = {"actions": actions, "privileged": rec["privileged"], **extra}
    if kind == "official":                                       # protocol 5.1's trajectory, per SKU-day
        out["trajectory"] = {**{f"action_{k}": [a[k] for a in actions] for k in ("price", "order")},
                             **{k: rec[k].tolist() for k in TRAJECTORY}}
    return out


def stale_files():
    """The files in which the storegym this process imports differs from src/storegym (D-0274). The harness checks src;
    what plays is the installed copy, and a command that skips uv's sync can leave an old one there."""
    installed, source = ({f.relative_to(d).as_posix(): f.read_bytes() for f in d.rglob("*.py")}
                         for d in (Path(storegym.__file__).parent, ROOT / "src" / "storegym"))
    return sorted(f for f in installed.keys() | source.keys() if installed.get(f) != source.get(f))


def compiled_faults(arm):
    """Why Python would not play what the runner's own sources hold, storegym among them (D-0371); empty if it would: as this process
    loads them, and as the arm's does, which has storegym from src."""
    here = Path(__file__)
    own = [here, *Path(storegym.__file__).parent.rglob("*.py"), *([here.with_name("llm_client.py")] if arm in MODEL_ARMS else [])]
    its = [] if arm in PRIVILEGED else [here, *(ROOT / "src" / "storegym").rglob("*.py")]
    return sorted({*other_code(own, sys.pycache_prefix), *other_code(its)})


def ledger_record(run_id):
    """What the harness has recorded of this run; {} if nothing (D-0274)."""
    out = subprocess.run([ROOT / "h", "run", "show", run_id], check=False, capture_output=True, text=True)
    return json.loads(out.stdout) if out.returncode == 0 else {}


def lab_root():
    """The lab whose ledger ./h reads, by the harness's own rule: HARNESS_HOME, else the main checkout, from a git
    worktree too."""
    return runpy.run_path(str(ROOT / "tools" / "harness.py"))["ROOT"]


def true_path(folder):
    """The folder's path as the system gives it from inside: no link, and none of a Mac's other names (RESULTS, /.vol/...)."""
    if not folder.exists():                                      # a lab without a run
        return folder
    with contextlib.chdir(folder):
        return Path.cwd()


def differences(filed, played):
    return [f"the ledger has {k} {filed.get(k)}, not {v}" for k, v in played.items() if filed.get(k) != v]


def frozen_paths(arm):
    """What the freeze arm:<arm> names, if ./h finds it intact, else nothing."""
    listed = [x.split() for x in subprocess.run([ROOT / "h", "freeze", "verify"], check=False,
                                                capture_output=True, text=True).stdout.splitlines()]
    return next((paths for state, name, _, *paths in listed if (state, name) == ("intact", f"arm:{arm}")), [])


def official_faults(arm, episodes, config, prompt, lab):
    """Why this official run of a language-model arm may not start (D-0264, D-0265); empty if it may. config and prompt
    are the paths the runner has just read, so an edit since the harness's own check shows as a changed freeze."""
    own, faults = f"configs/llm/{arm}.json", []
    if episodes != 1:
        faults.append(f"it plays one episode, not {episodes}")
    if lab != ROOT:
        faults.append(f"it starts from the main checkout, whose files the harness checks, not from {ROOT}")
    if (ROOT / config).resolve() != ROOT / own:
        faults.append(f"its --config is {own}, not {config}")
    frozen = frozen_paths(arm)
    missing = [f for f in (own, prompt, *MODEL_CODE) if f not in frozen]
    if missing:
        faults.append(f"the freeze arm:{arm} must be intact and name {', '.join(missing)}")
    return faults


def checkpoint_path(arm, train_seed, world_file):
    """Where the checkpoint of a training seed lies: checkpoints/<arm>/<seed>.pt. ppo-ref is retrained at several shift levels with
    the same seeds (protocol 8.8), so there the level of the world comes in between: checkpoints/ppo-ref/s_b=3/<seed>.pt."""
    folder = ROOT / "checkpoints" / arm
    if arm == "ppo-ref" and (shift := json.loads(world_file.read_bytes()).get("shift")):
        folder /= f"{shift['factor']}={shift['value']:g}"
    return folder / f"{train_seed}.pt"


def checkpoint_faults(arm, files, lab):
    """Why an official run may not play these checkpoints, which it has just read; empty if it may. git does not hold them, so only
    the freeze says that they are the frozen ones: ./h finds it intact while every file that it names, and every one in a folder
    that it names, is unchanged."""
    if lab != ROOT:
        return [f"it starts from the main checkout, whose files the harness checks, not from {ROOT}"]
    frozen = [ROOT / x for x in frozen_paths(arm)]
    return [f"the freeze arm:{arm} must be intact and hold {f.relative_to(ROOT)}" for f in files
            if not any(f.is_relative_to(x) for x in frozen)]


def read_checkpoint(path, train_seed):
    """The bytes of a checkpoint file, which has to store this training seed (D-0267). Unpickling can call any function, and this
    process writes the scores, so torch may build plain values, tensors and ARRAYS from the file and refuses anything else."""
    import torch
    raw = path.read_bytes()                                      # read once: what is checked is what is played
    with torch.serialization.safe_globals(ARRAYS):
        stored = torch.load(io.BytesIO(raw), weights_only=True)["train_seed"]
    if stored != train_seed:
        raise ValueError(f"{path} stores training seed {stored}, not {train_seed}")
    return raw


def converse(ask, msg, client):
    """Answers each call that a language-model arm's episode asks for with the client, which logs the call before the next can
    come. Returns the episode's result, the first message that asks for none."""
    from experiments.llm_client import merge_result, parse_outcome

    def fail(cause, **what):
        failure = {"cause": cause, **{k: msg["context"][k] for k in ("world_id", "seed", "day")}, **what}
        merge_result(client.run_dir, infrastructure_failure=failure)
        raise InfrastructureFailure(failure)

    outages = 0
    while "messages" in msg:
        rec = client.call(msg["messages"], context=msg["context"],
                          outcome=lambda reply: parse_outcome(ask({"reply": reply})["outcome"]))
        if rec["served_mismatch"]:                               # neither played nor a fallback day (protocol 10.4)
            fail("served-model mismatch (protocol 9.4, 10.4)", served_model_mismatches=1, frozen=client.served,
                 served=[rec["served_model"], rec["served_provider"]])
        outages += rec["counted_as"] == "transport"
        if outages / msg["context"]["days"] > OUTAGE:            # the count never falls, so the episode is lost already
            fail("provider outage (protocol 10.4)", fallback_days_transport=outages, days=msg["context"]["days"])
        msg = ask({"counted_as": rec["counted_as"]})
    return msg


def model_fields(client, start):
    """Protocol 5.1's model-call fields of the episode whose lines begin at byte `start` of the call log."""
    from experiments.llm_client import _usd
    with open(client.log, "rb") as f:
        f.seek(start)
        calls = [json.loads(x) for x in f]
    return {"api_calls": len(calls), **{k: sum(_usd(c[k]) or 0 for c in calls) for k in ("input_tokens", "output_tokens")},
            "cost_usd": sum(c["charged_usd"] for c in calls),
            "served_model_mismatches": None if client.served is None else sum(bool(c["served_mismatch"]) for c in calls)}


def episode(arm, world_path, seed, campaign, run_dir, client=None, given=None, train_seed=None, checkpoint=None):
    """One episode: its simulator in a new process, which gives the arm one of its own. The working and temporary directories of both
    are deleted when it ends (protocol 4.7). What the arm printed is added to the run's blobs/arm.log."""
    cmd = [sys.executable, "-P", "-m", "experiments.evaluate", "--episode"]  # the arm can read this line, so it names nothing
    argv = ["--arm", arm, "--world", str(world_path), "--seeds", str(seed), *(["--campaign", campaign] if campaign else []),
            *(["--train-seed", str(train_seed)] if train_seed is not None else [])]
    with (tempfile.TemporaryDirectory(prefix="episode-") as tmp, tempfile.TemporaryFile("w+") as err, tempfile.TemporaryFile() as log):
        env = {k: v for k, v in os.environ.items() if k not in ("HARNESS_RUN_DIR", "OPENROUTER_API_KEY")}
        env.update(PYTHONPATH=os.pathsep.join(filter(None, [str(ROOT), env.get("PYTHONPATH")])),
                   PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", TMPDIR=tmp)

        def one(**job):
            with child("the episode's process", cmd, cwd=tmp, env=env, pass_fds=[log.fileno()],
                       stderr=log if arm in PRIVILEGED else err) as ask:  # a reference arm prints there
                msg = ask({"argv": argv, "log": log.fileno(), **job})
                return converse(ask, msg, client) if client else msg

        try:
            start = client.log.stat().st_size if client and client.log.exists() else 0
            d = one(given=given, checkpoint=checkpoint and base64.b64encode(checkpoint).decode())
            if arm in PRIVILEGED and one(again=d.pop("again")) != d:
                raise RuntimeError(f"a clean process plays {arm}'s actions again and gets another record (env_spec 14.5)")
        except BaseException as e:
            err.seek(0)
            e.add_note(f"episode failed: arm {arm}, world {world_path}, seed {seed}\nwhat the arm printed, its errors too, is in "
                       f"the run's blobs/arm.log\nstderr of the episode's process:\n{err.read()}")
            raise
        finally:
            log.seek(0)
            if said := log.read():                               # blobs/ stays out of git, as D-0307 asks
                (run_dir / "blobs").mkdir(exist_ok=True)
                with open(run_dir / "blobs" / "arm.log", "ab") as f:
                    f.write(f"== {world_path.name}, seed {seed}\n".encode() + said)
    if client:
        d["summary"].update(model_fields(client, start))
    return d


def main(argv=None, **double):
    """double: the client's send and sleep, for the scripted double of a mock run (experiments/llm_smoke.py)."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--arm", required=True)
    p.add_argument("--world", nargs="+", required=True, type=Path)
    p.add_argument("--seeds", nargs="+", required=True, type=int)
    p.add_argument("--campaign")
    p.add_argument("--cap-usd", type=float, help="the run's API budget, required for a language-model arm (D-0207)")
    p.add_argument("--train-seed", type=int, help="the training seed of ppo or ppo-ref, whose checkpoint plays (D-0267)")
    argv, job = sys.argv[1:] if argv is None else argv, None
    if argv == ["--episode"]:                                    # an episode's process, which reads what it plays
        job = hear()
        argv = job["argv"]
    a = p.parse_args(argv)
    if (a.arm in TRAINED) != (a.train_seed is not None):
        p.error(f"--train-seed is required for {a.arm}" if a.arm in TRAINED else f"--train-seed is of ppo and ppo-ref, not of {a.arm}")
    if sys.flags.optimize:
        p.error("a run under -O or PYTHONOPTIMIZE is refused: every assert of the runner and of storegym would be off")
    if other := compiled_faults(a.arm):                          # in the episode's process too: it can load other files than this one
        p.error(f"this run of {a.arm} is refused: " + "; ".join(other))
    kind, run_id = os.environ.get("HARNESS_RUN_KIND") or None, os.environ.get("HARNESS_RUN_ID") or None
    if kind == "official" and (stale := stale_files()):          # in the episode's process too: its path can differ
        p.error(f"an official run is refused: the installed storegym differs from src/storegym in {', '.join(stale)}")
    mock = os.environ.get("HARNESS_MOCK") == "1"
    played = {"run_id": run_id, "kind": kind, "worlds": os.environ.get("HARNESS_WORLDS") or None, "campaign": a.campaign,
              "mock": mock, "ended": None, **({} if mock else {"arm": a.arm})}  # a mock run may carry any label, such as smoke
    sealed = played["worlds"] not in (None, "train", "dev")
    if job:
        if sealed and (faults := differences(ledger_record(run_id or ""), played)):  # started without the runner (D-0303)
            p.error(f"this episode of {a.arm} is refused: " + "; ".join(faults))
        say, raw = upward(), a.world[0].read_bytes()             # read once: what is hashed is what is played (protocol 5.1)
        world, digest = json.loads(raw), sha256(raw)
        secrets = {"the world file's path": str(a.world[0]), "the world file's sha256": digest, "the world ID": world["world_id"],
                   "the run ID": run_id}
        say(play(a.arm, world, a.seeds[0], kind=kind, run_id=run_id, campaign=a.campaign, given=job.get("given"),
                 world_sha256=digest, train_seed=a.train_seed, secrets=secrets, log=job["log"], again=job.get("again"),
                 up=(lambda msg: say(msg) or hear()) if a.arm in MODEL_ARMS else None,
                 checkpoint=(c := job.get("checkpoint")) and base64.b64decode(c)))
        return
    if not os.environ.get("HARNESS_RUN_DIR"):
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    run_dir, lab = Path(os.environ["HARNESS_RUN_DIR"]), lab_root()
    place, results = true_path(run_dir), true_path(lab / "results")  # a link counts as the folder it leads to
    own = place.parent == results                                # a run's own folder, not one inside it: what lands
    filed = ledger_record(place.name) if own else {}             # there is what the harness files under that run
    parts = [part.lower() for part in (*run_dir.parts, *place.parts)]  # the path given too; on a Mac, RESULTS opens results
    test = (not place.is_relative_to(results) and "results" not in parts and not sealed
            and (mock or a.arm not in MODEL_ARMS))               # all that plays without a record
    client, given, checkpoints, faults = None, None, {}, []
    if a.arm in MODEL_ARMS:
        from experiments.llm_client import Client, merge_result
        if a.cap_usd is None:
            p.error(f"--cap-usd is required for {a.arm} (D-0207)")
        path = os.environ.get("HARNESS_CONFIG") or p.error(f"{a.arm} needs ./h run exec --config <file>.json")
        raw = (ROOT / path).read_bytes()
        config = json.loads(raw)
        prompt = (ROOT / config["prompt"]).read_bytes()
        config["prompt_text"] = prompt.decode()
        given = {"config.json": raw.decode(), "prompt.md": config["prompt_text"]}
        played["config_sha"] = hashlib.sha256(raw).hexdigest()
        if filed.get("kind") == "official":
            faults = official_faults(a.arm, len(a.world) * len(a.seeds), path, config["prompt"], lab)
    if not test:
        faults = differences(filed, played) + faults
    if faults:
        p.error(f"this run of {a.arm} is refused: " + "; ".join(faults))
    if a.arm in TRAINED:                                         # after the ledger's word, since ppo-ref's world is read here
        files = {w: checkpoint_path(a.arm, a.train_seed, w) for w in a.world}
        if not test and (gone := [str(f.relative_to(ROOT)) for f in files.values() if not f.is_file()]):
            p.error(f"this run of {a.arm} is refused: no checkpoint at {', '.join(gone)}")
        checkpoints = {w: read_checkpoint(f, a.train_seed) for w, f in files.items() if f.is_file()}
        if filed.get("kind") == "official" and (faults := checkpoint_faults(a.arm, files.values(), lab)):
            p.error(f"this run of {a.arm} is refused: " + "; ".join(faults))
    if a.arm in MODEL_ARMS:
        client = Client(config["model"], cap_usd=a.cap_usd, **double,
                        **{k: config[k] for k in ("provider", "prices", "max_tokens", "params", "served")})
        merge_result(run_dir, llm_config=config, prompt_file_sha256=hashlib.sha256(prompt).hexdigest())
    traj = run_dir / "trajectories"
    if kind == "official":
        traj.mkdir()
    eps, todo = [], [{"world": str(w), "seed": s} for w in a.world for s in a.seeds]
    with open(run_dir / "episodes.jsonl", "x") as out:           # each episode on disk before the next starts
        for w in a.world:
            for s in a.seeds:
                if client:                                       # on disk before it starts, so a killed run shows it too
                    merge_result(run_dir, playing=todo[len(eps)], not_started=todo[len(eps) + 1:])
                d = episode(a.arm, w.resolve(), s, a.campaign, run_dir, client, given, a.train_seed, checkpoints.get(w))
                e = d["summary"]
                if kind == "official":                           # "xb": two episodes never share a file
                    with open(traj / f"{e['world_id']}__seed{e['eval_seed']}.npz", "xb") as f:
                        np.savez_compressed(f, **{k: np.asarray(v) for k, v in d["trajectory"].items()})
                if "process" in d:                               # these two first, so a run that dies leaves no record without them
                    with open(run_dir / "arm_process.jsonl", "a") as f:
                        f.write(json.dumps({"world_id": e["world_id"], "eval_seed": e["eval_seed"], **d["process"]}) + "\n")
                if "by_sku" in d:
                    with open(run_dir / "by_sku.jsonl", "a") as f:
                        f.write(json.dumps(d["by_sku"], allow_nan=False) + "\n")
                out.write(json.dumps(e, allow_nan=False) + "\n")
                out.flush()
                eps.append(e)
    result = {"metrics": {"episodes": len(eps), "store_days": sum(e["days_run"] for e in eps)},
              "arm": a.arm, "worlds": sorted({e["world_id"] for e in eps}), "seeds": a.seeds,
              "harness_seed": os.environ.get("HARNESS_SEED") or None,
              "note": "counts only; any score is computed from episodes.jsonl by analysis code (protocol 4.2)"}
    if client:
        merge_result(run_dir, **result, playing=None)            # beside the client's api_calls and cost_usd
    else:
        (run_dir / "result.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--arm-process"]:                       # not in main(), whose names a function it calls can read
        arm_process(sys.argv[2])
    else:
        main()
