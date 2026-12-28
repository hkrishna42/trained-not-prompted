"""What becomes of s_i where an item's own prices say little (prof-stats' first question in the review of T2.4a)? The fit
takes the spread omega as known once it has estimated it (env_spec 5.2, E2). One recovery set gives three values of omega,
one for each department, so this looks at many. Not a test module: pytest does not collect it. Run it under ./h run exec:

    uv run --locked --no-editable python -m tests.calibration.seldom_t24a expected
    uv run --locked --no-editable python -m tests.calibration.seldom_t24a repeated [--jobs N]

- expected: no fit, and no sale enters. The prices and true values of the set recovery-seldom give the information that each
  item's own prices hold on its elasticity, its stores' levels and trends taken out. Then a normal model, in which an item's
  own estimate is its true elasticity and noise with that information, and nothing but the estimate of omega can go wrong.
- repeated: the primary fit at the true specification, on sets that differ from recovery-seldom in the seed alone.

Both tell every number twice, with omega estimated and with omega held at the set's true value. $HARNESS_RUN_DIR/result.json
gives the errors of ln|beta_i| in s_i ("log") and of beta_i in its own standard error ("plain"), apart for the items whose
own prices have at least half the weight in their estimate ("own") and for those that rest on their department.

"drawn_skus", for prof-stats' second opinion (event 3349, "where I differ", c): in the repeat, the errors of ln|beta_i| in s_i
of the SKUs labelled `data` or `weak` alone, which are those whose s_i reaches a world, by label and by omega at its floor or
above it. This was written before its first run. IT SETS NOTHING: it has no limit and no criterion, and whatever it shows, the
fit, s_i and the labels stay as they are. The criterion of 87% and 1.7 is another one, on "department", and is judged as before.

ADDED AFTER THE FIGURES WERE KNOWN (event 3587), and again nothing is set by it. No limit goes with either, and the criterion is
judged on the coverage and the root mean square z themselves, as before:
- beside each coverage of a pooled group, the number of departments with at least one of its SKUs ("in_departments") and the
  coverage's standard error with the department as the unit ("coverage95_se");
- "drawn_skus_with_omega_held": the same SKUs as in "drawn_skus", at the same places in the table, with the estimates that the
  same sets give when omega is held at its true value. What is left of the shortfall there is not omega's uncertainty.
"""
import argparse
import json
import math
import os
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np

from analysis.calibration import fit, m5, model, recovery, rules, simulate

SET, DRAWN_SETS, FITTED_SETS = "recovery-seldom", 2000, 200
AT_FLOOR = 1.001 * model.OMEGA_MIN
GROUPS, KINDS = ("own", "department"), ("estimated", "held")


def truth_of(folder) -> recovery.Truth:
    return recovery.Truth(json.loads((Path(folder) / m5.NOTE).read_text()))


# ---------------------------------------------------------------- the errors
def pooled(departments) -> dict:
    """recovery.compared over all pairs, given as one list for each department. The department is the unit of the coverage's
    standard error, since each is fitted alone and its SKUs share beta_d and omega: with h hits among the n SKUs of a department,
    p the coverage and R departments that have any, sqrt(R / (R - 1) sum (h - p n)^2) / sum n (event 3587); None if R is 1."""
    departments = [pairs for pairs in departments if pairs]
    if not departments:
        return {"n": 0}
    out, R = recovery.compared(*zip(*(x for pairs in departments for x in pairs), strict=True)), len(departments)
    n = np.array([len(pairs) for pairs in departments])
    hits = n * [recovery.compared(*zip(*pairs, strict=True))["coverage95"] for pairs in departments]
    return {**out, "in_departments": R, "coverage95_se": math.sqrt(R / (R - 1) * ((hits - out["coverage95"] * n) ** 2).sum()) / out["n"] if R > 1 else None}


def table(rows) -> dict:
    """The rows' errors pooled. A row is one department: its omega, and by group the pairs that recovery.compared takes."""
    omega = np.array([r["omega"] for r in rows])
    out = {"departments": len(rows), "omega_at_its_floor": float((omega < AT_FLOOR).mean()), "omega_quantiles": np.quantile(omega, [0.05, 0.25, 0.5, 0.75, 0.95]).tolist()}
    for g in GROUPS:
        log = [r[g] for r in rows]
        plain = [[((-math.exp(b), s * math.exp(b)), -math.exp(true)) for (b, s), true in pairs] for pairs in log]
        out[g] = {name: x for name, by in (("log", log), ("plain", plain)) if (x := pooled(by))["n"]}
    return out


