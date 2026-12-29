"""Which official episodes enter the analysis: protocol 7.1 and 10.3 to 10.6, with D-0306 ("W n" is an item of
docs/review_responses/T3.7b-words.md) and D-0308 (V4, V17).

It reads what the caller names and nothing else: a ledger, the folder of the runs, a configuration, and the lists that
the configuration names. It prints no score. A file whose lines carry the key `constructed` is no evidence, and only a
test can have it read (D-0305).

A key is (arm, world ID, evaluation seed, training seed or None). The world ID alone tells the regime, the variant and
the shift (W6). A block is one of 10.3's six. An official run on no test or shift world belongs to none, and neither the
key nor the stops of 7.1 apply to it.

A block's list is a JSONL file, one line for each run: {label, arm, campaign, cmd (the words of the command), episodes:
[{world_file, world_id, eval_seed, train_seed, base_world_id, pricing_regime, variant, shift_family, shift_level}, ...]},
the episodes in the order in which the command plays them. A decision puts it on record: its `choice`, of which the
ledger keeps the first 400 characters, holds the file's sha256.

The configuration is one JSON object:
  lists          {block: [its list file, then each later version]}
  models         {arm that calls a model: {name, date, config, prompt}}, the last two the frozen sha256
  h1, h3, held   the models of H1, the comparisons of H3 (as "C3.1"), the family-directions of 4.3's held set ("d_L up")
  h3_descriptive the decision by which 10.9 has made H3 descriptive, or null
  decisions      [{id, stop, runs, episode, outcome (one of the three below), known (was a score known?), reason?}]. stop is the
                 number of one of 7.1's stops, "family", or "10.4" for a retry that is left out. One on stop 4 resolves nothing:
                 what covers a missing episode is in 7.1's own list
  stale          {run: the decision of 10.6}, read in the mode sensitivity too
  standing       {old run of episodes that a decision of 10.6 makes stale: the decision by which it stays an attempt (7.1)}
  reviewed       {10.6's decision: the number of the ledger event that is the last of its reviews}. The checks print a repair that is not named
  early          {new run that started before 10.6's decision or its review: {decision, seen: whether any of its scores or profits had been seen}} (7.1)
  set_aside      {official run whose file is gone or changed, or that is under a waiver of the harness: the decision by which 10.4 sets it aside}
  lost_remote    [{run_id, arm, campaign, worlds, cmd, decision}], remote runs that left no manifest
  cost_decision  T4.3's decision, which stands before the lists of tier1-v1; null only while `release` is given
  release        the decision by which Hari released tier1-v1 before T4.3's, if he did (10.1)
  corrected      {decision that a later closing note names in `after=`: whether it says that a score or a profit of the block had been read (10.3)}
  contradicted   {episode: the number of the integrity-auditor's note by which its runs show another cause than an earlier closing note gave it (10.3)}
  declined       {block: the number of Hari's signed note that he does not raise the cap (10.3)}
  family_reports {run that loaded worlds it did not declare: the number of the integrity-auditor's note on it (7.1)}
  test_worlds    {path: sha256} of every file under the test-worlds freeze, needed for such a run only
  training_runs  {training run: {code: the hash of its code or null, decision}}, for one that records no freeze of its arm or was made again by a decision (7.1)
  and for analysis/confirm.py: sensitivity_runs (the runs that hold 7.8's records), sensitivity ({H2 or H1: the decision that records
  its figures of 7.8, if no such run does}), p_llm (the pairs of P_LLM by T4.3's decision), cut ({family-direction that did not run:
  the decision}), markdowns (false if no perishable SKU has a price below list, 13.5), and counts {levels: [{family-direction: how
  many}, the decision of 8.2], shift_seeds: [how many, the decision of 8.7]}
  late_raise     {raise: Hari's decision to raise the cap once a test score was known, step: the second cost decision, pairs: those of the step that it gives with the
                 cap before the raise (0: cut 7), worlds: that step's worlds, subset: the decision that names them if they are not all on the lists, kept: the models
                 of h1 and h3: the comparisons of H3 that only the raise kept} (9.6). p_llm then stays the pairs that are played, and the list h3 above the old cap's
  above_bound    {episode whose profit is above the hindsight bound of its pair: the decision on it} (D-0345). One on a development world is "<episode> of <run>"
  above_bound_first_note  {episode that was above its bound on an item alone at a first closing note, and is not now: the decision on it}, for that note's copy (T3.7e, E47)
  fallback       the decision by which that bound takes the reference planner's place (4.5, 5.4), with fallback_words {words of a fixed sentence: what
                 the paper says instead}
  recount_models {"llm-v1" or "sft-v1": the number of the integrity-auditor's note on the days on which a fallback acted, counted again, or a decision}
  and for analysis/describe.py (D-0345, point 3; events 3496 to 3760), where each decision has to be in the ledger:
  recount        {"P_test", "S8", "S9" or "dev-v1": the same for the days on which an input of ppo was held, untrained or clipped}
  held_fault     {"S8", "P31", "P32", "P42" or "P45": {decision, cause: "the feature map" or "the runner", episodes}}, for episodes in which such a day was not
                 the expected one, or a policy did not play as without the change
  held_days      [the inputs that the design fixes and that moved on P_test, the decision] (4.3)
  normaliser     {decision, clip, epsilon, scales: {input: its structural scale}}, and c_run [{training seed: the inputs that never varied in its training}, the
                 decision], both T3.6's record
  versions       {campaign: [{arm: {name: the tree or configuration of that version}}, the decision]}, for an arm with two versions on development worlds
  attempts       {arm: {decision, hash (of attempt 0's file), attempt_0: its runs, stale: {run: decision}, no_attempt: {run: decision}}} (4.2)
  e_c_run        the official run of pilot-v1 in which analysis/pilot.py counted e_c on attempt 0's episodes there (10.1). Without it 13.5 gives no reason (T3.3e)
  recorded       {arm: {what: the decision that records it}}, for what 13.2 keeps out of the paper: S7's scores of a model arm, "store-days", "tokens" and
                 "attempts that only the second keep condition refused"
"""
import datetime as dt
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from itertools import pairwise, product
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from experiments import evaluate

ROOT = Path(__file__).resolve().parents[1]
PPO_SEEDS = tuple(range(100, 110))  # protocol 4.3
TRAIN_SEED = "--train-seed"  # the runner's argument for the training seed (T3.5a, D-0342)
FREE = ("--world", "--seeds", "--cap-usd")  # what stop 9 compares by itself and not word for word
LOADS = {"test": {"test"}, "shift": {"shift", "variant"}}  # env_spec 14.7; any other declaration loads OPEN
OPEN = {"train", "dev", "small"}
NOTES = {kind: causes for kind, (_, causes) in evaluate.KINDS.items()}  # the causes that each kind can have, as the runner has them (7.1)
OWN, REMOVED = "programming-error", "file-removed"  # the two causes in 10.3's closing note that 7.1 has a condition for
CAUSES = {c for causes in NOTES.values() for c in causes} | {"not-run", "other", REMOVED}  # of a closing note (W6)
COUNTS, UNUSED, MISSING = "the record counts", "the record is not used", "the episode is missing"  # W3, C3
# what the runner calls them (9.4, 10.4): 7.1's word for a reply under another name (event 4711), and the one that it wrote before T4.2e
FAILURES = {"provider outage": "an outage", "served-mismatch": "a served-model mismatch", "served-model mismatch": "a served-model mismatch"}
NO_HASH = "code hash not on file"
IDENTITY = ("arm", "campaign", "world_id", "declared_worlds", "world_family", "base_world_id", "shift_family", "shift_level",
            "variant", "eval_seed", "train_seed", "world_sha256", "privileged", "pricing_regime", "days_run")


class Refused(Exception):
    """The analysis stops here and writes nothing."""


def calls_model(arm):
    return arm.startswith(("llm-", "sft-"))


def one_episode(arm):
    """The arms that play one episode in each run (10.4)."""
    return calls_model(arm) or arm.startswith("pac-")


def block(campaign, arm):
    """10.3's block of a run, or None."""
    return {"tier1-v1": 2 if arm.startswith("pac-") else 1, "llm-v1": 3, "shift-v1": 5 if calls_model(arm) else 4,
            "sft-v1": 6}.get(campaign)


def expected_counts(levels=None, shift_seeds=None, p_llm=None):
    """The episodes that the protocol expects for each campaign, arm and pricing regime (4.1, 7.1, 8.8, 8.10; S8, S9). levels:
    {family-direction: how many}. What rests on a decision that is not given has no count here."""
    arms = {arm: len(PPO_SEEDS) if arm == "ppo" else 1 for arm in ("naive", "oracle", "hindsight", "heuristic", "pto", "ppo", "pac-A", "pac-B")}
    n = {("tier1-v1", arm, regime): 120 * seeds for arm, seeds in arms.items() for regime in ("free", "constrained")}
    n["tier1-v1", "oracle-list", "free"] = 120
    if levels and shift_seeds:
        n |= {("shift-v1", arm, "free"): (sum(levels.values()) * 12 * shift_seeds + 4 * 12 * 5) * seeds for arm, seeds in arms.items()}
        n |= {("shift-v1", "ppo-ref", "free"): len(levels) * 12 * shift_seeds * 3, **{("shift-v1", arm, "free"): 24 for arm in ("llm-A", "llm-A-practice")}}
    if p_llm:
        n |= {("llm-v1", arm, "free"): p_llm for arm in ("llm-A", "llm-A-practice", "llm-B", "llm-C")}
        n |= {("sft-v1", arm, "free"): p_llm for arm in ("sft-small", "sft-base")}
    return n


