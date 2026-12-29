"""Files of an earlier run that are gone when the next one starts (T3.5b; protocol 10.4 and 7.1, D-0539, D-0542, D-0544): every combination,
in one table for llm-A, one with two earlier runs for the walk back, and a shorter one for an arm that calls no model.

The rule that every row has to meet is worked out here from the row alone. The next run is refused, or it plays every answered day from file
and asks for none of them again, unless a note on THAT run says that its file is lost, or nothing that is left (folder, ledger, notes) shows
that a day was played. For an arm that calls no model also: an episode whose record is there is finished, and 10.4 plays it anew. And some
rows must be let through: a note that has the right form for everything that is gone opens the run, and an ended run of which nothing is
left and nothing is recorded is no attempt, so it needs no note (D-0539, D-0544).

A process for each of the rows would take far more than three minutes, so the tables ask Past and kept() in this process, as main() does:
Past(...).kept() for the one episode. The last test ties that to the runner, with four rows of the first table run both ways.

Rows where the text does not say whether the run may be refused are listed as open in T3.5b-tests.md: with a plain note and the call log (or,
for an arm that calls no model, the file of the days) there, but episodes.jsonl or result.json gone, the form of 7.1 has no way to call one
file lost and give another's hash. Such a row is held to the first sentence of the rule alone."""
import itertools
import json
import shutil

import pytest
from labkit import Lab, day_lines, rid
from test_calls_on_file import LOG, Calls
from test_days_on_file import WORLD, T
from test_second_draw import copied, seven  # noqa: F401  (seven is a fixture: days 0 to 6 with a reply each)

from experiments import evaluate

CAP = ("--cap-usd", "1000")
ENDS = ("gone before the end", "gone after the end", "no end")
NOTES = ("no note", "plain", "lost")
EPISODE, DAYS = "dev-calls/0/-", 7


def subsets(names):
    return [set(c) for n in range(len(names) + 1) for c in itertools.combinations(names, n)]


def outcome(lab, arm, n, episode):
    """What the runner makes of a run n that starts now, with this episode: ("refused", why), ("anew", 0) or ("file", days)."""
    with lab.at_home():
        h = lab.harness
        lab.starts(n, arm, lab.argv(arm, (0,), *(CAP if arm == "llm-A" else ())), **getattr(lab, "sha", {}))
        a = evaluate.parser().parse_args(lab.argv(arm, (0,), *(CAP if arm == "llm-A" else ())))
        a.world = [lab.tree / lab.file]
        try:
            past = evaluate.Past({"read_events": h.read_events, "RESULTS": h.RESULTS, "policy": h.policy}, rid(n), a, {a.world[0]: lab.world["world_id"]}, False)
            found = past.kept(episode)
        except evaluate.Refused as e:
            return "refused", str(e)
    return ("file", len(found[1])) if found and found[1] else ("anew", 0)


class Table:
    """One lab for many rows: each row starts from the ledger and the empty results/ that the lab began with."""

    def __init__(self, lab):
        self.lab, self.ledger = lab, lab.harness.LEDGER.read_bytes()
        self.failures, self.rows = [], 0

    def clear(self):
        self.lab.harness.LEDGER.write_bytes(self.ledger)
        shutil.rmtree(self.lab.tree / "results", ignore_errors=True)
        shutil.rmtree(self.lab.harness.DOCS / "decisions", ignore_errors=True)
        self.rows += 1

    def holds(self, row, got, needed, must_open):
        """needed: the days that must come from file unless the run is refused."""
        kind, value = got
        if kind == "refused" and must_open:
            self.failures.append(f"{row} | refused: {value}")
        elif kind != "refused" and needed and (value if kind == "file" else 0) < needed:
            self.failures.append(f"{row} | {needed} days on file are not all played from it: {kind} {value}")

    def check(self):
        assert not self.failures, f"{len(self.failures)} of {self.rows} rows fail\n" + "\n".join(self.failures)


def make(lab, n, files, gone, end):
    """Run n by hand with these files (name: text), of which `gone` are taken away before or after its end is recorded, if one is."""
    for name, text in files.items():
        (lab.folder(n) / name).parent.mkdir(exist_ok=True)
        (lab.folder(n) / name).write_text(text)
    for name in gone if end != "gone after the end" else ():
        (lab.folder(n) / name).unlink(missing_ok=True)
    if end != "no end":
        lab.ends(n, 1)
    for name in gone if end == "gone after the end" else ():
        (lab.folder(n) / name).unlink(missing_ok=True)