def of_drawn_skus(rows, kind: str = "estimated") -> dict:
    """The errors of ln|beta| in s for the SKUs that a world draws, pooled over the rows of `fitted`. The labels and the place of
    omega are those of the fit in both kinds, so that the same SKUs are compared."""
    where = {"any omega": rows, "omega at its floor": [r for r in rows if r["estimated"]["omega"] < AT_FLOOR], "omega above its floor": [r for r in rows if r["estimated"]["omega"] >= AT_FLOOR]}
    return {name: {k: pooled([[x for source in sources for x in r["drawn"][kind][source]] for r in on]) for k, on in where.items()}
            for name, sources in (("data", ["data"]), ("weak", ["weak"]), ("data and weak", fit.DRAWN))}


def of_one_set(sets) -> dict:
    """What a single set shows of ln|beta|: the 2.5%, 50% and 97.5% points over the sets, each a list of rows."""
    out = {}
    for g in GROUPS:
        each = [recovery.compared(*zip(*pairs, strict=True)) for rows in sets if (pairs := [x for r in rows for x in r[g]])]
        out[g] = {k: np.quantile([e[k] for e in each], [0.025, 0.5, 0.975]).tolist() for k in ("n", "coverage95", "rms_z", "median_abs_error")}
    return out


# ---------------------------------------------------------------- before any fit
def informations(s: fit.Sample, truth: recovery.Truth) -> np.ndarray:
    """By item: what its own prices say of its elasticity at the true values, its stores' levels and trends taken out."""
    p = model.Problem(s.data, s.mask(keep_suspect=True), False)
    theta = truth.start(s, p)
    mu, k, q = np.exp(p.linear(theta)), np.exp(theta[p.at["log_k"]])[:, None], s.data.q
    w, a = p.mask * k * mu / (k + mu), np.stack([np.ones(len(s.data.years)), s.data.years])
    cross, gram = np.einsum("at,jt->ja", a, w * q), np.einsum("at,jt,bt->jab", a, w, a)
    return np.bincount(s.data.item, (w * q**2).sum(axis=1) - np.einsum("ja,ja->j", cross, np.linalg.solve(gram, cross[..., None])[..., 0]))


def spread(b, v) -> float:
    """omega in the normal model: the largest solution of n omega^2 = sum(u_i^2 + Var u_i), or the floor if there is none."""
    w = np.exp(np.linspace(math.log(model.OMEGA_MIN), math.log(30), 1600))
    at = w[:, None] ** 2 + v
    share, var_mean = w[:, None] ** 2 / at, 1 / (1 / at).sum(axis=1)
    u = share * (b - ((b / at).sum(axis=1) * var_mean)[:, None])
    gap = (u**2 + w[:, None] ** 2 * (1 - share) + share**2 * var_mean[:, None]).mean(axis=1) / w**2 - 1
    falls = np.flatnonzero((gap[:-1] > 0) & (gap[1:] <= 0))
    return model.OMEGA_MIN if not len(falls) else float(np.interp(0, -gap[(at := falls[-1]):at + 2], w[at:at + 2]))


def drawn(mean: float, sd: float, information, rng) -> dict:
    """One department of the normal model, its true elasticities drawn as simulate.py draws them."""
    v = 1 / np.maximum(information, 1e-12)  # an item whose price never moves
    true = np.minimum(rng.normal(mean, sd, len(v)), -0.1)
    b, out = true + rng.normal(0, np.sqrt(v)), {}
    for kind, w in (("estimated", spread(b, v)), ("held", sd)):
        at = w**2 + v
        share, var_mean = w**2 / at, 1 / (1 / at).sum()
        estimate = share * b + (1 - share) * (b / at).sum() * var_mean
        se = np.sqrt(w**2 * (1 - share) + (1 - share) ** 2 * var_mean)
        out[kind] = {"omega": w, **{g: [((math.log(-e), x / -e), math.log(-t)) for e, x, t, own in zip(estimate, se, true, share >= 0.5, strict=True)
                                        if e < 0 and own == (g == "own")] for g in GROUPS}}
    return out


def expected() -> dict:
    with tempfile.TemporaryDirectory() as folder:
        note = simulate.generate(SET, simulate.load_set(SET), folder)
        truth = truth_of(folder)
        says = {s.dept: informations(s, truth) for s in recovery.samples(folder, model.Spec(**note["set"]["spec"]))}
    sd, rng, at_truth = truth.values["elasticity_sd"], np.random.default_rng(note["set"]["seed"]), np.concatenate(list(says.values()))
    sets = [[drawn(truth.values["elasticity_mean"][d], sd, x, rng) for d, x in says.items()] for _ in range(DRAWN_SETS)]
    of = lambda kind: [[r[kind] for r in rows] for rows in sets]
    weight = at_truth / (at_truth + sd**-2)
    return {"items": len(weight), "items_whose_price_never_moves": int((at_truth < 1e-9).sum()), "items_that_rest_on_their_department_at_the_true_omega": int((weight < 0.5).sum()),
            "drawn_sets": DRAWN_SETS, **{kind: table([r for rows in of(kind) for r in rows]) for kind in KINDS}, "one_set": {kind: of_one_set(of(kind)) for kind in KINDS}}


