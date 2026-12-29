"""T3.7f's acceptance: nothing else that T3.7b prints changes. It writes down all that the confirmatory code prints on constructed campaigns and on random
constructed comparisons and curves without a removed file, once with the code of T3.7b and once with today's, and lists every difference. All inputs are
constructed. In the root of each of the two trees (this file is copied into the older one):

    python -m analysis.tests.unchanged dump <file> [how many random cases]
    python -m analysis.tests.unchanged compare <file of the older code> <file of today's>

What T3.7f adds on purpose is in ADDED, and is counted and not compared. Every other difference is printed, and the exit code is then 1."""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import constructed as C
from arms import data
from campaigns import checked, one_shift_level, small_models, tier2, whole

from analysis import confirm as A

ADDED = {"pairs_with_a_seed_missing_otherwise", *(f"pairs_{k}" for k in range(100, 110))}  # 7.1 and 7.2: the counts beside the figures
NEW_TABLES = {"further_tests", "closing_notes", "closing_notes_without_outcome", "early_runs", "late_raise"}  # they have to be empty here
BESIDE = [A.WORDS.get(name) for name in ("smaller", "of H4")]  # 5.4's two sentences, which the older code does not have
REWORDED = {"its episodes failed twice": "its episodes twice lost days to technical failures"}  # 13.2 of v1.11.0
FAMILIES = ("H2", "H1", "H3", "H4", "H5")


def campaigns(root):
    """The base campaign, the one with every family, and one with lost episodes: an own error of ppo, a machine twice, and a model not played."""
    yield "base", whole(root / "base"), ("H2", "H1")
    every = whole(root / "every", tier2(), small_models(), one_shift_level())
    every.config["h3"] = ["C3.1", "C3.2"]
    yield "every family", every, FAMILIES
    w = C.WORLDS[0]

    def crash(lab):
        first = lab.run("ppo", w, tseed=103, fails_in=2)
        lab.retry(first, "REPLAY 9.4", plays=f"all-but:{w}/2/103", cause="programming-error", broke=f"{w}/2/103")
        lab.run("ppo", w, (0, 1, 3), tseed=103)
    yield "an own error", whole(root / "own", swap={(103, w): crash}, excused={1: f"ppo/{w}/2/103:programming-error"}), ("H2", "H1")


def printed(res, c):
    return {"tables": A.tables_of(res, c), "sentences": res.sentences, "verdicts": res.verdicts, "title": res.title,
            "tests": A.tests_made([*res.studies.values(), *res.curves.get("heuristic", {}).values()])}


def random_cases(n):
    """Comparisons with 6 to 10 pairs and curves with three levels, some with episodes lost to a machine, a budget stop or an own error, on either side."""
    for i in range(n):
        rng = np.random.default_rng(i)
        pairs, x = int(rng.integers(6, 11)), (0.0,) if i % 3 else (0.0, 0.5, 1.0)
        shape = (pairs, len(x))
        lead = rng.choice([-0.1, 0.0, 0.1])
        ppo = (0.5 + lead + rng.normal(0, 0.06, shape))[..., None] + rng.normal(0, 0.03, (*shape, 10))
        lost = {"lost": [], "crashed": [], "unplayed": []}
        for _ in range(int(rng.integers(0, 5))):
            at = int(rng.integers(pairs)), int(rng.integers(len(x)))
            who = ("ppo", (*at, int(rng.integers(10)) if rng.random() < 0.5 else slice(None))) if rng.random() < 0.6 else ("heuristic", (*at, 0))
            lost[rng.choice(list(lost))].append(who)
        yield i, data(ppo, 0.5 + rng.normal(0, 0.03, (*shape, 1)), x=x, gap=rng.uniform(0.5, 2.0, shape), **lost)


def of_random(n):
    out, nominal = {}, A.compare(data(np.full((12, 10), 0.62), [0.5] * 12), 0.0125)
    own, A.ALPHA["H4"] = A.ALPHA["H4"], 0.05  # at H4's own alpha few of these small cases would reject, and what follows a yes is compared too
    try:
        for i, d in random_cases(n):
            if len(d.x) == 1:
                s = A.compare(d, 0.025)
                out[f"comparison {i}"] = {
                    "rows": [A.study_row("H2", "C2.1", s, o, h) for h, o in ((A.MAIN, s.main), *((h, s.reruns[h.name]) for h in A.RERUNS if h.name in s.reruns))],
                    "said": [A.after(s), s.flags(True), s.left_out, s.fewer_seeds], "tests": A.tests_made([s]), "size": s.main.size[:2],
                    "seeds": s.seed_values() if s.main.n else None}
            else:
                x = A.curve(d, nominal, "s_b", "down")
                out[f"curve {i}"] = {
                    "rows": [A.curve_row(x, o, h) for h, o in ((A.MAIN, x.main), *((h, x.reruns[h.name]) for h in A.RERUNS if h.name in x.reruns))],
                    "said": [x.sentences(), x.sentences(abstract=True)], "points": A.point_rows(x), "tests": A.tests_made([x])}
    finally:
        A.ALPHA["H4"] = own
    return out


def dump(file, n):
    A.TEST_WORLDS, A.TEST_SEEDS = len(C.WORLDS), len(C.SEEDS)
    out = {}
    with tempfile.TemporaryDirectory() as root:
        for name, lab, families in campaigns(Path(root)):
            c = checked(lab, families)
            out[name] = printed(A.results(c, families), c)
    out |= of_random(n)
    Path(file).write_text(json.dumps(out, default=lambda v: v.tolist() if isinstance(v, np.ndarray) else str(v), indent=1))


def same(old, new, at=""):
    """(every difference, how many added fields)."""
    if isinstance(old, dict) and isinstance(new, dict):
        extra = {k for k in new.keys() - old.keys() if k in ADDED or k in NEW_TABLES and not new[k]}
        out, count = [f"{at}/{k}: only in {'today' if k in new else 'the older'}" for k in sorted(old.keys() ^ new.keys() - extra)], len(extra)
        for k in old.keys() & new.keys():
            found, n = same(old[k], new[k], f"{at}/{k}")
            out, count = out + found, count + n
        return out, count
    if isinstance(old, list) and isinstance(new, list):
        kept = [x for x in new if (x.get("text") if isinstance(x, dict) else x) not in BESIDE]
        if len(old) == len(kept):
            parts = [same(a, b, f"{at}/{i}") for i, (a, b) in enumerate(zip(old, kept, strict=True))]
            return [x for found, _ in parts for x in found], len(new) - len(kept) + sum(n for _, n in parts)
    if isinstance(old, str):
        for a, b in REWORDED.items():
            old = old.replace(a, b)
    return ([] if repr(old) == repr(new) else [f"{at}: {old!r} -> {new!r}"]), 0


def main(argv):
    if argv[0] == "dump":
        dump(argv[1], int(argv[2]) if len(argv) > 2 else 600)
        return 0
    old, new = (json.loads(Path(f).read_text()) for f in argv[1:3])
    found, added = same(old, new)
    print(f"{len(old)} constructed cases, {added} added fields, {len(found)} other differences")
    print("\n".join(found[:40]))
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