def record(lab, arm, finished):
    line = {"arm": arm, "run_id": rid(1), "world_id": lab.world["world_id"], "eval_seed": 0, "train_seed": None}
    return json.dumps(line) + "\n" if finished else ""


def noted(lab, arm, kind, files):
    """The note that cites run 1. Plain: the hashes of those of `files` that are there, and no word on the others."""
    if kind == "lost":
        lab.note(1, arm=arm, files="lost")
    elif kind == "plain":
        there = [f for f in files if (lab.folder(1) / f).exists()]
        lab.note(1, arm=arm, files=lab.hashes(1, *there) if there else "ledger")


# ------------------------------------------------------------------ one earlier run of llm-A
TRAJECTORY = "trajectories/dev-calls__seed0.npz"
OF_MODEL = {"E": "episodes.jsonl", "L": LOG, "R": "result.json", "T": TRAJECTORY}


def model_files(lab, log, finished):
    """What a run of llm-A leaves that played seven days. Finished: the episode's record and trajectory were written and the run was lost
    afterwards. Else it broke off, with an empty episodes.jsonl and no trajectory."""
    files = {"episodes.jsonl": record(lab, "llm-A", finished), LOG: "".join(log), "result.json": json.dumps({"api_calls": DAYS})}
    return files | ({TRAJECTORY: "a day was played"} if finished else {})


def model_row(lab, log, finished, gone, end, note):
    """Lays run 1 and its note down, and returns (the days needed from file, whether the run must be let through)."""
    lab.starts(1, "llm-A", lab.argv("llm-A", (0,), *CAP), **lab.sha)
    files = model_files(lab, log, finished)
    names = {OF_MODEL[x] for x in gone}
    make(lab, 1, files, names, end)
    noted(lab, "llm-A", note, ["episodes.jsonl", LOG, "result.json"])
    left = set(files) - names
    recorded = end == "gone after the end"                       # the ledger then has every file's hash, and result.json's api_calls
    shows = recorded or bool(left & {LOG, "result.json", TRAJECTORY}) or finished and "episodes.jsonl" in left
    needed = DAYS if shows and note != "lost" else 0
    no_attempt = not shows and end != "no end" and "episodes.jsonl" not in left
    must_open = note == "lost" or note == "plain" and names <= {TRAJECTORY} or note == "no note" and no_attempt
    return needed, must_open


def test_every_set_of_gone_files_of_one_earlier_run_of_a_model(tmp_path, seven):  # noqa: F811
    table = Table(Calls(tmp_path))
    for finished, end, note in itertools.product((True, False), ENDS, NOTES):
        for gone in subsets("ELRT" if finished else "ELR"):
            table.clear()
            needed, must_open = model_row(table.lab, seven, finished, gone, end, note)
            row = f"{'finished' if finished else 'broke off'} | gone {''.join(sorted(gone)) or '-'} | {end} | {note}"
            table.holds(row, outcome(table.lab, "llm-A", 2, EPISODE), needed, must_open)
    table.check()