# ---------------------------------------------------------------- the fit itself
def fitted(folder, spec: model.Spec) -> list[dict]:
    """The primary fit of each department, with omega estimated and with omega held, and the source each gives an SKU."""
    truth, samples = truth_of(folder), recovery.samples(folder, spec)
    items = [i for s in samples for i in s.items]
    band = json.loads(fit.OPERATING.read_text())["classification_band"]
    bands, sd, out = {i: rules.band_of(c, band) for i, c in zip(items, rules.shelf_classes(items), strict=True)}, truth.values["elasticity_sd"], []
    for s in samples:
        row, sources, rests, pairs = {}, {}, {}, {}
        for kind in KINDS:
            with patch.object(model, "_spread", model._spread if kind == "estimated" else lambda *_: sd):
                f = model.fit(s.data, s.mask(keep_suspect=False), spec.zero_inflated)
            e = fit.elasticities(f)
            row[kind] = {"omega": f.omega, **recovery.log_elasticities(s, f, truth)}
            sources[kind] = [rules.source_of(b, x, bands[i])["source"] for i, b, x in zip(s.items, e["beta"], e["s"], strict=True)]
            rests[kind] = ["own" if x >= 0.5 else "department" for x in e["own_weight"]]
            # log_elasticities gives each group's pairs in the items' order, without an estimate of the wrong sign
            pairs[kind] = {i: pair for g in GROUPS for i, pair in zip([i for i, r, b in zip(s.items, rests[kind], e["beta"], strict=True) if r == g and b < 0], row[kind][g], strict=True)}
        label = dict(zip(s.items, sources["estimated"], strict=True))
        row["drawn"] = {kind: {source: [pair for i, pair in pairs[kind].items() if label[i] == source] for source in fit.DRAWN} for kind in KINDS}
        row["labels"] = {g: Counter(f"{a}, with omega held {b}" for a, b, x in zip(sources["estimated"], sources["held"], rests["estimated"], strict=True) if x == g) for g in GROUPS}
        out.append(row)
    return out


def one(seed: int) -> list[dict]:
    s = simulate.load_set(SET) | {"seed": seed}
    with tempfile.TemporaryDirectory() as folder:
        simulate.generate(SET, s, folder)
        return fitted(folder, model.Spec(**s["spec"]))


def repeated(jobs: int) -> dict:
    seeds = [1000 * simulate.load_set(SET)["seed"] + r for r in range(1, FITTED_SETS + 1)]
    with ProcessPoolExecutor(jobs) as pool:
        sets = list(pool.map(one, seeds))
    rows = [r for x in sets for r in x]
    return {"seeds": [seeds[0], seeds[-1]], "fitted_sets": len(sets), **{kind: table([r[kind] for r in rows]) for kind in KINDS},
            "estimated_where_omega_is_above_its_floor": table([r["estimated"] for r in rows if r["estimated"]["omega"] >= AT_FLOOR]),
            "drawn_skus": of_drawn_skus(rows), "drawn_skus_with_omega_held": of_drawn_skus(rows, "held"),
            "labels": {g: dict(sum((r["labels"][g] for r in rows), Counter()).most_common()) for g in GROUPS}, "one_set": {kind: of_one_set([[r[kind] for r in x] for x in sets]) for kind in KINDS}}


def main() -> None:
    p = argparse.ArgumentParser(prog="python -m tests.calibration.seldom_t24a", description="s_i where an item's own prices say little.")
    p.add_argument("what", choices=("expected", "repeated"))
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=2, help="processes")
    a = p.parse_args()
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, spec = fit.code_version(), simulate.load_set(SET)  # first, since either may be edited meanwhile
    got = expected() if a.what == "expected" else repeated(a.jobs)
    e = got["estimated"]
    result = {"metrics": {"departments": e["departments"], "omega_at_its_floor": e["omega_at_its_floor"], "coverage95_department": e["department"]["log"]["coverage95"], "rms_z_department": e["department"]["log"]["rms_z"]},
              "data_origin": "simulated", "set": spec, "code": code, "what": a.what, **got}
    Path(out, "result.json").write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("set", "code")}, indent=1))


if __name__ == "__main__":
    main()
