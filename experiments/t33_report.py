"""T3.3 after the cited runs: the before-and-after tables of docs/review_responses/T3.3-pass-D0288.md,
computed from run folders (the lead's request of 2026-12-25). It reads run folders and writes only
tables/*.md and result.json in $HARNESS_RUN_DIR. Every run it reads must be one of the run's --inputs.

    ./h run exec --actor <you> --arm t3.3-report --kind analysis --task T3.3 --inputs <the ids below> -- \\
        uv run --locked --no-editable python -m experiments.t33_report --lead-final R-... --lead-tested R-... \\
        --lead-r1 R-... --full-final R-... --full-tested R-... --full-r1 R-... --naive R-... --grid R-... \\
        --run2 R-... --quality R-... --ref-checks R-... --ref-naive R-... --ref-grid R-... --ref-tested R-...

"Before" is round 1's planner (lead-r1, full-r1) and the planner as D-0288 tested it (lead-tested,
full-tested); "after" is the final planner of D-0295 (lead-final, full-final, the cited runs).
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
LEVELS = (0, 2, 4, 6)
NAMED = (41, 13, 15, 2, 43)
RULES = ("age-aware", "base-stock")   # the two order-up-to kinds: rules of the heuristic's kind (B2.4)


def family(method):
    for f in ("age-blind", "base-stock", "age-aware"):
        if method.startswith(f):
            return f
    return method


def load(rid):
    d = RESULTS / rid
    rows = [json.loads(x) for x in (d / "checks.jsonl").read_text().splitlines() if x.strip()]
    q = d / "quality.json"
    return {"id": rid, "dir": d, "metrics": json.loads((d / "result.json").read_text())["metrics"], "rows": rows,
            "quality": json.loads(q.read_text()) if q.exists() else None}


def section(run, name):
    return [r for r in run["rows"] if r["section"] == name]


def by_level(run):
    """lead_time rows {d_L: {sku: row}}."""
    out = {}
    for r in section(run, "lead_time"):
        out.setdefault(r["d_L"], {})[r["sku"]] = r
    return out


def by_seed(run):
    """full_size_sku_bound rows {seed: {sku: row}}."""
    out = {}
    for r in section(run, "full_size_sku_bound"):
        out.setdefault(r["seed"], {})[r["sku"]] = r
    return out


def gap(rows):
    """D of one pair: the sum over its SKUs of J(oracle) - J(naive)."""
    return sum(r["J_oracle"] - r["J_naive"] for r in rows)


def kind_shares(pairs):
    """Protocol B2.4 (amendment draft): for each kind of plan, its share of the SKU-pairs, its share of the
    gap (the sum of J_i(oracle) - J_i(naive) over its SKU-pairs over the sum of D), and the mean over pairs
    of the pair's own share; the two order-up-to kinds together as "rules"; and how many age-aware plans
    have a markdown step of zero. pairs: a list of lists of SKU rows; pairs with D <= 0 are left out and
    listed."""
    kept = [p for p in pairs if gap(p) > 0]
    left_out = [i for i, p in enumerate(pairs) if gap(p) <= 0]
    n_all = sum(len(p) for p in kept)
    d_all = sum(gap(p) for p in kept)
    groups = {f: {f} for f in sorted({family(r["method"]) for p in kept for r in p})}
    groups["rules (age-aware + base-stock)"] = set(RULES)
    out = {}
    for name, pick in groups.items():
        sel = [[r for r in p if family(r["method"]) in pick] for p in kept]
        out[name] = {"skus": sum(len(s) for s in sel), "share_of_skus": sum(len(s) for s in sel) / n_all,
                     "share_of_gap": sum(gap(s) for s in sel) / d_all,
                     "mean_pair_share": sum(gap(s) / gap(p) for s, p in zip(sel, kept, strict=True)) / len(kept)}
    aware = [r for p in kept for r in p if family(r["method"]) == "age-aware"]
    out["age-aware with markdown step 0"] = {"skus": sum(r["method"].endswith("-g0") for r in aware)}
    return out, left_out


def ceiling(rows, skus, D):
    """Hindsight's bound minus the oracle, summed over the given SKUs, over D: a ceiling on the oracle's
    shortfall in expectation (it includes the value of perfect information), never an estimate of it."""
    return sum(r["bound"] - r["J_oracle"] for r in rows if r["sku"] in skus) / D


def mean_se(xs):
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) if len(xs) > 1 else float("nan")
    return m, sd / math.sqrt(len(xs))


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if "cpu" not in k}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def differences(a, b, sections):
    """How many values differ between two runs on the given sections, machine time left out: the metrics
    keys a section writes (by name prefix), its checks.jsonl rows, quality.json when "quality" is among them."""
    keys = {"expectimax": ("expectimax",), "sequences": ("sequence",), "hindsight": ("hindsight",),
            "monte_carlo": ("monte_carlo",), "branches": ("branches",), "route3": ("route3",),
            "quality": ("quality",), "naive_all": ("naive_all",), "grid": ("grid",)}
    n = 0
    for s in sections:
        for k in (k for k in set(a["metrics"]) | set(b["metrics"]) if k.startswith(keys[s]) and "cpu" not in k):
            n += strip(a["metrics"].get(k)) != strip(b["metrics"].get(k))
        ra, rb = [strip(r) for r in section(a, s)], [strip(r) for r in section(b, s)]
        n += abs(len(ra) - len(rb)) + sum(x != y for x, y in zip(ra, rb, strict=False))
    if "quality" in sections:
        qa, qb = strip(a["quality"]), strip(b["quality"])
        n += abs(len(qa) - len(qb)) + sum(x != y for x, y in zip(qa, qb, strict=False))
    return n


def md(headers, rows):
    def f(v):
        if isinstance(v, float):
            return f"{v:,.4g}" if abs(v) < 10 else f"{v:,.0f}"
        return str(v)
    return "\n".join(["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in rows]) + "\n"


def pct(x):
    return f"{100 * x:.1f}%"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for role in ("lead-final", "lead-tested", "lead-r1", "full-final", "full-tested", "full-r1", "naive", "grid",
                 "run2", "quality", "ref-checks", "ref-naive", "ref-grid", "ref-tested"):
        p.add_argument(f"--{role}", required=True)
    a = p.parse_args(argv)
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir:
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    declared = set(filter(None, os.environ.get("HARNESS_INPUTS", "").split(",")))
    ids = vars(a)
    missing = sorted(v for v in ids.values() if v not in declared)
    if missing:
        sys.exit(f"not among --inputs: {missing}")
    R = {k: load(v) for k, v in ids.items()}
    out, tables, m = Path(run_dir), {}, {}

    L = {k: by_level(R[k]) for k in ("lead_final", "lead_tested", "lead_r1")}
    F = {k: by_seed(R[k]) for k in ("full_final", "full_tested", "full_r1")}
    lm = {k: R[k]["metrics"]["lead_time"] for k in ("lead_final", "lead_tested", "lead_r1")}

    # 1. stated value and method per SKU, before and after, at every level (seed 0)
    rows, named = [], []
    for d in LEVELS:
        for i in sorted(L["lead_final"][d]):
            f, t, r = L["lead_final"][d][i], L["lead_tested"][d][i], L["lead_r1"][d][i]
            if f["method"] == "exact" and t["method"] == "exact" and r["method"] == "exact":
                continue
            row = [f"+{d}", i, r["method"], r["value"], t["method"], t["value"], f["method"], f["value"], f["value"] - r["value"]]
            rows.append(row)
            if i in NAMED:
                named.append(row)
    h = ["d_L", "SKU", "round 1", "stated", "as tested", "stated", "final", "stated", "final - round 1"]
    tables["stated_by_sku"] = md(h, rows)
    tables["stated_named_skus"] = md(h, sorted(named, key=lambda r: (NAMED.index(r[1]), r[0])))

    # 2. D and stated profit by level (seed 0), before and after
    rows = []
    for d in LEVELS:
        k = f"d_L_plus_{d}"
        row = [f"+{d}"]
        for run in ("lead_r1", "lead_tested", "lead_final"):
            x = lm[run][k]
            row += [x["J_oracle"] - x["J_naive"], x["expected_profit"], x["expected_profit_se"]]
        D1, Dt, Df = (lm[run][k]["J_oracle"] - lm[run][k]["J_naive"] for run in ("lead_r1", "lead_tested", "lead_final"))
        row += [Df - D1, pct(Df / D1 - 1), Df - Dt]
        rows.append(row)
        m[f"D_d_L_{d}"] = {run: lm[run][k]["J_oracle"] - lm[run][k]["J_naive"] for run in lm}
    tables["D_by_level"] = md(["d_L", "D r1", "stated r1", "se", "D tested", "stated tested", "se", "D final",
                               "stated final", "se", "D final - r1", "as a share", "D final - tested"], rows)

    # 3. D at nominal by seed, before and after; what changed realised against what changed stated
    sr = {k: {s["seed"]: s for s in R[k]["metrics"]["full_size"]["stated_and_realised_by_seed"]}
          for k in ("full_r1", "full_tested", "full_final")}
    rows, dD, dS = [], [], []
    for s in sorted(sr["full_final"]):
        r1, fi = sr["full_r1"][s], sr["full_final"][s]
        changed = [i for i in F["full_final"][s] if F["full_final"][s][i]["method"] != F["full_r1"][s][i]["method"]]
        dj = sum(F["full_final"][s][i]["J_oracle"] - F["full_r1"][s][i]["J_oracle"] for i in changed)
        D1, D2 = r1["J_oracle"] - r1["J_naive"], fi["J_oracle"] - fi["J_naive"]
        dD.append(D2 - D1)
        dS.append(fi["expected_profit"] - r1["expected_profit"])
        rows.append([s, D1, D2, D2 - D1, len(changed), dj, r1["expected_profit"], fi["expected_profit"],
                     fi["expected_profit"] - r1["expected_profit"], math.hypot(r1["expected_profit_se"], fi["expected_profit_se"])])
    tables["D_nominal_by_seed"] = md(["seed", "D r1", "D final", "realised change", "SKUs whose plan changed",
                                      "their realised change", "stated r1", "stated final", "stated change",
                                      "se of the stated change (independent)"], rows)
    m["nominal_D_change_mean_se"] = mean_se(dD)
    m["nominal_stated_change_mean_se"] = mean_se(dS)
    tables["nominal_change_over_seeds"] = md(["change, final - round 1, over seeds 0 to 3", "mean", "se from the 4 seeds"],
                                             [["realised D", *mean_se(dD)], ["stated value", *mean_se(dS)]])

    # 4. exactly planned SKUs unchanged, row for row (the planner's fields; hindsight's are table 7)
    fields = ("method", "value", "J_oracle", "J_naive")
    exact = {"lead": [0, 0], "full": [0, 0]}
    for d in LEVELS:
        for i, f in L["lead_final"][d].items():
            if f["method"] == "exact":
                exact["lead"][0] += 1
                exact["lead"][1] += any(f[k] != L["lead_tested"][d][i][k] or f[k] != L["lead_r1"][d][i][k] for k in fields)
    for s in F["full_final"]:
        for i, f in F["full_final"][s].items():
            if f["method"] == "exact":
                exact["full"][0] += 1
                exact["full"][1] += any(f[k] != F["full_tested"][s][i][k] or f[k] != F["full_r1"][s][i][k] for k in fields)
    m["exact_rows_and_rows_changed"] = exact
    tables["exact_unchanged"] = md(["run", "rows planned exactly (final)", "rows that differ from tested or round 1"],
                                   [["lead_time, 4 levels, seed 0", *exact["lead"]],
                                    ["full_size, seeds 0 to 3", *exact["full"]]])

    # 5. the ceiling on the fixed set and on each level's own set, with the split by kind; bound - incumbent
    fixed = sorted({i for d in LEVELS for i, r in L["lead_final"][d].items() if r["method"] != "exact"})
    rows, split = [], []
    for d in LEVELS:
        Ds = {k: gap(L[k][d].values()) for k in L}
        own = {i for i, r in L["lead_final"][d].items() if r["method"] != "exact"}
        fin = L["lead_final"][d].values()
        x = lm["lead_final"][f"d_L_plus_{d}"]
        t = lm["lead_tested"][f"d_L_plus_{d}"]
        rows.append([f"+{d}", pct(ceiling(L["lead_r1"][d].values(), set(fixed), Ds["lead_r1"])),
                     pct(ceiling(L["lead_tested"][d].values(), set(fixed), Ds["lead_tested"])),
                     pct(ceiling(fin, set(fixed), Ds["lead_final"])), pct(ceiling(fin, own, Ds["lead_final"])),
                     t["bound_minus_incumbent"], x["bound_minus_incumbent"], pct(x["bound_minus_incumbent"] / Ds["lead_final"])])
        for k in sorted({family(L["lead_final"][d][i]["method"]) for i in fixed}):
            sel = {i for i in fixed if family(L["lead_final"][d][i]["method"]) == k}
            split.append([f"+{d}", k, len(sel), pct(ceiling(fin, sel, Ds["lead_final"]))])
        m[f"ceiling_fixed_d_L_{d}"] = ceiling(fin, set(fixed), Ds["lead_final"])
    m["fixed_set"] = fixed
    tables["fixed_set"] = md(["SKUs in the fixed set", "SKUs"], [[len(fixed), ", ".join(map(str, fixed))]])
    tables["ceiling"] = md(["d_L", "fixed set, r1", "fixed set, tested", "fixed set, final", "own set, final",
                            "bound - incumbent, tested", "bound - incumbent, final", "over D, final"], rows)
    tables["ceiling_by_kind"] = md(["d_L", "kind at that level", "SKUs of the fixed set", "ceiling over D, final"], split)

    # 6. shares by kind of plan (B2.4): nominal pooled over seeds 0 to 3, and each level at seed 0
    def share_rows(level, sh, with_rules):
        for k, v in sh.items():
            if k.startswith("rules") and not with_rules:
                continue
            if "share_of_skus" in v:
                yield [level, k, v["skus"], pct(v["share_of_skus"]), pct(v["share_of_gap"]), pct(v["mean_pair_share"])]
            else:
                yield [level, k, v["skus"], "", "", ""]
    rows = []
    sh, left = kind_shares([list(F["full_final"][s].values()) for s in sorted(F["full_final"])])
    m["shares_nominal_seeds_0_3"], m["shares_left_out_nominal"] = sh, left
    rows += share_rows("0, seeds 0 to 3", sh, False)
    for d in LEVELS:
        sh, _ = kind_shares([list(L["lead_final"][d].values())])
        m[f"shares_d_L_{d}"] = sh
        rows += share_rows(f"+{d}, seed 0", sh, d > 0)
    tables["shares_by_kind"] = md(["level", "kind of plan", "SKU-pairs", "share of SKUs", "share of the gap",
                                   "mean of the pairs' shares"], rows)

    # 7. hindsight per SKU equal between the final and the tested planner (it does not depend on the planner)
    hk = ("bound", "incumbent", "bound_method", "bound_status")
    hd = {"lead": sum(any(L["lead_final"][d][i][k] != L["lead_tested"][d][i][k] for k in hk) for d in LEVELS for i in L["lead_final"][d]),
          "full": sum(any(F["full_final"][s][i][k] != F["full_tested"][s][i][k] for k in hk) for s in F["full_final"] for i in F["full_final"][s])}
    m["hindsight_rows_that_differ"] = hd
    tables["hindsight_equal"] = md(["run", "rows", "rows that differ in bound, incumbent, method or status"],
                                   [["lead_time against the tested planner", sum(len(v) for v in L["lead_final"].values()), hd["lead"]],
                                    ["full_size against the tested planner", sum(len(v) for v in F["full_final"].values()), hd["full"]]])

    # 8. the cited runs against their references (expected outcome, 594334d)
    ref = {"run 2 against its reference": differences(R["run2"], R["ref_checks"], ["expectimax", "sequences", "hindsight", "monte_carlo", "branches", "route3"]),
           "quality against its reference": differences(R["quality"], R["ref_checks"], ["quality"]),
           "naive_all against its reference": differences(R["naive"], R["ref_naive"], ["naive_all"]),
           "grid against its reference": differences(R["grid"], R["ref_grid"], ["grid"]),
           "run 2 against the tested planner, brute force and route3 (prediction 1)":
               differences(R["run2"], R["ref_tested"], ["expectimax", "sequences", "hindsight", "monte_carlo", "route3"]),
           "run 2 against the tested planner, branches": differences(R["run2"], R["ref_tested"], ["branches"]),
           "quality against the tested planner (prediction 2)": differences(R["quality"], R["ref_tested"], ["quality"])}
    m["reference_differences"] = ref
    tables["references"] = md(["comparison", "values that differ (CPU left out)"], [[k, v] for k, v in ref.items()])

    # 9. prediction 4: SKUs whose extended choice in the grid run was a z = 2.5 or 3 cell, and the stated change
    grid_rows = section(R["ref_grid"], "grid")
    gm = R["ref_grid"]["metrics"]["grid"]
    rows = []
    for d in LEVELS:
        ext = [g for g in grid_rows if g["d_L"] == d and family(g["method_extended"]) == "age-aware"
               and (g["method_extended"].startswith("age-aware-z+2.5") or g["method_extended"].startswith("age-aware-z+3"))]
        hit = sum(L["lead_final"][d][g["sku"]]["method"].startswith(("age-aware-z+2.5", "age-aware-z+3")) for g in ext)
        change = sum(L["lead_final"][d][i]["value"] - L["lead_tested"][d][i]["value"] for i in L["lead_final"][d]
                     if L["lead_final"][d][i]["method"] != "exact")
        rows.append([f"+{d}", len(ext), hit, gm[f"d_L_plus_{d}"]["gain_extension"], change])
    tables["prediction_4"] = md(["d_L", "SKUs whose extended choice was z 2.5 or 3", "of them, final plays z 2.5 or 3",
                                 "grid's extension gain (400 paths)", "stated change, final - tested (200 paths)"], rows)

    # 10. prediction 5: oracle-list at full size, tested against final
    rows = []
    for reg in ("free", "constrained"):
        t, f = R["full_tested"]["metrics"]["full_size"][reg]["oracle-list"], R["full_final"]["metrics"]["full_size"][reg]["oracle-list"]
        rows.append([reg, t["J"], f["J"], t["expected_profit"], f["expected_profit"], t["methods"] == f["methods"]])
    tables["prediction_5"] = md(["regime", "oracle-list J tested", "J final", "stated tested", "stated final", "same methods"], rows)

    # 11. prediction 6: naive_all
    rows = []
    for k, v in R["naive"]["metrics"]["naive_all"].items():
        rows.append([k, v["skus_not_exact"], v["D_stated"], ", ".join(map(str, v["naive_ahead_beyond_1_96_se"])) or "-",
                     v["shortfall_beyond_se"], f"{100 * v['shortfall_beyond_se_over_D']:.4f}%"])
    tables["prediction_6"] = md(["level and seed", "SKUs not exact", "stated D", "naive ahead beyond 1.96 se",
                                 "their shortfall", "over D"], rows)

    # 12. the age-aware plans by z and by g, at each level (seed 0) and at nominal over seeds 0 to 3; z = 3 is the top
    def zg(rows_):
        z, g = {}, {}
        for r in rows_:
            if family(r["method"]) == "age-aware":
                zz, gg = r["method"][len("age-aware-z"):].rsplit("-g", 1)
                z[float(zz)] = z.get(float(zz), 0) + 1
                g[int(gg)] = g.get(int(gg), 0) + 1
        return z, g
    rows = []
    for name, rows_ in [("0, seeds 0 to 3", [r for s in F["full_final"] for r in F["full_final"][s].values()])] + \
            [(f"+{d}, seed 0", list(L["lead_final"][d].values())) for d in LEVELS]:
        z, g = zg(rows_)
        rows.append([name, sum(z.values()), ", ".join(f"{k:+g}: {v}" for k, v in sorted(z.items())),
                     ", ".join(f"{k}: {v}" for k, v in sorted(g.items())), z.get(3.0, 0)])
    tables["age_aware_z_g"] = md(["level", "age-aware plans", "by z", "by g", "at the top, z = 3"], rows)

    # 13. the label of oracle_vs_naive_seeds_0_3, against the rows
    lab = R["full_final"]["metrics"]["full_size"]["oracle_vs_naive_seeds_0_3"]
    rows_split = {}
    for s in F["full_final"]:
        for r in F["full_final"][s].values():
            rows_split[family(r["method"])] = rows_split.get(family(r["method"]), 0) + 1
    m["label_check"] = {"metric_label_sku_seeds": {k: v["sku_seeds"] for k, v in lab.items()}, "rows_by_kind": rows_split}

    (out / "tables").mkdir(exist_ok=True)
    for name, text in tables.items():
        (out / "tables" / f"{name}.md").write_text(text)
    (out / "result.json").write_text(json.dumps({"metrics": m, "inputs": ids}, indent=1, default=float) + "\n")
    print("tables:", ", ".join(sorted(tables)))


if __name__ == "__main__":
    main()