# ------------------------------------------------------------------ two earlier runs: the walk back
def test_every_set_of_gone_logs_of_two_earlier_runs_of_a_model(tmp_path, seven):  # noqa: F811
    """Run 1 broke off after days 0 to 4. Run 2, its retry, copied them, played days 5 and 6 and broke off with no end; its note says that its
    log is lost, all of it or from day 3 on. A day is needed from file if no note on the run that has it calls it lost."""
    table = Table(Calls(tmp_path))
    first, second = seven[:5], [*copied(seven[:5]), *copied(seven[5:], rid(2))]
    lost3 = "lost, but for days 0 to 2"
    for end, gone1, note1, gone2, note2 in itertools.product(ENDS, (False, True), (False, True), (False, True), ("lost", lost3)):
        table.clear()
        lab = table.lab
        lab.starts(1, "llm-A", lab.argv("llm-A", (0,), *CAP), **lab.sha)
        make(lab, 1, {"episodes.jsonl": "", LOG: "".join(first), "result.json": json.dumps({"api_calls": 5})}, [LOG] if gone1 else [], end)
        noted(lab, "llm-A", "plain", ["episodes.jsonl", LOG, "result.json"])
        lab.broke(2, "".join(second), {"api_calls": 7}, code=None)
        hashes = lab.hashes(2, "episodes.jsonl", LOG)
        if gone2:
            (lab.folder(2) / LOG).unlink()
        lab.second_note(2, arm="llm-A", files="lost" if note2 == "lost" else f"lost:3,{hashes}")
        if note1:
            lab.note(1, arm="llm-A", files="lost")
        needed = max(0 if note1 else 5, 0 if note2 == "lost" else 3)
        must_open = (not gone1 or note1) and (not gone2 or note2 == "lost")
        row = (f"run 1: log {'gone' if gone1 else 'there'}, {end}, {'a note says lost' if note1 else 'no note on it'}"
               f" | run 2: log {'gone' if gone2 else 'there'}, {note2}")
        table.holds(row, outcome(lab, "llm-A", 3, EPISODE), needed, must_open)
    table.check()


# ------------------------------------------------------------------ one earlier run of an arm that calls no model
def test_every_set_of_gone_files_of_one_earlier_run_of_an_arm_that_calls_no_model(tmp_path):
    """p4 (the integrity-auditor's correction to its round 1) is the row "broke off | gone D | no end | plain": nothing that is left shows a
    day, so the run may play from day 0. It is the one case that the text leaves to the auditor, and no other row is excused for it."""
    table = Table(Lab(tmp_path, WORLD))
    days, track = f"blobs/{WORLD['world_id']}__seed0.jsonl", f"trajectories/{WORLD['world_id']}__seed0.npz"
    names = {"E": "episodes.jsonl", "D": days, "T": track}
    for finished, end, note in itertools.product((True, False), ENDS, NOTES):
        for gone in subsets("EDT" if finished else "ED"):
            table.clear()
            lab = table.lab
            lab.starts(1, "planned", lab.argv("planned", (0,)))
            files = {"episodes.jsonl": record(lab, "planned", finished), days: day_lines("1" * T)} | ({track: "a day"} if finished else {})
            lost = {names[x] for x in gone}
            make(lab, 1, files, lost, end)
            noted(lab, "planned", note, ["episodes.jsonl", days])
            left = set(files) - lost
            anew_by_rule = finished and "episodes.jsonl" in left          # 10.4: a finished episode is played anew
            shows = end == "gone after the end" or bool(left & {days, track}) or anew_by_rule
            needed = T if shows and note != "lost" and not anew_by_rule else 0
            no_attempt = not shows and end != "no end" and "episodes.jsonl" not in left
            must_open = note == "lost" or note == "plain" and lost <= {track} or note == "no note" and no_attempt
            row = f"{'finished' if finished else 'broke off'} | gone {''.join(sorted(gone)) or '-'} | {end} | {note}"
            table.holds(row, outcome(lab, "planned", 2, f"{WORLD['world_id']}/0/-"), needed, must_open)
    table.check()


# ------------------------------------------------------------------ the tables' short cut and the runner
#        gone, end, note: a refusal, a play from file, a lawful play from day 0 and the first find of 29 December
TIED = [("L", "gone after the end", "plain"), ("", "gone after the end", "plain"), ("L", "gone after the end", "lost"), ("LR", "no end", "plain")]


@pytest.mark.parametrize("gone, end, note", TIED, ids=["refused", "from file", "lost", "trajectory alone"])
def test_the_runner_does_with_a_row_what_the_table_says_it_does(tmp_path, seven, gone, end, note):  # noqa: F811
    """[holds today] It holds whatever the code does with the row: the two ways of asking agree."""
    lab = Calls(tmp_path)
    table = Table(lab)
    model_row(lab, seven, True, set(gone), end, note)
    kind, value = outcome(lab, "llm-A", 2, EPISODE)
    table.clear()
    model_row(lab, seven, True, set(gone), end, note)
    run = lab.plays(2)
    if kind == "refused":
        assert run.exit and run.asked == [] and value in run.said, run.said
    else:
        assert run.exit == 0, run.said
        assert len(run.asked) == lab.world["T"] - value
