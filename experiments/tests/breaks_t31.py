"""Deliberate breaks of experiments/arms/heuristic.py (class H* as D-0268 amends it) and of the runner's count of
unstocked SKU-days (D-0300), for T3.1. Not a test module: pytest does not collect it. Run from the repository root,
one process at a time (about five minutes), under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t31.py

Each break is an exact text replacement, whose text must occur exactly once, in a copy of the checkout.
test_heuristic.py and nothing else runs against each copy, up to its first failure, and against an unchanged
copy, which must pass. A break is caught when a test fails (pytest exit 1). SURVIVES names the breaks that no
test can catch, with the reason. Writes breaks.json and result.json into $HARNESS_RUN_DIR (or argv[1])."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARM, RUNNER = "experiments/arms/heuristic.py", "experiments/evaluate.py"
BREAKS = [
    # theta and the constants of the class
    (ARM, '"m_Q": (0.0, 1.0),  ', '"m_Q": (1.0, 1.0),  '),
    (ARM, '"D": (2, 1, 0),  ', '"D": (2, 1, 1),  '),
    (ARM, "LIFT_CAP = 8.0", "LIFT_CAP = 9.0"),
    (ARM, "LOOK = 2.0", "LOOK = 1.0"),
    (ARM, "LOOK = 2.0", "LOOK = 4.0"),
    (ARM, "if H < MIN_DAYS:", "if H < MIN_DAYS - 1:"),
    # the lift and the case rule
    (ARM, "mult ** -b", "mult ** b"),
    (ARM, "n * pdtrc(n, mean) + mean * pdtr(n - 1, mean)", "np.minimum(n, mean)"),
    (ARM, "n * pdtrc(n, mean)", "n * pdtrc(n - 1, mean)"),
    (ARM, '(rate * obs["shelf_life"])[:, None] * lift(MULT, p / (p - c))', '(rate * obs["shelf_life"])[:, None]'),
    (ARM, '(rate * obs["shelf_life"])[:, None]', "(rate * 7)[:, None]"),
    (ARM, "earns = p * MULT * sold", "earns = p * sold"),
    (ARM, ' - obs["disposal_rate"][0] * c * (n - sold)', ""),
    (ARM, '(n - sold) - obs["order_fee"][0]', "(n - sold)"),
    (ARM, 'np.arange(8) >= obs["price_range"][:, :1]', 'np.arange(8) > obs["price_range"][:, :1]'),
    (ARM, 'np.arange(8) >= obs["price_range"][:, :1]', "np.arange(8) >= 0"),
    (ARM, "np.arange(8) <= top[:, None]", "np.arange(8) < 8"),
    (ARM, "np.arange(8) <= top[:, None]", "np.arange(8) <= 5"),
    (ARM, "base = np.where(life > 0, best, top)", "base = top"),
    (ARM, "base = np.where(life > 0, best, top)", "base = best"),
    (ARM, "(life == 0) | (earns > 0)", "(earns > 0)"),
    (ARM, "wanted & (net <= s)", "(net <= s)"),
    # the second look
    (ARM, " | (earns > 0) | look", " | (earns > 0)"),
    (ARM, "look = ~stocked[:, -H:].any(axis=1) & (best_case(LOOK * rate, top, obs)[1] > 0)", "look = ~stocked[:, -H:].any(axis=1)"),
    (ARM, "look = ~stocked[:, -H:].any(axis=1) & ", "look = "),
    (ARM, "~stocked[:, -H:].any(axis=1)", "~stocked[:, -H + 1:].any(axis=1)"),
    # the days the estimate uses
    (ARM, '(theta["w"] or H)', "H"),
    (ARM, 'axis=1)[:, ::-1] <= (theta["w"] or H)', 'axis=1)[:, ::-1] < (theta["w"] or H)'),
    (ARM, "stocked = ~out | (sold > 0)", "stocked = ~out"),
    (ARM, "stocked = ~out | (sold > 0)", "stocked = np.ones_like(out)"),
    (ARM, "np.concatenate([past, new[:, :, -1:]], axis=2)", "new"),
    (ARM, "np.cumsum(stocked[:, ::-1], axis=1)[:, ::-1]", "np.cumsum(np.ones_like(stocked)[:, ::-1], axis=1)[:, ::-1]"),
    # a sold-out day
    (ARM, "mean * gammainc(sold - 1, mean)", "mean * gammainc(sold, mean)"),
    (ARM, "out=sold.copy(), where=tail > 1e-300", "out=np.zeros_like(sold), where=tail > 1e-300"),
    (ARM, "np.where(out, at_least(np.maximum(sold, 1), expected), sold)", "sold"),
    (ARM, "@ profile @ on.T) * charged", "@ profile @ on.T)"),
    (ARM, '(obs["category"] @ profile @ on.T) * charged', "charged"),
    (ARM, "rate = (sold / charged * days).sum(axis=1) / n", "rate = (sold * days).sum(axis=1) / n"),
    # the estimate
    (ARM, "sold) / charged * days", "sold) * days"),
    (ARM, "np.maximum(mean, 1 / (2 * H))", "mean"),
    (ARM, "1 / (2 * H)", "1 / H"),
    (ARM, "1 / (2 * H)", "1 / 56"),
    (ARM, "np.maximum(n - 1, 1)", "np.maximum(n, 1)"),
    (ARM, "mean[:, None] * (omega @ on.T)) * days", "mean[:, None]) * days"),
    (ARM, "(omega @ on.T)) * days", "(omega @ on.T))"),
    (ARM, "up = lift(MULT[base], b)", "up = 1.0"),
    (ARM, "spread * up, np.sqrt(mu)", "spread, np.sqrt(mu)"),
    (ARM, "np.maximum(spread * up, np.sqrt(mu))", "spread * up"),
    # weekday factors
    (ARM, "(today + np.arange(-out.shape[1], 0)) % 7", "(today + 1 + np.arange(-out.shape[1], 0)) % 7"),
    (ARM, "out=profile.copy()", "out=np.ones_like(profile)"),
    (ARM, 'if theta["weekday"]:', "if True:"),
    (ARM, "(today + h) % 7", "(today + 1 + h) % 7"),
    (ARM, "h <= L[:, None]", "h < L[:, None]"),
    # the order levels
    (ARM, "life <= SHORT", "life < SHORT"),
    (ARM, "np.sqrt(L + 1)", "np.sqrt(L)"),
    (ARM, "s = mu * ahead + z", "s = mu * (L + 1) + z"),
    (ARM, '2 * obs["order_fee"]', 'obs["order_fee"]'),
    (ARM, 'theta["m_Q"][0] * np.minimum(eoq, mu * life)', 'theta["m_Q"][0] * eoq'),
    (ARM, 'theta["m_Q"][0] * np.minimum', 'theta["m_Q"][1] * np.minimum'),
    (ARM, 'theta["m_Q"][1] * eoq', 'theta["m_Q"][0] * eoq'),
    (ARM, "mu * (L + life), np.inf", "mu * life, np.inf"),
    (ARM, "mu * (L + life), np.inf", "mu * (L + life), mu * L"),
    (ARM, "return s, np.maximum(s, np.minimum(s + q, cap))", "return s, np.minimum(s + q, cap)"),
    # the order
    (ARM, "left <= k", "left < k"),
    (ARM, "(life[:, None] > 0) & (left <= k)", "left <= k"),
    (ARM, 'obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)', 'obs["on_hand"].sum(axis=1)'),
    (ARM, "k <= np.minimum(L + 1, life)", "k <= np.minimum(L, life)"),
    (ARM, "k <= np.minimum(L + 1, life)", "k <= np.minimum(L + 2, life)"),
    (ARM, "range(1, int(L.max()) + 2)", "range(1, int(L.max()) + 1)"),
    (ARM, "range(1, int(L.max()) + 2)", "range(1, int(L.max()) + 3)"),
    (ARM, "net = ip - outdating", "net = ip"),
    (ARM, "expiring(k) - mu * k", "expiring(k) - mu"),
    (ARM, 'np.ceil(np.round((S - net) / obs["case_pack"], 9))', 'np.ceil((S - net) / obs["case_pack"])'),
    (ARM, "(net <= s) & (net < S)", "(net < s) & (net < S)"),
    (ARM, "(net <= s) & (net < S)", "(net < S)"),
    (ARM, "np.minimum(cases, q_max)", "cases"),
    # the price
    (ARM, "expiring(k) > theta", "expiring(k) >= theta"),
    (ARM, 'theta["m_psi"] * mu * k', 'theta["m_psi"] * mu'),
    (ARM, 'theta["m_psi"] * mu * k', "mu * k"),
    (ARM, "np.minimum(price, base - depth)", "base - depth"),
    (ARM, "np.minimum(price, base - depth)", "np.minimum(price, top - depth)"),
    (ARM, "ip > S + m_O * mu", "ip >= S + m_O * mu"),
    (ARM, "ip > S + m_O * mu", "net > S + m_O * mu"),
    (ARM, "np.minimum(price, base - D_O)", "base - D_O"),
    (ARM, "np.clip(price, lo, hi)", "price"),
    (ARM, 'LIST + theta["b"]', "LIST"),
    # the runner's count of unstocked SKU-days
    (RUNNER, "assert T >= true.L.max()", "assert T >= 0"),
    (RUNNER, "[:, None] < true.L, rec", "[:, None] < true.L - 1, rec"),
    (RUNNER, "[:, None] < true.L, rec", "[:, None] <= true.L, rec"),
    (RUNNER, 'rec["on_hand_initial"] + transit + net', 'rec["on_hand_initial"] + net'),
    (RUNNER, 'rec["order_placed"] * true.pack - rec', 'rec["order_placed"] - rec'),
    (RUNNER, '- rec["sales"] - rec["spoiled"]', '- rec["sales"]'),
    (RUNNER, "net.cumsum(axis=0) - net", "net.cumsum(axis=0)"),
    (RUNNER, '(position == 0) & (rec["order_requested"] == 0)', "position == 0"),
    (RUNNER, 'rec["order_placed"] * true.pack - rec', 'rec["arrivals"] - rec'),
    (RUNNER, "int(bare[:, cls == k].sum())", "int(bare.sum())"),
]
SURVIVES = {
    "range(1, int(L.max()) + 2) -> range(1, int(L.max()) + 3)":
        "the extra pass changes nothing: k <= min(L + 1, SL) is false for every SKU there",
}


def judge(work, file, old, new):
    dst = Path(tempfile.mkdtemp(dir=work))
    for d in ("experiments", "tests", "scripts", "configs", "src"):
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, dst / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "pyproject.toml", dst)
    if file:
        text = (dst / file).read_text()
        if text.count(old) != 1:
            raise SystemExit(f"break {old!r}: its text occurs {text.count(old)} times, not once")
        (dst / file).write_text(text.replace(old, new))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-rf", "-p", "no:cacheprovider",
                        "experiments/tests/test_heuristic.py"], cwd=dst, capture_output=True, text=True, timeout=900, check=False)
    shutil.rmtree(dst)
    out = r.stdout.strip().splitlines()
    return {"exit": r.returncode, "summary": out[-1] if out else r.stderr[-300:],
            "failed": [x.split(" - ")[0].removeprefix("FAILED ") for x in out if x.startswith("FAILED ")]}


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t31_"))
    base = judge(work, None, None, None)
    print("unchanged copy:", base["summary"], flush=True)
    if base["exit"] != 0:
        raise SystemExit("the unchanged copy does not pass, so no break can be judged")
    res = []
    for file, old, new in BREAKS:
        r = {"name": f"{old} -> {new}", "file": file, **judge(work, file, old, new)}
        r["verdict"] = {0: "survived", 1: "caught"}.get(r["exit"], "error")
        res.append(r)
        print(r["verdict"], "|", r["name"], "|", *r["failed"], flush=True)
    shutil.rmtree(work)
    survived = [r["name"] for r in res if r["verdict"] == "survived"]
    metrics = {"breaks": len(res), "caught": sum(r["verdict"] == "caught" for r in res), "survived": survived,
               "survived_unexpected": sorted(set(survived) - set(SURVIVES)),
               "errors": [r["name"] for r in res if r["verdict"] == "error"], "unchanged_copy": base["summary"]}
    files = (ARM, RUNNER, "experiments/tests/test_heuristic.py", "experiments/tests/plain_hstar.py")
    sha = {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in files}
    (out / "breaks.json").write_text(json.dumps({"base": base, "breaks": res, "survives": SURVIVES}, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics, "sha256": sha}, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