# ---------------------------------------------------------------------------------------------------- reading
def sha(file):
    with open(file, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def evidence(rows, file, constructed):
    if not constructed and any("constructed" in x for x in rows):
        raise Refused(f"{file} is constructed, so it is no evidence (D-0305)")
    return rows


def lines(file, constructed):
    """The objects of a JSONL file. A last line without its end was not finished, and is left out."""
    return evidence([json.loads(x) for x in Path(file).read_text().split("\n")[:-1] if x.strip()], file, constructed)


def split(cmd):
    """A command's words without FREE and their values, and the values of every option."""
    rest, options, name = [], {}, None
    for word in cmd:
        if word.startswith("--"):
            name, _, value = word.partition("=")
            options[name] = [value] if value else []
        elif name:
            options[name].append(word)
        if name not in FREE:
            rest.append(word)
    return rest, options


def show(key):
    arm, world, seed, train = key
    return f"{arm}/{world}/{seed}/{'-' if train is None else train}"


def parse_episode(text, arm=None):
    """`<world ID>/<evaluation seed>/<training seed, or ->`, with the arm in front in a closing note; or None."""
    if arm is None:
        arm, _, text = text.partition("/")
    m = re.fullmatch(r"([^/]+)/(\d+)/(\d+|-)", text)
    return m and (arm, m[1], int(m[2]), None if m[3] == "-" else int(m[3]))


@dataclass
class Run:
    start: dict
    seq: int                       # the place of its start in the ledger
    began: str                     # the ledger's time stamp or, for an imported run, the time in its run ID (W3)
    imported: bool = False
    lost: str | None = None        # the decision that names a remote run which left no manifest (2874, 10)
    end: dict | None = None
    end_seq: int | None = None
    ended: str | None = None       # when it ended, on the same clock as `began`
    episodes: list = field(default_factory=list)  # (world file, key) in the order of its command
    records: dict = field(default_factory=dict)   # key: a finished record, in whatever run
    skus: dict = field(default_factory=dict)      # key: its line of by_sku.jsonl
    folder: Path | None = None
    played: bool = False           # it has an episodes.jsonl
    result: dict | None = None
    sealed: bool = False           # it is on a test or shift world
    stale: str | None = None       # the decision of 10.6
    aside: str | None = None       # the decision by which 10.4 sets it aside
    waived: str | None = None      # the reason of a waiver of the harness
    early: dict | None = None      # `early`'s entry: it started before the decision on a repair or its review, and is set aside (7.1)
    tried: list = field(default_factory=list)     # the keys it was an attempt at
    note: object = None            # the note that counts for it

    id = property(lambda s: s.start["run_id"])
    arm = property(lambda s: s.start["arm"])
    campaign = property(lambda s: s.start["campaign"])
    home = property(lambda s: block(s.campaign, s.arm) if s.sealed else None)  # its block, or None
    ok = property(lambda s: s.end is not None and s.end["exit"] == 0)
    status = property(lambda s: "ok" if s.ok else "failed" if s.end else "no end")
    order = property(lambda s: (s.began, s.seq))
    keys = property(lambda s: [k for _, k in s.episodes])
    budget_stop = property(lambda s: bool(((s.result or {}).get("llm") or {}).get("budget_stop")))  # the guard's refusal of a start shows as one too
    sets_variable = property(lambda s: bool(re.search(r"\bHARNESS_\w*\s*=", " ".join(s.start["cmd"]))))

    def follows(self, event):
        """Whether the run started after a ledger event. One that was made elsewhere has to pass on both clocks: the time in its run
        ID is later than the event's, and it was imported after the event was filed (7.1). A lost one has no import."""
        return (bool(self.lost) or event["seq"] < self.seq) and (not self.imported or event["ts"] < self.began)

    def ended_before(self, event):
        return self.ended < event["ts"] if self.imported else self.end_seq < event["seq"]


@dataclass
class Log:
    events: list
    runs: dict                     # official runs by ID, in the order in which they started
    config: dict
    versions: dict                 # block: [(decision event, {key: line})], the versions of its list on record
    hashes: dict                   # block: the sha256 of its list as it stands
    listed: dict                   # key: (block, place of its line, world file)
    lines: dict                    # block: the lines of its list as it stands
    sealed: tuple                  # the paths frozen as test-worlds
    first: bool = False            # it is the ledger as it stood at a first closing note (10.3)
    folder: Path = None            # of the runs
    last = property(lambda s: (s.events[-1]["seq"], s.events[-1]["hash"]))

    def of(self, kind, actor=None):
        return [e for e in self.events if e["type"] == kind and actor in (None, e["actor"])]

    def decision(self, name):
        found = [e for e in self.of("decision") if e["data"]["id"] == name]
        if not found:
            raise Refused(f"the configuration names {name}, which is not a decision in the ledger")
        return found[0]

    @property
    def release(self):
        """The decision by which Hari released tier1-v1 before T4.3's decision, or None (7.1, 10.1)."""
        cost, release = (self.config.get(x) and self.decision(self.config[x]) for x in ("cost_decision", "release"))
        return release if release and (not cost or release["seq"] < cost["seq"]) else None


def load(ledger, runs, config, until=None, constructed=False):
    """Everything that 7.1 reads. until: the analysis run's own ID; nothing after its start is seen."""
    evidence([config], "the configuration", constructed)
    events = lines(ledger, constructed)
    if until:
        ends = [i for i, e in enumerate(events) if e["type"] == "run_start" and e["data"]["run_id"] == until]
        if not ends:
            raise Refused(f"the ledger holds no start of {until}, the analysis run itself")
        events = events[:ends[0] + 1]
    log = Log(events, {}, config, {}, {}, {}, {},
              tuple(p for e in events if e["type"] == "freeze" and e["data"]["name"] == "test-worlds" for p in e["data"]["paths"]), folder=Path(runs))
    read_lists(log, constructed)
    read_runs(log, Path(runs), constructed)
    one_identity(log)
    return log


def read_lists(log, constructed):
    """W3 (2874, 11): one file for each block, on record by its sha256 in a decision, and no line removed or altered."""
    for name, files in log.config["lists"].items():
        b, earlier = int(name), []
        for file in files:
            rows, digest = lines(file, constructed), sha(file)
            on_record = [e for e in log.of("decision") if digest in e["data"]["choice"]]
            if not on_record:
                raise Refused(f"the sha256 of {file} stands in no decision (7.1)")
            if gone := [x["label"] for x in earlier if x not in rows]:
                raise Refused(f"{file} removes or alters the line {gone[0]} of block {b}'s list, which nothing allows (7.1)")
            keys = {}
            for x in rows:
                options = split(x["cmd"])[1]
                named = [(e["world_file"], (x["arm"], e["world_id"], e["eval_seed"], e["train_seed"])) for e in x["episodes"]]
                told = [(w, s) for w in options.get("--world", []) for s in options.get("--seeds", [])]
                if block(x["campaign"], x["arm"]) != b or told != [(w, str(k[2])) for w, k in named]:
                    raise Refused(f"the line {x['label']} of {file} is of another block, or its command plays other episodes than it names")
                for _, k in named:
                    if k in keys:
                        raise Refused(f"{show(k)} stands on two lines of {file}")
                    keys[k] = x
            log.versions.setdefault(b, []).append((on_record[0], keys))
            log.hashes[b], log.lines[b], earlier = digest, rows, rows
        for i, x in enumerate(earlier):
            log.listed |= {(x["arm"], e["world_id"], e["eval_seed"], e["train_seed"]): (b, i, e["world_file"]) for e in x["episodes"]}
    cost = log.config.get("cost_decision") and log.decision(log.config["cost_decision"])
    for b in sorted({1, 2} & log.versions.keys()):  # F15
        if not (cost and cost["seq"] < log.versions[b][0][0]["seq"] or b == 1 and log.release):
            raise Refused(f"the list of block {b} is on record without T4.3's decision before it (7.1)")


def started(events):
    """{run ID: the run and its end}, of every kind, by the ledger alone."""
    runs = {}
    for e in events:
        d = e["data"]
        if e["type"] == "run_start":
            away = bool(d.get("imported"))
            runs[d["run_id"]] = Run(d, e["seq"], in_id(d["run_id"]) if away else e["ts"], away)
        elif e["type"] == "run_end" and d["run_id"] in runs:
            run = runs[d["run_id"]]
            run.end, run.end_seq, run.ended = d, e["seq"], e["ts"]
            if run.imported:
                run.ended = f"{dt.datetime.strptime(run.began, '%Y-%m-%dT%H:%M:%SZ') + dt.timedelta(seconds=d['seconds']):%Y-%m-%dT%H:%M:%SZ}"
    return runs


def read_runs(log, folder, constructed):
    worlds = {file: k[1] for k, (_, _, file) in log.listed.items()}
    log.runs |= {name: run for name, run in started(log.events).items() if run.start["kind"] == "official"}
    for d in log.config["lost_remote"]:
        log.runs[d["run_id"]] = Run({**d, "kind": "official", "freezes": {}}, 0, in_id(d["run_id"]), True, lost=d["decision"])
    for run in log.runs.values():
        options = split(run.start["cmd"])[1]
        train = int(options[TRAIN_SEED][0]) if options.get(TRAIN_SEED) else None
        run.episodes = [(w, (run.arm, worlds.get(w, Path(w).stem), int(s), train))
                        for w in options.get("--world", []) for s in options.get("--seeds", [])]
        run.folder = folder / run.id
        if (run.folder / "episodes.jsonl").is_file():
            run.played = True
            run.records = {(run.arm, *place(r)): r for r in lines(run.folder / "episodes.jsonl", constructed)}
        if (run.folder / "by_sku.jsonl").is_file():
            run.skus = {(run.arm, *place(r)): r for r in lines(run.folder / "by_sku.jsonl", constructed)}
        if (run.folder / "result.json").is_file():
            run.result = evidence([json.loads((run.folder / "result.json").read_text())], run.folder / "result.json", constructed)[0]
        run.sealed = on_sealed(run, log)
        everything = run.lost or not run.played and (run.end is None or not run.folder.is_dir() or shows_a_day(run))
        run.tried = run.keys if everything else list(run.records)
        if not everything and not run.ok and run.played:
            run.tried += [k for k in run.keys if k not in run.records][:1]
    log.runs = dict(sorted(log.runs.items(), key=lambda x: x[1].order))
    for name, d in log.config.get("set_aside", {}).items():
        if name not in log.runs:
            raise Refused(f"the configuration sets aside {name}, which is no official run in the ledger")
        log.decision(d)
        log.runs[name].aside = d
    for e in log.of("waive"):
        if e["data"]["finding"] in log.runs:
            log.runs[e["data"]["finding"]].waived = e["data"]["reason"]
    for run in log.runs.values():
        if run.lost and any(not r.follows(log.decision(run.lost)) for r in log.runs.values()
                            if r.order > run.order and r.arm == run.arm and set(r.keys) & set(run.keys)):
            raise Refused(f"{run.lost} names the lost run {run.id}, but was filed after a new run of its episodes (7.1)")
    afresh(log)


def shows_a_day(run):
    """Whether a run that ended without an episodes.jsonl played a day all the same: the ledger has such a file of it, a call log or a file of the days, or its own
    files show one, as the runner reads them (D-0539, D-0544, D-0545)."""
    files = {"episodes.jsonl", evaluate.LOG, *(evaluate.days_name(*k[1:3]) for k in run.keys)}
    return not files.isdisjoint(run.end["files"]) or any(evaluate.Past.shows(SimpleNamespace(results=run.folder.parent), run, f) for f in files)


def on_sealed(run, log):
    """Whether a run is on a test or shift world: by its entry in the ledger, its command, a list or its records (7.1, stops 9 and 10)."""
    return (run.start["worlds"] in LOADS or any(k in log.listed for k in run.keys)
            or any(Path(w).is_relative_to(p) for w, _ in run.episodes for p in log.sealed)
            or any(r["world_family"] in ("test", "shift", "variant") for r in run.records.values()))


def afresh(log):
    """10.6 and 7.1, by arm: the runs that a decision makes stale are attempts no more, and those that started after it are counted
    afresh. Another run of the arm is an old one if it records the same freezes as a stale run, or was lost and records none. Then the
    configuration has to name it too, if it holds an episode of theirs. Otherwise it is a new run that started before the decision or its review, and
    nothing of the arm is counted afresh unless a decision sets that run aside (`early`)."""
    stale, standing, set_aside = log.config["stale"], log.config.get("standing", {}), log.config.get("early", {})
    reviews = {d: next((e for e in log.events if e["seq"] == n and e["type"] in ("review", "note") and e["actor"] != log.decision(d)["actor"]), None)
               for d, n in log.config.get("reviewed", {}).items()}
    if none := [d for d, e in reviews.items() if not e]:
        raise Refused(f"`reviewed` gives {none[0]} an event that is no review or note of somebody else than its author")
    for name, d in (*stale.items(), *standing.items()):
        if name not in log.runs or name in stale and name in standing:
            raise Refused(f"the configuration calls {name} stale or standing, which is no official run in the ledger, or calls it both")
        log.decision(d)

    def trees(run):
        return [run.start["freezes"].get(x) for x in ("sim", "test-worlds", f"arm:{run.arm}")]
    for arm, d in dict.fromkeys((log.runs[name].arm, d) for name, d in stale.items()):
        gone, early = [log.runs[name] for name, by in stale.items() if by == d and log.runs[name].arm == arm], False
        for run in log.runs.values():
            if run.arm != arm or not run.sealed or run.id in stale or all(run.follows(e) for e in (log.decision(d), reviews.get(d)) if e):
                continue
            if not run.lost and trees(run) not in map(trees, gone):
                run.early = set_aside.get(run.id)
                early = early or not run.early
            elif run.id not in standing and any(set(run.keys) & set(r.keys) for r in gone):
                raise Refused(f"{run.id} is an old run of episodes that {d} makes stale, and the configuration names it neither as stale nor as standing (7.1)")
        for run in gone if not early else ():
            run.stale = d
    for name, x in set_aside.items():
        if not (run := log.runs.get(name)) or not run.early:
            raise Refused(f"`early` names {name}, which is no new run that started too early (7.1)")
        log.decision(x["decision"])
        if not isinstance(x.get("seen"), bool):
            raise Refused(f"`early` does not say whether any score or profit of {name} had been seen (7.1)")
        if what := files_differ(run, []):
            raise Refused(f"{name}, which started too early: {what}")


def in_id(run_id):
    return re.sub(r"R-(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d)-.*", r"\1-\2-\3T\4:\5:\6Z", run_id)


def place(record):
    return record["world_id"], record["eval_seed"], record["train_seed"]


def one_identity(log):
    """W6: one world ID, one base world, regime, variant and shift, in the lists and in the records."""
    seen, runs = {}, [run for run in log.runs.values() if run.sealed]
    told = [e for rows in log.lines.values() for x in rows for e in x["episodes"]]
    for e in told + [r for run in runs for r in run.records.values()]:
        what = [e[k] for k in ("base_world_id", "pricing_regime", "variant", "shift_family", "shift_level")]
        if seen.setdefault(e["world_id"], what) != what:
            raise Refused(f"the world ID {e['world_id']} comes with two regimes, variants, shifts or base worlds: {seen[e['world_id']]}, {what}")
    files = {}
    for r in [r for run in runs if not run.stale for r in run.records.values() if r.get("world_sha256")]:
        if files.setdefault(r["world_id"], r["world_sha256"]) != r["world_sha256"]:
            raise Refused(f"the world ID {r['world_id']} comes with two values of world_sha256 in runs that are not stale")


# ------------------------------------------------------------------------------------------------------ notes
@dataclass
class Note:
    event: dict
    kind: str
    failed: str
    keys: list                     # the episodes it holds
    cause: str
    shown: str
    files: dict                    # the hashes it gives; empty if it says ledger or lost
    broke: tuple | None = None
    decision: str | None = None    # on the cause, from an episode's second failure on (10.4)
    lost: int | None = None        # the first day that counts as lost, 0 for files=lost, or None
    serves: str | None = None      # the run it counts for
    why_not: str | None = None     # why it counts for none


def read_note(event, log):
    """A note in 7.1's form as the runner reads it, on a run of its arm, or None."""
    n = evaluate.read_note(event)
    run = n and log.runs.get(n.failed)
    if not run or n.arm != run.arm:
        return None
    left_out = [parse_episode(x, run.arm) for x in n.but]
    broke = parse_episode(n.names, run.arm) if n.field == "broke" else None
    told = [e for e in log.of(n.field) if e["data"]["id"] == n.names and e["seq"] < event["seq"]] if n.field in ("answer", "decision") else []
    if n.field == "answer":
        told = [e for e in told if e["actor"] == "hari" or "signed" in e["data"]]
    if not set(left_out) <= set(run.keys) or n.field in ("answer", "decision") and not told:
        return None
    if n.field == "broke" and (broke not in run.tried or broke in run.records):
        return None
    return Note(event, n.kind, run.id, [k for k in run.keys if k not in left_out], n.cause, re.search(r"shown=(\S+)", event["data"]["text"])[1], n.hashes, broke,
                n.names if n.field == "decision" else None, n.lost)


def serve(notes, log, holders):
    """W3: which later run each note counts for. holders: for each key, the arm's runs that hold it and were attempts. A note with files=lost that serves none is
    a statement on its run (D-0542, D-0544)."""
    replays = {n.failed for n in notes if n.kind != "RETRY 10.4"}  # what failed there is no failure under 10.4

    def fell(run):
        return {k for k in run.tried if k not in run.records}

    def again(run):
        """Whether an episode at which the run failed had failed before."""
        return any(r.order < run.order and not r.ok and r.id not in replays and k in fell(r) for k in fell(run) for r in holders[k])
    for n in notes:
        cited = log.runs[n.failed]
        run = next((r for r in log.runs.values() if r.arm == cited.arm and r.follows(n.event) and r.tried
                    and not r.stale and r.order > cited.order and set(r.keys) == set(n.keys)), None)
        if run is None:
            n.why_not = "no later run that was an attempt holds exactly its episodes"
        elif cited.stale:
            n.why_not = "the run it cites is stale"
        elif cited.end and (cited.ok or not cited.ended_before(n.event)):
            n.why_not = "the run it cites had not failed when it was filed"
        elif any([r for r in holders[k] if r.order < run.order][-1:] != [cited] for k in run.keys):
            n.why_not = "the run it cites is not the latest earlier run of one of its episodes"
        elif n.kind == "RETRY 10.4" and not n.decision and again(cited):
            n.why_not = "it cites the second failure of an episode, or a later one, and names no decision (10.4)"
        else:
            if run.note:
                run.note.serves, run.note.why_not = None, "a later note on the same run counts"
            n.serves, run.note = run.id, n
        if n.lost is not None and n.why_not and n.why_not.startswith(("no later run", "the run it cites is not the latest")):
            n.why_not = "a statement that files of the run are lost, which serves no retry"


@dataclass
class Closing:
    event: dict
    listed: str
    said: dict                     # key: (cause, decision or None), for every episode it excuses
    after: str | None              # the decision that says what a later note corrects


def read_closing(event, blocks):
    """(block, note) in 10.3's form, or None."""
    m = re.fullmatch(r"CLOSED (\d) \| list=([0-9a-f]{64}) \| excused=(\S+)(?: \| after=(\S*))?", event["data"]["text"].split("\n")[0])
    if not m or int(m[1]) not in blocks:
        return None
    said = {}
    for item in [] if m[3] == "none" else m[3].split(","):
        name, _, cause = item.rpartition(":")
        cause, _, decision = cause.partition("+")
        k = parse_episode(name)
        if not k or cause not in CAUSES or decision and not re.fullmatch(r"D-\d+", decision) or cause in ("other", REMOVED) and not decision:
            return None
        said[k] = (cause, decision or None)
    return int(m[1]), Closing(event, m[2], said, m[4])


def closing_notes(log, blocks):
    """{block: its closing notes, in order}."""
    out = defaultdict(list)
    for e in log.of("note", "integrity-auditor"):
        if found := read_closing(e, blocks):
            out[found[0]].append(found[1])
    return out


def recount(log, what, entry, after, groups):
    """D-0345, point 3: whether a second count of what an arm's process had counted about itself is on file. entry: the number of the integrity-auditor's
    note, or a decision. after: the event that it has to follow, and what that is. groups: the note has to name a run of each. An entry that does not hold is
    refused, but for the state under a first closing note, for which it was not written."""
    seq, words = after
    if isinstance(entry, str):
        event, left = log.decision(entry), []
    elif event := next((e for e in log.of("note", "integrity-auditor") if e["seq"] == entry), None):
        left = [g for g in groups if g and not any(run in event["data"]["text"] for run in g)]
    if event is None:
        bad = "is no note of the integrity-auditor"
    elif event["seq"] < seq:
        bad = f"is older than {words}"
    elif left:
        bad = f"does not name {min(left[0])}" + (f" or another of its {len(left[0])} runs" if len(left[0]) > 1 else "")
    else:
        return True
    if log.first:
        return False
    raise Refused(f"the recount of {what}: {entry} {bad} (D-0345, point 3)")


def at_first_closing(log, blocks):
    """10.3: the ledger as it stood at the first closing note of each of these blocks that has more than one, or None if none has."""
    first = {b: notes[0] for b, notes in closing_notes(log, blocks).items() if len(notes) > 1}
    return at_closing(log, blocks, first) if first else None


def at_closing(log, blocks, chosen):
    """The ledger as it stood at one closing note of each block in chosen, {block: that note}. For such a block its later runs, notes and decisions are left
    out. A list that was extended since is not put back: the note's hash is then not the list's, and the block counts as not closed."""
    ends = {b: note.event["seq"] for b, note in chosen.items()}

    def late(event, b):
        return b in ends and event["seq"] > ends[b]

    def of(event):
        """The block that a note is about, if it is one of 7.1's or 10.3's."""
        note, closing = read_note(event, log), event["actor"] == "integrity-auditor" and read_closing(event, blocks)
        return log.runs[note.failed].home if note else closing[0] if closing else None
    first = {b: next(e for e in log.events if e["seq"] == seq) for b, seq in ends.items()}
    runs = {name: replace(r, note=None, **{by: None if (d := getattr(r, by)) and late(log.decision(d), r.home) else d for by in ("stale", "aside")})
            for name, r in log.runs.items() if r.home not in first or not r.follows(first[r.home])}
    told = [d for d in log.config["decisions"] if not late(log.decision(d["id"]), log.listed.get(parse_episode(d["episode"]), (None,))[0])]
    return replace(log, events=[e for e in log.events if e["type"] != "note" or not late(e, of(e))], runs=runs, config=log.config | {"decisions": told}, first=True)


def had_been_read(log, b, later):
    """10.3: whether a score or a profit of the block had been read before this closing note: by the decision that it names, as `corrected` has it, or by the
    ledger, if an analysis run that gives them had begun before it and did not refuse (U2, U10)."""
    if log.config.get("corrected", {}).get(later.after, True):
        return True
    ends = {e["data"]["run_id"]: e["data"] for e in log.of("run_end")}

    def refused(run):
        file, end = log.folder / run / "stdout.log", ends.get(run)
        if not end or not end["exit"] or not file.is_file() or end["files"].get("stdout.log", {}).get("sha") != sha(file):
            return False
        return ([x for x in file.read_text(errors="replace").splitlines() if x.strip()] or [""])[-1].startswith("refused: ")

    def reads(d):
        return (d["kind"] == "analysis" and any(i in log.runs and log.runs[i].home == b for i in d["inputs"])
                and ("analysis.confirm", "checks") not in pairwise(d["cmd"]) and not refused(d["run_id"]))
    return any(e["seq"] < later.event["seq"] and reads(e["data"]) for e in log.of("run_start"))


@dataclass
class Under:
    """The checked records under one combination of closing notes that counts (10.3)."""
    notes: dict                    # block: (the earlier note, why it has no outcome of its own, so that only its entries bind; or None)
    checked: object
    by: list                       # the decisions that say what was corrected


def binding(c, b):
    """[(an earlier closing note of the block that binds, why it has no outcome of its own or None, the decision on its correction)]. One that was corrected
    before anything of the block had been read binds nothing. Of one before the last reopening by 10.6 only entries bind."""
    log, out = c.log, []
    notes = closing_notes(log, (b,))[b]
    reopened = max((log.decision(d)["seq"] for name, d in log.config["stale"].items()
                    if (r := log.runs[name]).home == b or any(log.listed.get(k, (None,))[0] == b for k in r.keys)), default=0)
    for note, later in pairwise(notes):
        if had_been_read(log, b, later):
            why = "a repair under 10.6 reopened the block after it" if note.event["seq"] < reopened else None
            if not why:
                then = check(at_closing(log, tuple(c.closed), {b: note}), (b,))
                why = then.closed[b] or then.open and f"stop {then.open[0]['stop']} at {', '.join(then.open[0]['episodes'])}: {then.open[0]['what']}" or None
            out.append((note, why, later.after))
    return out


def entries(c, b, note):
    """10.3: the entries of a closing note without an outcome that still bind: those that differ from the last note's, unless the runs of the episode show another
    cause, by the integrity-auditor's note in `contradicted`, or a completed episode that counts, or 10.6 made a run of it stale. Nothing of this contradicts
    a removed file."""
    last, contradicted = closing_notes(c.log, (b,))[b][-1].said, c.log.config.get("contradicted", {})
    stale, out = {k for r in c.stale if c.log.decision(r.stale)["seq"] > note.event["seq"] for k in r.keys}, {}
    for k, (cause, decision) in note.said.items():
        if k not in c.log.listed or cause == last.get(k, (None,))[0] or k in stale:
            continue
        if show(k) in contradicted:
            if cause == REMOVED:
                raise Refused(f"`contradicted` names {show(k)}, whose cause was file-removed, and only 10.4's search can contradict that (10.3)")
            if not any(e["seq"] == contradicted[show(k)] for e in c.log.of("note", "integrity-auditor")):
                raise Refused(f"`contradicted` gives {show(k)} an event that is no note of the integrity-auditor (10.3)")
        elif k not in c.records or cause == REMOVED:
            out[k] = (cause, decision)
    return out


def under_notes(c, found):
    """10.3: [Under for every combination of one closing note from each of these blocks], that of the last notes left out. found: {block: its earlier notes that
    bind, as binding() has them}."""
    options = {b: [(n, why, by) for n, why, by in some if not why or entries(c, b, n)] for b, some in found.items()}
    out = []
    for pick in product(*([*some, None] for some in options.values())):
        chosen = {b: x for b, x in zip(options, pick, strict=True) if x}
        if chosen:
            whole = {b: n for b, (n, why, _) in chosen.items() if not why}
            then = check(at_closing(c.log, tuple(c.closed), whole), tuple(c.closed)) if whole else c
            put = {k: x for b, (n, why, _) in chosen.items() if why for k, x in entries(c, b, n).items()}
            on_file = {k: results_on_file(then, then.attempts.get(k, [])) for k, (cause, _) in put.items() if cause == REMOVED}
            out.append(Under({b: (n, why) for b, (n, why, _) in chosen.items()}, replace(
                then, records={k: r for k, r in then.records.items() if k not in put}, missing=then.missing | put,
                on_file={k: r for k, r in then.on_file.items() if k not in put} | on_file), list(dict.fromkeys(by for *_, by in chosen.values()))))
    return out


# ----------------------------------------------------------------------------------------------- 7.1's checks
@dataclass
class Checked:
    open: list = field(default_factory=list)       # stops of the blocks read, or of an official run of no block
    resolved: list = field(default_factory=list)   # the same, with the decision that resolves them
    listed: list = field(default_factory=list)     # cases of other blocks, which stop nothing
    records: dict = field(default_factory=dict)    # key: the record that counts, in the blocks read
    missing: dict = field(default_factory=dict)    # key: (cause or None, decision or None), in the blocks read
    closed: dict = field(default_factory=dict)     # block read: None, or why it is not closed
    attempts: dict = field(default_factory=dict)   # key: its attempts, in order
    on_file: dict = field(default_factory=dict)    # key of a missing episode: its records that are still on file with their hash (7.1, 10.4)
    notes: list = field(default_factory=list)
    stale: list = field(default_factory=list)
    early: list = field(default_factory=list)      # (key, its finished record, its run) of the runs that started before a repair was reviewed, in the blocks read
    deviations: list = field(default_factory=list)  # declared family, W19
    time_limit: list = field(default_factory=list)  # 10.4's exception for hindsight
    extra: list = field(default_factory=list)      # finished records of an episode that is on no list
    out_of_order: list = field(default_factory=list)  # W22
    log: Log = None


def check(log, blocks):
    """7.1's checks on the blocks that an analysis run reads. It prints no score, and its texts hold no value."""
    c, blocks = Checked(log=log), tuple(blocks)
    c.stale = [r for r in log.runs.values() if r.stale]
    c.early = [(k, x, r) for r in log.runs.values() if r.early and r.ok for k, x in r.records.items() if log.listed.get(k, (None,))[0] in blocks]
    live = [r for r in log.runs.values() if r.sealed and not r.stale and not r.early]
    holders, tries = defaultdict(list), defaultdict(list)
    for run in live:
        for k in dict.fromkeys(run.keys if run.tried else []):
            holders[k].append(run)
        for k in run.tried:
            tries[k].append({"run": run, "record": run.records.get(k), "refused": None})
    c.attempts = dict(tries)
    c.notes = [n for e in log.of("note") if (n := read_note(e, log)) and log.runs[n.failed].sealed]
    serve(c.notes, log, holders)
    on_run = defaultdict(list)
    for n in c.notes:
        on_run[n.failed].append(n)
    closings = closing_notes(log, range(1, 7))

    found = []  # every case: one stop, one episode

    def stop(number, k, what, runs=(), home=None):
        of_runs = {r.home for r in runs}
        homes = {log.listed[k][0]} if k in log.listed else of_runs or {home}
        found.append({"stop": number, "episodes": [show(k)], "runs": [r.id for r in runs], "what": what, "decision": None,
                      "blocks": homes | ({None} & of_runs)})  # a run of no block is always read (2874, 12)

    for k, tried in tries.items():
        of_key(k, tried, log, closings, stop, c, on_run)
    for n in c.notes:
        if n.kind == "REPLAY 10.5" and not log.runs[n.failed].budget_stop:
            stop(2, n.keys[0], "the run cited under 10.5 shows no budget stop", [log.runs[n.failed]])
    counting = {k: next((t for t in tried if completed(t) and not t["refused"]), None) for k, tried in tries.items()}
    of_runs(live, log, counting, on_run, stop, found, c)
    apply(found, log, counting)
    for k, (b, _, _) in log.listed.items():
        if not counting.get(k):
            without_record(k, b, tries.get(k, []), closings[b], on_run, log, stop, found, c, b in blocks)
    seeds_of_ppo(log, blocks, counting, stop)
    apply(found, log, counting)

    for case in found:
        of_read = None in case["blocks"] or case["blocks"] & set(blocks)
        (c.resolved if case["decision"] else c.open if of_read else c.listed).append(case)
    c.records = {k: t["record"] for k, t in counting.items() if t and k in log.listed and log.listed[k][0] in blocks}
    c.extra = [(show(k), t["run"].id, t["run"].status) for k, tried in tries.items() if k not in log.listed for t in tried if t["record"]]
    c.closed = {b: why_open(b, closings[b], c, log) for b in blocks}
    c.out_of_order = out_of_order(log, live)
    return c


def completed(attempt):
    """A finished record of a run that the harness records as ok, and that is neither set aside nor under a waiver (10.4)."""
    return attempt["record"] is not None and attempt["run"].ok and not attempt["run"].aside and attempt["run"].waived is None


def draws_anew(k, run, on_run):
    """10.4: whether this failure of the run at an episode counts, by the last note that cites it, or None if none does: a served-model mismatch, or the days of an
    arm that calls a model or of policy-as-code that are lost. An own error is the arm's result, and counts too."""
    if not on_run[run.id]:
        return None
    n = on_run[run.id][-1]
    return n.cause == "served-mismatch" or n.broke == k or one_episode(run.arm) and n.lost is not None


def of_key(k, tried, log, closings, stop, c, on_run):
    """Stops 1, 3, 8 and 11, for the attempts at one key. A run that is set aside is out of the count: the first run after the decision takes its place without a
    note, and has to agree with what of it is still on file (10.4)."""
    done, aside = False, [t for t in tried if t["run"].aside]
    tried = [t for t in tried if not t["run"].aside]
    for t in tried:
        if t["run"].waived is not None:
            stop("waiver", k, "a run under a waiver of the harness does not count, and no decision of 10.4 names it", [t["run"]])
    for i, t in enumerate(tried):
        run = t["run"]
        if done:
            t["refused"] = "the key already had a completed episode"
        elif early := next((a["run"] for a in aside if a["run"].order < run.order and not run.follows(log.decision(a["run"].aside))), None):
            t["refused"] = f"it started before the decision that sets {early.id} aside"
        elif i and not (run.note and k != run.note.broke):
            t["refused"] = "an attempt after the first without a note that counts"
        if t["refused"]:
            stop(1, k, t["refused"], [run])
        done = done or completed(t)
        shut = [x.event for x in closings[log.listed[k][0]] if run.follows(x.event)] if k in log.listed else []
        again = [log.decision(s.stale) for s in c.stale if k in s.tried and s.order < run.order]
        again += [log.decision(a["run"].aside) for a in aside if a["run"].order < run.order]
        if shut and not any(shut[-1]["seq"] < d["seq"] and run.follows(d) for d in again):
            stop(11, k, "an attempt after the block's closing note", [run])
    single = one_episode(k[0])
    # a budget stop is left out unless its days are lost, a failure if its note shows one that 10.4 does not count, and an arm whose answers repeat has none that does
    counted = [t for t in tried if (single if t["record"] else draws_anew(k, t["run"], on_run) if on_run[t["run"].id] else single and not t["run"].budget_stop)]
    if len(counted) > 2:
        stop(3, k, f"{len(counted)} attempts that {'did not end in a budget stop' if single else 'did not finish'}, those apart that 10.4 does not count",
             [t["run"] for t in tried])
    finished = [t for t in tried if t["record"]]
    for t in finished[1:] if not single else []:
        what, limit = differences(finished[0]["run"], t["run"], k)
        if what:
            stop(8, k, what, [finished[0]["run"], t["run"]])
        elif limit:
            c.time_limit.append({"episode": show(k), "skus": limit, "runs": [finished[0]["run"].id, t["run"].id]})
    for a in aside:
        for t in finished if results_on_file(c, [a]) else []:
            if a["run"].order < t["run"].order and (what := differences(a["run"], t["run"], k, replaced=True)[0]):
                stop(8, k, what, [a["run"], t["run"]])


def of_runs(live, log, counting, on_run, stop, found, c):
    """Stops 5, 6, 7, 9 and 10, and the declared family (W19), for each run."""
    used = [t["run"] for t in counting.values() if t]
    trees = {}
    for run in used:
        trees.setdefault(run.arm, run.start["freezes"].get(f"arm:{run.arm}"))
    for run in (r for r in live if not r.aside):  # the decision that sets a run aside resolves the stops that name it, and none of its records counts (10.4)
        def fault(number, what, run=run):
            for k in run.tried or run.keys or [(run.arm, "-", 0, None)]:
                stop(number, k, what, [run])
        records, frozen = list(run.records.values()), log.config["models"].get(run.arm)
        told = split(run.start["cmd"])[1].get("--arm", [run.arm])
        if any(r["arm"] != run.arm for r in records) or told != [run.arm]:
            fault(5, "its arm in the ledger is not its record's")
        if calls_model(run.arm):
            prompt = (run.result or {}).get("prompt_file_sha256", frozen and frozen["prompt"])
            if not frozen or run.start["config_sha"] != frozen["config"] or prompt != frozen["prompt"]:
                fault(6, "its configuration or prompt is not the frozen one")
            if run.start.get("mock") or (run.ok or run.result) and ((run.result or {}).get("llm") or {}).get("mock") is not False:
                fault(7, "it does not record a live model")
        families = {r["world_family"] for r in records}
        if run.sets_variable:
            fault(9, "its command sets a HARNESS_ variable")
        if not run.lost:
            for what in filter(None, (off_list(run, log, c.notes), files_differ(run, on_run[run.id]))):
                fault(9, what)
            tree = run.start["freezes"].get(f"arm:{run.arm}")
            if tree is None or tree != trees.get(run.arm, tree):
                fault(10, f"it records no freeze arm:{run.arm}" if tree is None else f"arm:{run.arm} is not the tree of the arm's other runs")
        declared = run.start["worlds"]
        if not all(r.get("world_sha256") for r in records):
            fault("family", "a record without world_sha256, so the file that it played cannot be told")
        elif not families <= LOADS.get(declared, OPEN):
            what = f"declared {declared}, loaded {', '.join(sorted(families))}"
            if any(run.id in x["runs"] for x in found):
                fault("family", f"{what}, and another stop applies to it")
            elif why := does_not_count(run, records, log):
                fault("family", f"{what}, and {why}")
            else:
                c.deviations.append({"run": run.id, "what": what, "episodes": [show(k) for k in run.records]})


def tree_of(files):
    """The tree hash that the harness's freeze has for these files, {path: sha256}. It sorts them as paths, part by part."""
    return hashlib.sha256("".join(f"{f.as_posix()}\0{files[f.as_posix()]}\n" for f in sorted(map(Path, files))).encode()).hexdigest()


def does_not_count(run, records, log):
    """W19: why the episodes of a run that loaded worlds it did not declare do not count, or None. That no other stop applies to it
    is the caller's part. What the auditor's report says is for a reader: here it is only known to be on file and to name the run."""
    frozen = log.config.get("test_worlds") or {}
    if not any(run.follows(e) for e in log.of("gate_pass") if e["data"]["id"] == "G2"):
        return "G2 had not passed before it started"
    if tree_of(frozen) != run.start["freezes"].get("test-worlds"):
        return "the configuration's test_worlds are not the files of the test-worlds freeze that it records"
    if not {r["world_sha256"] for r in records} <= set(frozen.values()):
        return "a world file that it played is not under the freeze"
    report = [e for e in log.of("note", "integrity-auditor") if e["seq"] == log.config.get("family_reports", {}).get(run.id) and run.id in e["data"]["text"]]
    if not report:
        return "no report of the integrity-auditor on it is on file"
    if any(e["data"]["kind"] == "analysis" and run.id in e["data"]["inputs"] and "checks" not in e["data"]["cmd"] and e["seq"] < report[0]["seq"]
           for e in log.of("run_start")):
        return "a comparison read it before the integrity-auditor's report was filed"
    return None


def off_list(run, log, notes):
    """Stop 9: why the run's command does not match its line of the brief's list, or None (2874, 2 and 11)."""
    b = block(run.campaign, run.arm)
    if b is None:
        return "its campaign has no list"
    both = b in (1, 2) and not (log.release and run.follows(log.release))  # tier1-v1 has two files, and waits for both (7.1, F15)
    if not all(any(run.follows(e) for e, _ in log.versions.get(x, [])) for x in ((1, 2) if both else (b,))):
        return "it started before its campaign's list was on record"
    line = [keys for e, keys in log.versions[b] if run.follows(e)][-1].get(run.keys[0] if run.keys else None)
    if line is None:
        return "its command is on no line of the list"
    (rest, options), (own, wanted) = split(run.start["cmd"]), split(line["cmd"])
    named = [(e["world_file"], (run.arm, e["world_id"], e["eval_seed"], e["train_seed"])) for e in line["episodes"]]
    if rest != own:
        return "its command is not the line's"
    if run.episodes != named and not (run.note and run.episodes == [x for x in named if x[1] in run.note.keys]):
        return "it plays other episodes than its line or its note, or in another order, or from another world file"
    cap, limit = ([float(x) for x in o.get("--cap-usd", [])] for o in (options, wanted))
    raised = calls_model(run.arm) and any(n.kind == "REPLAY 10.5" and log.runs[n.failed].campaign == run.campaign
                                          and run.follows(n.event) for n in notes)
    if cap != limit and not (raised and len(cap) == len(limit) == 1 and cap > limit):
        return "its cap is not the line's"
    return None


def files_differ(run, notes):
    """Stop 9: which files differ from their hashes in the ledger, or in the note if the harness recorded no end."""
    here = {f.relative_to(run.folder).as_posix(): f for f in run.folder.rglob("*") if f.is_file()} if run.folder.is_dir() else {}
    if run.end:
        filed = {name: x["sha"] for name, x in run.end["files"].items()}
    elif notes:
        filed = notes[-1].files  # the last one that cites it (10.4)
    else:
        return None  # nothing on record to compare with: the run is lost, and no note cites it
    here = {name: f for name, f in here.items() if name in filed or name in ("episodes.jsonl", "by_sku.jsonl", "result.json")}
    bad = sorted({name for name in filed if name not in here} | {name for name, f in here.items() if sha(f) != filed.get(name)})
    return f"{len(bad)} files differ from their recorded hashes or are absent: {', '.join(bad[:5])}" if bad else None


def results_on_file(c, tried):
    """The finished records among these attempts whose file has the hash that the ledger or, for a run without an end, the last note on it gives."""
    def filed(run):
        said = [n.files.get("episodes.jsonl") for n in c.notes if n.failed == run.id][-1:]
        return run.end["files"].get("episodes.jsonl", {}).get("sha") if run.end else said and said[0]
    return [t["record"] for t in tried if t["record"] and filed(t["run"]) == sha(t["run"].folder / "episodes.jsonl")]


def not_counted(run):
    """Why no record of a run counts, whatever its files hold: 7.1 or 10.4 sets it aside, or it is under a waiver; or ""."""
    return "; ".join(filter(None, (run.early and f"it started before the decision on a repair or its review; set aside by {run.early['decision']} (7.1)",
                                   run.aside and f"set aside by {run.aside} (10.4)", run.waived is not None and f"under a waiver of the harness: {run.waived}")))


def differences(first, later, k, replaced=False):
    """Stop 8: (what differs between two finished records of one episode, or None; the SKUs that 10.4 excepts and that differ). replaced: the first is of a run
    that is set aside, so only what of it is still on file with its hash is compared, `cost_usd` apart (10.4)."""
    reports = [(run.skus.get(k) or {}).get("reference_report") or {} for run in (first, later)] if k[0] == "hindsight" else []
    limit = sorted({i for r in reports for i, x in enumerate(r.get("skus") or []) if x["status"] == 1})
    a, b = compared(first, k, limit), compared(later, k, limit)
    if replaced:
        whole = {"episodes.jsonl": "episodes.jsonl", "by_sku.jsonl": "by_sku.jsonl", "trajectory": f"trajectories/{k[1]}__seed{k[2]}.npz"}
        there = {kind for kind, name in whole.items() if (f := first.folder / name).is_file() and first.end["files"].get(name, {}).get("sha") == sha(f)}
        a = {n: v for n, v in a.items() if n.split(" ")[0] in there and n != "episodes.jsonl cost_usd"}
        b = {n: v for n, v in b.items() if n in a}
    grades = {n: near(a.get(n), b.get(n)) for n in {**a, **b}}
    moved = [i for i in limit if near(of_sku(first, k, i), of_sku(later, k, i)) != "same"]
    bad = [n for n, grade in grades.items() if grade != "same"]
    if not bad:
        return None, moved
    return f"{', '.join(bad)} differ{', within 1e-9 of each other' if 'far' not in grades.values() else ''}", moved


def compared(run, k, limit):
    """All that has to come back identical when an episode is played again (10.4), by name. limit: hindsight's SKUs whose
    solver stopped at its time limit, left out together with the totals that they enter."""
    out = {f"episodes.jsonl {n}": v for n, v in run.records[k].items() if n in IDENTITY or not limit}
    for n, v in (run.skus.get(k) or {}).items():
        if limit and n == "profit_by_sku":
            v = without(v, limit)
        elif limit and n == "reference_report":
            v = {"skus": without(v["skus"], limit)} | {m: x for m, x in v.items() if m not in ("skus", "bound", "dual", "incumbent")}
        out[f"by_sku.jsonl {n}"] = v
    out |= {f"trajectory {n}": np.delete(v, limit, axis=-1).tolist() for n, v in trajectory(run, k).items()}
    return {n: v for n, v in out.items() if not n.endswith(" run_id")}


def of_sku(run, k, i):
    line = run.skus[k]
    return [line["reference_report"]["skus"][i], line["profit_by_sku"][i], *(v[..., i].tolist() for v in trajectory(run, k).values())]


def without(values, left_out):
    return [v for i, v in enumerate(values) if i not in left_out]


def trajectory(run, k):
    """The arrays of an episode's trajectory file, days by SKUs."""
    file = run.folder / "trajectories" / f"{k[1]}__seed{k[2]}.npz"
    if not file.is_file():
        return {}
    with np.load(file) as f:
        return {n: f[n] for n in f.files}


def near(x, y):
    """same, near (every number within a relative 1e-9, 10.8) or far, for two JSON values."""
    if isinstance(x, dict) and isinstance(y, dict) and x.keys() == y.keys():
        x, y = list(x.values()), [y[n] for n in x]
    if isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        return max((near(a, b) for a, b in zip(x, y, strict=True)), key=("same", "near", "far").index, default="same")
    if x == y:
        return "same"
    numbers = all(isinstance(v, int | float) and not isinstance(v, bool) for v in (x, y))
    return "near" if numbers and abs(x - y) <= 1e-9 * max(abs(x), abs(y)) else "far"


def declined(log, b, closing):
    """10.3: whether Hari declined to raise the cap, in a signed note that names the block, after its last budget stop or refused start and
    before the block's closing note. One of the two has to be there."""
    n = next((e for e in log.of("note", "hari") if e["seq"] == log.config.get("declined", {}).get(str(b))), None)
    stopped = [r for r in log.runs.values() if r.budget_stop and r.home == b]
    return bool(n and n["data"].get("signer") and re.search(rf"\bblock {b}\b", n["data"]["text"]) and n["seq"] < closing["seq"]
                and stopped and all(r.ended_before(n) if r.end else not r.follows(n) for r in stopped))


def without_record(k, b, tried, closings, on_run, log, stop, found, c, read):
    """Stop 4, and why a missing episode is missing. Two failures that 10.4 counts cover it (whether the last one does is read from the decision that the closing
    note names, if no note cites its run), or one programming error, a budget stop after which Hari
    declined to raise the cap, a decision to leave out the retry of a failed attempt (10.4), or a decision that another stop's
    episode is missing. A failed attempt whose retry met the cap needs Hari's note and 10.4's decision (10.5). No decision covers an
    episode that was never tried (F2)."""
    last = tried[-1]["run"] if tried else None
    note = next(reversed(on_run[last.id]), None) if last else None
    own = any(n.broke == k for t in tried for n in on_run[t["run"].id])  # 10.3: it stays the cause, whatever came after it
    known = OWN if own else "not-run" if not last else "budget-stop" if last.budget_stop and k not in last.records else note and (
        note.cause if note.broke in (None, k) else None)
    said = closings[-1].said.get(k, (None, None)) if closings else (None, None)
    aside = [t for t in tried if t["run"].aside]
    failed = [t for t in tried if (t["record"] is None or t["run"].aside) and not t["run"].budget_stop and not t["refused"]]
    broke = own or said[0] == OWN and bool(failed)
    ruled = [x["decision"] for x in found if x["episodes"] == [show(k)] and x["decision"] and x["outcome"] == MISSING]
    left_out = [d["id"] for d in log.config["decisions"] if d["stop"] == "10.4" and d["episode"] == show(k) and failed]
    if known in ("not-run", "budget-stop"):
        covered = said[0] == known and declined(log, b, closings[-1].event) and (left_out or not failed)
    else:
        covered = left_out
    shown = [draws_anew(k, t["run"], on_run) for t in tried if t["record"] is None and not t["refused"] and not t["run"].aside]
    twice = sum(bool(one_episode(k[0]) and said[1] if x is None and i == len(shown) - 1 else x) for i, x in enumerate(shown)) >= 2
    if not (twice or broke or ruled or covered):
        stop(4, k, "it has no completed record that counts", [t["run"] for t in tried], b)
    ruled += left_out
    if read:
        c.missing[k] = (said[0] or known or None, ruled[0] if ruled else None)
        if said[0] == REMOVED or aside:  # 7.1, 10.4: a result of the episode that is on file is tried too; if nobody removed a file, only one of a run set aside
            c.on_file[k] = results_on_file(c, tried if said[0] == REMOVED else aside)
        if known and said[0] and said[0] != known and (said[0] != REMOVED or own) or said[0] == "not-run" and tried:
            c.closed[b] = f"the closing note gives {show(k)} the cause {said[0]}, and the runs show {known or 'an attempt'}"


def seeds_of_ppo(log, blocks, counting, stop):
    """Stop 12, for a block that is read and whose list holds ppo: exactly the ten training seeds on the list for each pair, and each seed
    with a completed episode that counts. Block 1 is asked on P_test alone, and block 4 on the shift levels."""
    for b in blocks:
        told = [(x["arm"], e) for x in log.lines.get(b, []) for e in x["episodes"]]
        if not any(arm == "ppo" for arm, _ in told):
            continue
        listed = defaultdict(set)
        for arm, e in told:
            if e["shift_family"] is not None if b == 4 else e["base_world_id"] is None:
                listed[e["world_id"], e["eval_seed"]] |= {e["train_seed"]} if arm == "ppo" else set()
        for pair, seeds in listed.items():
            if seeds != set(PPO_SEEDS):
                stop(12, ("ppo", *pair, None), f"block {b}'s list has the training seeds {sorted(seeds)} for ppo on this pair", home=b)
        for seed in PPO_SEEDS:
            if not any(counting.get(("ppo", *pair, seed)) for pair in listed):
                stop(12, ("ppo", "-", 0, seed), f"training seed {seed} has no completed episode in block {b}", home=b)


def apply(found, log, counting):
    """C3: the decisions on the stops. A decision that names no case has no effect."""
    for d in log.config["decisions"]:
        log.decision(d["id"])
        if d["outcome"] not in (COUNTS, UNUSED, MISSING) or not isinstance(d.get("known"), bool):
            raise Refused(f"{d['id']} needs one of 7.1's three outcomes, and whether a score was known")
        if d["outcome"] == COUNTS and d["stop"] in (1, 4) or d["outcome"] != MISSING and d["stop"] == "10.4":
            raise Refused(f"{d['id']} lets a record count that 7.1 forbids: {d['episode']}")
        for x in found:
            if d["stop"] in (4, "10.4", "waiver") or x["stop"] != d["stop"] or x["episodes"] != [d["episode"]] or d["runs"] and not set(d["runs"]) & set(x["runs"]) or x["decision"]:
                continue
            x["decision"], x["outcome"] = d["id"], d["outcome"]
            for k, t in counting.items():
                if t and show(k) == d["episode"] and (d["outcome"] == MISSING or d["outcome"] == UNUSED and t["run"].id in (d["runs"] or x["runs"])):
                    counting[k] = None


def why_open(b, closings, c, log):
    """10.3: why a block that is read is not closed, or None. The latest closing note counts, if each after the first names a decision that was
    filed before it."""
    if not closings:
        return "no closing note of the integrity-auditor in 10.3's form"
    for n in closings[1:]:
        if not any(e["data"]["id"] == n.after and e["seq"] < n.event["seq"] for e in log.of("decision")):
            return f"the closing note {n.event['seq']} is not the block's first, and names no decision filed before it"
        if not isinstance(log.config.get("corrected", {}).get(n.after), bool):
            return f"the configuration's `corrected` does not say whether {n.after} has a score or a profit read (10.3)"
    n = closings[-1]
    missing = {k: v for k, v in c.missing.items() if log.listed[k][0] == b}
    late = [r.id for r in log.runs.values() if r.home == b and max(r.seq, r.end_seq or 0) > n.event["seq"]
            or b in {log.listed[k][0] for k in r.keys if k in log.listed} and r.stale and log.decision(r.stale)["seq"] > n.event["seq"]]
    if n.listed != log.hashes.get(b):
        return "the closing note's hash is not that of the block's list"
    if late:
        return f"the closing note is older than the end of {late[0]}, or than the decision that made it stale"
    if n.said.keys() != missing.keys():
        return f"the closing note excuses {len(n.said)} episodes, and {len(missing)} have no record that counts"
    if other := [k for k, (_, d) in missing.items() if d and n.said[k][1] != d]:
        return f"the closing note does not name the decision on {show(other[0])}"
    return c.closed.get(b)


def out_of_order(log, live):
    """10.4: the first attempts of arms that call a model that started while an earlier line of their list had not been started. The
    order of the list's lines is the planned one. They stop nothing."""
    out = []
    for b, rows in log.lines.items():
        first, begun = {}, set()
        for run in live:  # in the order of their starts
            for k in run.tried:
                if calls_model(k[0]) and log.listed.get(k, (0,))[0] == b:
                    first.setdefault(log.listed[k][1], run)
        for i, run in first.items():
            before = next((x["label"] for j, x in enumerate(rows[:i]) if calls_model(x["arm"]) and j not in begun), None)
            begun.add(i)
            if before:
                out.append({"block": b, "line": rows[i]["label"], "before": before, "run": run.id, "started": run.began, "imported": run.imported})
    return out


# ------------------------------------------------------------------------------------------- what is reported
def version(start):
    """An arm's version in a run: the tree of its freeze or, if the run records none, the configuration's hash (7.1). start: its entry in the ledger."""
    return start["freezes"].get(f"arm:{start['arm']}") or start["config_sha"]


def is_a_look(log, first, run):
    """D42: whether a run that completed first is a look for a later one. After a decision of 10.6 made it stale it is none for a run that started after
    that decision. For one that had started before, it still is."""
    d = log.config["stale"].get(first.id)
    return not d or not run.follows(log.decision(d))


def mark(log, first):
    """What the row of a second look says of the run that completed first (event 3760)."""
    d = log.config["stale"].get(first.id)
    return f"{first.id} completed first" + (f" and was made stale only afterwards ({d})" if d else "")


def second_looks(log, runs=None):
    """7.1: outside the test and shift worlds a campaign holds one completed episode for each arm, version and pair. {run ID: {the place of each of its
    episodes that an earlier run had completed: that run}}. runs: (a run, the places of its finished records), in the order of their starts, of those that
    ended ok; without it, the log's official runs that are on none of those worlds."""
    had, again = defaultdict(list), {}
    for run, places in runs or [(r, [k[1:] for k in r.records]) for r in log.runs.values() if r.ok and not r.sealed]:
        again[run.id] = {}
        for p in dict.fromkeys(places):  # a training has a record for each of its checkpoints, and a run is no look for itself
            earlier = had[run.campaign, run.arm, version(run.start), p]
            if first := next((x for x in earlier if is_a_look(log, x, run)), None):
                again[run.id][p] = first
            earlier.append(run)
    return again


def on_record(log, name, digest, run):
    """4.2 and 7.1: a run's file has the hash that a decision held, in its title or its choice, before the run started. Refused if that is not so."""
    d = log.decision(name)
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", digest):
        raise Refused(f"the configuration gives {run.id} {digest!r}, which is no hash")
    if digest not in f"{d['data']['title']} {d['data']['choice']}" or not run.follows(d):
        raise Refused(f"{name} does not hold the hash that the configuration gives {run.id}, or was filed after the run started")


def training_runs(log):
    """X8 in 7.1: every official training run, and which is a second look, that is a completed run of one campaign, arm, version and training seed beside the
    one that completed first (D42). A version is the hash of the code, that of the configuration and the store-days, and never the command (row 32, D4). The
    code's hash is the tree of the run's freeze or, without one, the hash that a decision held before the start."""
    named, stale = log.config.get("training_runs", {}), log.config["stale"]
    runs = [r for r in log.runs.values() if (r.campaign or "").startswith("train-")]
    if odd := sorted(named.keys() - {r.id for r in runs}):
        raise Refused(f"`training_runs` names {odd[0]}, which is no official training run")
    out, same = [], defaultdict(list)
    for run in runs:
        code, d = (named.get(run.id, {}).get(x) or "" for x in ("code", "decision"))
        if code:
            on_record(log, d, code, run)
        elif d:
            log.decision(d)
        out.append({"run_id": run.id, "arm": run.arm, "campaign": run.campaign, "training_seed": run.start["seed"], "status": run.status,
                    "code": run.start["freezes"].get(f"arm:{run.arm}") or code or NO_HASH, "config": run.start["config_sha"],
                    "store_days": (run.end["metrics"] or {}).get("store_days", "not on file") if run.ok else "", "second_look": "", "decision": d,
                    "stale": stale.get(run.id, "")})
        if run.ok:
            same[tuple(out[-1][x] for x in ("arm", "campaign", "training_seed", "code", "config", "store_days"))].append((run, out[-1]))
    for looks in same.values():
        looks.sort(key=lambda x: (x[0].ended, x[0].end_seq))
        for i, (run, row) in enumerate(looks):
            if first := next((x for x, _ in looks[:i] if is_a_look(log, x, run)), None):
                row["second_look"] = mark(log, first)
    return out


def shows(run):
    """Event 3388: how a run that failed ended, by what its own files show, with the number of a signal (event 3760). `uv run` gives 128 + n for a process
    that signal n ended."""
    cause = ((run.result or {}).get("infrastructure_failure") or {}).get("cause", "")
    if found := next((words for start, words in FAILURES.items() if cause.startswith(start)), None):
        return found
    if not run.end:
        return "no end on record"
    log, code = run.folder / "stdout.log", run.end["exit"]
    last = ([x for x in log.read_text(errors="replace").splitlines() if x.strip()] or [""])[-1] if log.is_file() else ""
    told = re.search(r"ended early, by signal (\d+)", last)
    n = -code if code < 0 else code - 128 if 128 < code <= 192 else told and told[1]
    return f"a signal ({n})" if n else "other"


def retries(c):
    """Event 3388: each arm's retries (RETRY 10.4) that a note serves, by what the failed run shows, with the causes that the notes give."""
    found = defaultdict(Counter)
    for n in c.notes:
        if n.kind == "RETRY 10.4" and n.serves:
            found[c.log.runs[n.failed].arm, shows(c.log.runs[n.failed])][n.cause] += 1
    return [{"arm": arm, "after": after, "retries": sum(causes.values()), "causes": dict(sorted(causes.items()))} for (arm, after), causes in sorted(found.items())]


def other_runs(c, used, inputs):
    """W14: every official run that is not an input, with what was read of it and why it is none. used: the runs whose
    records enter a result. The inputs have to be exactly those."""
    runs = c.log.runs
    for name in sorted(set(inputs) | set(used)):
        run = runs.get(name)
        if run is None or not run.ok:
            raise Refused(f"{name} is an input, and is no official run or did not end ok (7.1)")
        if name in c.log.config["stale"]:
            raise Refused(f"{name} is an input, and is stale (7.1)")
        if name not in inputs:
            raise Refused(f"a record of {name} enters a result, and it is not an input (7.1)")
        if name not in used:
            raise Refused(f"{name} is an input, and none of its records enters a result (7.1)")
    counted = {r["run_id"] for r in c.records.values()}
    again = second_looks(c.log)
    trained = {r["run_id"]: r for r in training_runs(c.log) if r["second_look"]}

    def second(r):
        """What the table says of a second training run."""
        beside = "; ".join(filter(None, (NO_HASH if r["code"] == NO_HASH else "", r["decision"])))
        return f"a second look at training seed {r['training_seed']}: {r['second_look']}" + (f" ({beside})" if beside else "")

    def why(run):
        if not run.sealed:
            looks = again.get(run.id, {})
            return "; ".join(["it is on no test or shift world, so it belongs to no block (7.1)", *(
                [f"a second look at {len(looks)} of its episodes: {', '.join(dict.fromkeys(mark(c.log, x) for x in looks.values()))}"] if looks else []), *(
                [second(trained[run.id])] if run.id in trained else []), *(["its command sets a HARNESS_ variable"] if run.sets_variable else [])])
        if run.id in c.log.config["stale"]:
            return f"stale by {c.log.config['stale'][run.id]}"
        if words := not_counted(run):
            return words
        if not run.ok:
            return "it did not end ok"
        return "its records are for a result that this run does not compute" if run.id in counted else (
            "no record of it counts in the blocks read")
    return [{"run_id": r.id, "arm": r.arm, "campaign": r.campaign, "status": r.status, "stale": c.log.config["stale"].get(r.id, ""),
             "records": len(r.records), "read": "7.1's checks only" if r.sealed else "which episodes it finished", "why": why(r)}
            for r in runs.values() if r.id not in inputs]


def playing_differs(runs):
    """7.1's cross-check for arms that call a model: result.json's `playing` names another episode than the first of the run's command
    without a finished record. The runner writes it before each episode, and null when the run ends ok."""
    out = []
    for run in runs:
        if calls_model(run.arm) and "playing" in (run.result or {}):
            told = run.result["playing"] and (Path(run.result["playing"]["world"]), run.result["playing"]["seed"])
            first = next(((Path(w), k[2]) for w, k in run.episodes if k not in run.records), None)
            if told != first:
                out.append({"run": run.id, "playing": told and f"{told[0]}/{told[1]}", "first_without_a_record": first and f"{first[0]}/{first[1]}"})
    return out


def report(c, counts=None):
    """What 7.1 asks the analysis to print, as rows for JSON. No score. counts: the protocol's, as expected_counts has them."""
    log, counts = c.log, counts or expected_counts()
    have = Counter((r["campaign"], k[0], r["pricing_regime"]) for k, r in c.records.items())
    listed = Counter((x["campaign"], x["arm"], e["pricing_regime"]) for b in c.closed for x in log.lines.get(b, []) for e in x["episodes"])
    failed = [{"arm": k[0], "episode": show(k), "run": t["run"].id, "status": t["run"].status, "exit": (t["run"].end or {}).get("exit"),
               "infrastructure_failure": ((t["run"].result or {}).get("infrastructure_failure") or {}).get("cause"),
               "causes": sorted({n.cause for n in c.notes if n.failed == t["run"].id})}
              for k, tried in c.attempts.items() for t in tried if t["record"] is None]
    starts = log.of("run_start")
    trained = Counter((e["data"]["arm"], e["data"].get("seed"), " ".join(e["data"]["cmd"])) for e in starts
                      if e["data"]["arm"] in ("ppo", "ppo-ref", "sft-small") and "experiments.evaluate" not in e["data"]["cmd"])
    begun = [{"arm": "ppo", "seed": s, "n": sum(n for (arm, seed, _), n in trained.items() if arm == "ppo" and str(seed) == str(s))} for s in PPO_SEEDS]
    begun += [{"arm": arm, "seed": seed, "n": n, "cmd": cmd} for (arm, seed, cmd), n in sorted(trained.items(), key=str) if arm != "ppo"]
    return {
        "last_event": log.last, "stops": c.open, "resolved": c.resolved, "listed": c.listed,
        "closed": {b: why or "closed" for b, why in c.closed.items()},
        "missing": [{"episode": show(k), "cause": cause, "decision": d} for k, (cause, d) in c.missing.items()],
        "extra": c.extra, "attempts_that_did_not_finish": failed,
        "notes": [{"note": n.event["seq"], "note_time": n.event["ts"], "kind": n.kind, "cites": n.failed, "cause": n.cause, "shown": n.shown,
                   "exit": (log.runs[n.failed].end or {}).get("exit"),
                   "infrastructure_failure": ((log.runs[n.failed].result or {}).get("infrastructure_failure") or {}).get("cause"),
                   "counts_for": n.serves, "why_not": n.why_not,
                   **({"import": log.runs[n.serves].seq, "run_id_time": log.runs[n.serves].began} if n.serves and log.runs[n.serves].imported else {})}
                  for n in c.notes],
        "declared_family_deviations": c.deviations, "hindsight_time_limit": c.time_limit, "started_out_of_order": c.out_of_order,
        "stale": [{"run": r.id, "arm": r.arm, "decision": r.stale} for r in c.stale],
        "repairs": [{"decision": d, "reviewed": log.config.get("reviewed", {}).get(d, "the configuration's `reviewed` does not name its review")}
                    for d in dict.fromkeys(log.config["stale"].values())],
        "early": [{"run": r.id, "arm": r.arm} | r.early for r in log.runs.values() if r.early],
        "set_aside": [{"run": r.id, "arm": r.arm, "decision": r.aside} for r in log.runs.values() if r.aside],
        "waived": [{"run": r.id, "arm": r.arm, "reason": r.waived, "set_aside": r.aside} for r in log.runs.values() if r.waived is not None],
        "playing_differs": playing_differs(r for r in log.runs.values() if r.sealed),
        "rows": [{"campaign": k[0], "arm": k[1], "regime": k[2], "listed": n, "records": have[k], "protocol": counts.get(k),
                  "differs": have[k] != counts[k] if k in counts else None} for k, n in sorted(listed.items())],
        "training_runs_started": begun, "training_runs": training_runs(log), "retries": retries(c),
        "analysis_runs_that_read_official_records": sum(e["data"]["kind"] == "analysis" and any(i in log.runs for i in e["data"]["inputs"])
                                                        for e in starts)}


def dev_records(ledger, runs, inputs, constructed=False, stale=None):
    """The episode records of finished runs on dev worlds, for 7.8's records: official runs, attempts at a prompt or dev runs. Only what rests
    on official ones alone can be a claim (7.1, 13.2), and that is asked where the record is read. stale: the configuration's."""
    out, events = [], lines(ledger, constructed)
    every, log = started(events), Log(events, {}, {"stale": stale or {}}, {}, {}, {}, {}, ())

    def filed(run):
        """The run's records if it ended ok and they are those that the ledger has, or None."""
        file = Path(runs) / run / "episodes.jsonl"
        same = file.is_file() and run in every and every[run].ok and every[run].end["files"].get("episodes.jsonl", {}).get("sha") == sha(file)
        return lines(file, constructed) if same else None
    campaigns = {every[run].campaign for run in inputs if run in every}
    again = second_looks(log, [(r, [place(x) for x in filed(r.id) or []]) for r in every.values() if r.start["kind"] == "official" and r.campaign in campaigns])
    for run in inputs:
        rows = filed(run)
        if rows is None or every[run].start["kind"] not in ("official", "tune", "dev"):
            raise Refused(f"{run} is no official, tuning or dev run that ended ok with the records that the ledger has")
        if run in log.config["stale"]:
            raise Refused(f"{run} is an input, and is stale by {log.config['stale'][run]} (7.1)")
        if again.get(run):
            raise Refused(f"{run} is a second look at {len(again[run])} episodes of its campaign, which is never used (7.1)")
        if every[run].start["kind"] == "official" and len({(place(x), x.get("checkpoint")) for x in rows}) < len(rows):
            raise Refused(f"{run} has more than one record of an episode (7.1)")
        out += rows
    return out
