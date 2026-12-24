"""Store gross margin implied by the assumed margin band (P30) and class shares (P37), before any data.

prof-advisor G1 r5 M2. Arithmetic on assumed values, not a result of the simulator and not a reading of
M5: the only input file is the T2.5 parameter file (P30 and P37 defaults), whose DATA rows are empty.

Usage: uv run python analysis/margin_band_estimate.py [configs/params/operating_t25.json]

What it computes, for protocol 13.5's margin check (RGM against the inclusive bounds 0.214 and 0.277):
- three margin cases: every SKU at its class's g_lo, at the band midpoint, or at g_hi. Under env_spec 5.2
  each SKU's margin is 1/b_hat_i inside its class band, so any elasticity outcome lies between the first
  and the last case;
- the store margin at list price, sum over classes of w_c * g_c, with w_c the class's revenue share.
  Revenue per SKU is unknown before T2.4, so w_c is taken as P37's SKU share (equal revenue per SKU, an
  assumption); the class values themselves bound the store value for any revenue weights;
- a spoilage what-if: perishable classes write off a share WR of the units they receive, at 0, 0.04 and
  0.12 (13.5's spoilage bounds used as hypothetical rates). With received = sold + spoiled and sales at
  list, spoilage_cost / revenue = WR / (1 - WR) * (1 - g). Markdowns are not modelled; they lower RGM
  further.
Outputs: stdout table, and result.json in $HARNESS_RUN_DIR when the harness sets it.
"""
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDS = (0.214, 0.277)  # protocol 13.5 margin set: Census ARTS rows 16, 34 (D-0117); Walmart FY2012-17 inside (D-0123)
WR_CASES = (0.0, 0.04, 0.12)  # protocol 13.5 spoilage bounds (D-0118), used here as hypothetical write-off rates


def class_rgm(g: float, wr: float) -> float:
    return g - wr / (1 - wr) * (1 - g)


def side(x: float) -> str:
    return "below" if x < BOUNDS[0] else "above" if x > BOUNDS[1] else "inside"


def main(path: str) -> dict:
    with open(path) as f:
        params = {p["id"]: p for p in json.load(f)["parameters"]}
    band = params["P30"]["default"]
    shares = params["P37"]["default"]
    w_per = shares["short"] + shares["medium"]
    cases = {
        "all_g_lo": (band["perishable"][0], band["non_perishable"][0]),
        "midpoint": (sum(band["perishable"]) / 2, sum(band["non_perishable"]) / 2),
        "all_g_hi": (band["perishable"][1], band["non_perishable"][1]),
    }
    rows = []
    for name, (g_p, g_n) in cases.items():
        for wr in WR_CASES:
            r_p = class_rgm(g_p, wr)
            store = w_per * r_p + (1 - w_per) * g_n
            rows.append({"case": name, "wr_perishable": wr, "perishable": round(r_p, 4),
                         "non_perishable": round(g_n, 4), "store_equal_revenue": round(store, 4),
                         "vs_bounds": side(store),
                         "store_range_any_weights": [round(min(r_p, g_n), 4), round(max(r_p, g_n), 4)]})
    assert class_rgm(0.3, 0.0) == 0.3 and side(BOUNDS[0]) == "inside" == side(BOUNDS[1])
    return {"input": str(pathlib.Path(path).resolve().relative_to(ROOT)), "p30_default": band,
            "p37_default": shares, "perishable_sku_share": w_per, "bounds": BOUNDS, "rows": rows,
            "label": "arithmetic on assumed values (P30, P37), not a result; no M5 value read"}


if __name__ == "__main__":
    out = main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "configs/params/operating_t25.json"))
    print(f"perishable SKU share {out['perishable_sku_share']}; bounds {out['bounds']}")
    print("case      WR    perishable  non-per  store(eq. rev.)  vs bounds  store, any weights")
    for r in out["rows"]:
        print(f"{r['case']:9} {r['wr_perishable']:.2f}  {r['perishable']:.4f}      {r['non_perishable']:.4f}"
              f"   {r['store_equal_revenue']:.4f}           {r['vs_bounds']:8}   {r['store_range_any_weights']}")
    if os.environ.get("HARNESS_RUN_DIR"):
        pathlib.Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps(out, indent=1))
