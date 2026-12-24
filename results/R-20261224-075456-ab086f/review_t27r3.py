"""Scratch review checks of T2.7's fix (728b8f9, D-0185) on storegym.text, test-engineer round 3. Not a lab file.

Run from the clean copy's root under ./h run exec:  uv run --locked --no-editable python <this> <out_dir>
Part 1, in process on the installed (unbroken) text.py:
  facts    what Decimal itself does at the exponent boundary;
  probes   named replies (long exponents of 17 to 19+ digits, padded exponents, long mantissas, -0, long
           numbers in ignored keys, fence timing);
  oracle   random JSON number texts against an independent classification by Python integers
           (zero, sign, wholeness, above Q_max, equal to a grid price), as order and as price;
           repeated with EXPONENT's threshold at 19 digits (mutant 1) in process.
Part 2, breaks: exact replacements in a copy of src (breaks_t23b's _copy and _pytest, which check that
storegym imports from the copy), each run against the four files that call storegym.text.
"""
import decimal
import json
import random
import re
import shutil
import sys
import tempfile
import time
from decimal import Decimal
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
sys.path.insert(0, str(Path.cwd() / "tests/sim"))
import simkit as K  # noqa: E402
from breaks_t23b import _copy, _pytest  # noqa: E402

shutil.copy(__file__, OUT / Path(__file__).name)
tx = K.sg().text
SELECT = ["tests/sim/test_text_reply.py", "tests/sim/test_text_labels.py", "tests/sim/test_text_wrapper.py",
          "tests/sim/test_bounds.py"]
RANGES, DAY0, LEVELS, ORDERS = [[0, 7], [3, 6], [2, 7]], [3, 4, 2], [4, 5, 6], [1, 2, 3]


def o1():
    env = K.env_for(K.make_world(n=3, t=4, sku={"price_range": RANGES}))
    env.reset(seed=0)
    obs = env.step({"price": np.array(DAY0), "order": np.zeros(3, dtype=np.int64)})[0]
    return env, obs


ENV, OBS = o1()
Q_MAX = int(ENV.action_space["order"].nvec[0]) - 1
GC = [K.grid_price_cents(float(OBS["list_price"][0]), j) for j in range(8)]


def price_text(i, j):
    c = K.grid_price_cents(float(OBS["list_price"][i]), j)
    return f"{c // 100}.{c % 100:02d}"


def reply_with(i, field, raw, extra=""):
    skus = {f"S{k + 1:02d}": {"price": price_text(k, LEVELS[k]), "order": ORDERS[k]} for k in range(3)}
    skus[f"S{i + 1:02d}"][field] = "@@RAW@@"
    return json.dumps({"skus": skus, "notes": "n"}).replace('"@@RAW@@"', raw)[:-1] + extra + "}"


def parse(reply):
    t = time.perf_counter()
    try:
        a, r = tx.parse_reply(reply, OBS, ENV.action_space)
    except BaseException as e:  # noqa: BLE001  a crash is the finding
        return {"raised": f"{type(e).__name__}: {str(e)[:80]}", "s": round(time.perf_counter() - t, 4)}
    return {"parsed": bool(r["parsed"]), "price": a["price"].tolist(), "order": a["order"].tolist(),
            **{k: np.asarray(r[k]).tolist() for k in ("price_unusable", "order_unusable", "order_set_down")},
            "s": round(time.perf_counter() - t, 4)}


def oracle(sign, ip, fd, ex):
    """(order outcome, price level or None) for the JSON number sign ip [.fd] [e ex] by integers only."""
    m = int(ip + fd)
    e = int(ex or "0") - len(fd)
    if m == 0:
        order = ("ok", 0, False)
    elif sign:
        order = ("unusable",)
    elif e < 0 and (-e > len(str(m)) or m % 10 ** -e):
        order = ("unusable",)
    else:
        v = m * 10 ** e if 0 <= e <= 30 else (Q_MAX + 1 if e > 30 else m // 10 ** -e)
        order = ("ok", Q_MAX, True) if v > Q_MAX else ("ok", v, False)
    cents = None
    if m and not sign:
        e2 = e + 2
        if 0 <= e2 <= 12:
            cents = m * 10 ** e2
        elif e2 < 0 and -e2 <= len(str(m)) and m % 10 ** -e2 == 0:
            cents = m // 10 ** -e2
    levels = [j for j in range(8) if GC[j] == cents]
    return order, (min(levels, key=lambda j: abs(j - 5)) if levels else None)


def check(sign, ip, fd, ex_text, ex_value):
    """Run one number as S03's order and as S01's price; return a list of disagreements."""
    num = sign + ip + (("." + fd) if fd else "") + ex_text
    want_order, want_level = oracle(sign, ip, fd, ex_value)
    bad = []
    got = parse(reply_with(2, "order", num))
    if "raised" in got or not got["parsed"]:
        bad.append({"num": num[:60], "len": len(num), "as": "order", "got": got.get("raised", "not parsed")})
    else:
        if want_order[0] == "unusable":
            ok = got["order_unusable"][2] and got["order"][2] == 0 and not got["order_set_down"][2]
        else:
            ok = (not got["order_unusable"][2]) and got["order"][2] == want_order[1] and got["order_set_down"][2] == want_order[2]
        if not ok:
            bad.append({"num": num[:60], "len": len(num), "as": "order", "want": want_order, "got": got})
    got = parse(reply_with(0, "price", num))
    if "raised" in got or not got["parsed"]:
        bad.append({"num": num[:60], "len": len(num), "as": "price", "got": got.get("raised", "not parsed")})
    else:
        ok = got["price_unusable"][0] if want_level is None else (not got["price_unusable"][0] and got["price"][0] == want_level)
        if not ok:
            bad.append({"num": num[:60], "len": len(num), "as": "price", "want": want_level, "got": got})
    return bad


def samples(n, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        sign = rng.choice(["", "-"])
        ip = rng.choice(["0", str(rng.randint(1, 9)) + "".join(rng.choices("0123456789", k=rng.choice([0, 1, 2, 5, 25])))])
        fd = rng.choice(["", "".join(rng.choices("0123456789", k=rng.choice([1, 2, 3, 25])))])
        if rng.random() < 0.15:
            out.append((sign, ip, fd, "", ""))
            continue
        L = rng.choice([1, 2, 3, 16, 17, 18, 18, 19, 20, 25, 40])
        digits = "0" if rng.random() < 0.05 else str(rng.randint(1, 9)) + "".join(rng.choices("0123456789", k=L - 1))
        if rng.random() < 0.1:
            digits = rng.choice(["9" * 18, "1" + "0" * 17, "9" * 17, "1" + "0" * 18])
        esign = rng.choice(["", "+", "-"])
        lz = "0" * rng.choice([0, 0, 0, 1, 3, 30])
        out.append((sign, ip, fd, rng.choice("eE") + esign + lz + digits, ("-" if esign == "-" else "") + digits))
    # grid prices written with padded or long exponents (S01's eight grid prices)
    for c in GC:
        for k in (0, 3, 40):
            out.append(("", str(c) + "0" * k, "", f"e-{'0' * 30}{k + 2}", f"-{k + 2}"))
            out.append(("", str(c)[0], str(c)[1:], f"E+{'0' * 25}{len(str(c)) - 3}", str(len(str(c)) - 3)))
    return out


def oracle_run(n, seed):
    bad, t = [], time.perf_counter()
    cases = samples(n, seed)
    for s in cases:
        bad += check(*s)
    return {"cases": len(cases), "disagreements": len(bad), "first": bad[:12], "seconds": round(time.perf_counter() - t, 1)}


def decimal_facts():
    out = {"InvalidOperation_is_ValueError": issubclass(decimal.InvalidOperation, ValueError), "MAX_EMAX": decimal.MAX_EMAX}
    for s in ("1e" + "9" * 17, "15e" + "9" * 17, "1e" + "9" * 18, "1.5e" + "9" * 18, "15e" + "9" * 18,
              "1e-" + "9" * 18, "0.1e-" + "9" * 18, "1e1" + "0" * 18, "1e" + "0" * 10**6 + "5", "1e" + "0" * 10**6):
        try:
            d = Decimal(s)
            out[s if len(s) < 40 else s[:12] + f"...({len(s)} chars)"] = f"ok adjusted={d.adjusted()}"
        except decimal.InvalidOperation as e:
            out[s if len(s) < 40 else s[:12] + f"...({len(s)} chars)"] = f"raises {type(e).__name__}"
    return out


def probes():
    n18, n19 = "9" * 18, "9" * 19
    named = {
        "order 15e<18 nines>": reply_with(2, "order", "15e" + n18),
        "order 1e<18 nines>": reply_with(2, "order", "1e" + n18),
        "order 1e<17 nines>": reply_with(2, "order", "1e" + "9" * 17),
        "order 15e<17 nines>": reply_with(2, "order", "15e" + "9" * 17),
        "order -15e-<18 nines>": reply_with(2, "order", "-15e-" + n18),
        "order 0.1e-<18 nines>": reply_with(2, "order", "0.1e-" + n18),
        "order 3e<10**6 zeros>1": reply_with(2, "order", "3e" + "0" * 10**6 + "1"),
        "order 1<10**6 zeros>e-1000000": reply_with(2, "order", "1" + "0" * 10**6 + "e-1000000"),
        "order 1<10**6 ones>e-999999 (not whole)": reply_with(2, "order", "1" * 10**6 + "e-999999"),
        "order 0.0e+<17 nines>": reply_with(2, "order", "0.0e+" + "9" * 17),
        "order -0": reply_with(2, "order", "-0"),
        "price -0": reply_with(0, "price", "-0"),
        "ignored S99 order 1e<19 nines> and top-level x 1e-<19 nines>":
            reply_with(2, "order", "3", extra=f', "x": 1e-{n19}').replace('"S03"', f'"S99": {{"order": 1e{n19}}}, "S03"'),
        "notes as 1e<19 nines>": reply_with(2, "order", "3").replace('"notes": "n"', f'"notes": 1e{n19}'),
        "fenced, 15e<18 nines> order, CR line ends": "```json\r" + reply_with(2, "order", "15e" + n18) + "\r```",
    }
    out = {k: parse(v) for k, v in named.items()}
    big = 10**6
    for name, s in {"fence: ``` then 10**6 blanks, no newline": "```" + " " * big,
                    "fence: 10**6 newlines": "\n" * big,
                    "fence: ```\\n then 2*10**5 '\\n``` x'": "```\n" + "\n``` x" * 200000,
                    "fence: ```\\n then 1000 x ('\\n```' + 1000 blanks + 'x')": "```\n" + ("\n```" + " " * 1000 + "x") * 1000}.items():
        t = time.perf_counter()
        m = tx.FENCE.fullmatch(s)
        out[name] = {"matched": m is not None, "s": round(time.perf_counter() - t, 4)}
    return out


def mutants():
    T = "text.py"
    NEW_FENCE_TAIL = r'(.*)(?:\r\n?|\n)[ \t]*```\s*", re.DOTALL)'
    breaks = [
        ("exponent-threshold-19-digits", [(T, "0*+[0-9]{18,}", "0*+[0-9]{19,}")]),
        ("exponent-threshold-17-digits (equivalent)", [(T, "0*+[0-9]{18,}", "0*+[0-9]{17,}")]),
        ("exponent-written-as-10**16 (equivalent)", [(T, 'r"E\\g<1>" + str(10**17)', 'r"E\\g<1>" + str(10**16)')]),
        ("exponent-written-as-10**18", [(T, 'r"E\\g<1>" + str(10**17)', 'r"E\\g<1>" + str(10**18)')]),
        ("parse-float-plain-decimal", [(T, "parse_float=_number", "parse_float=Decimal")]),
        ("decimal-error-is-a-whole-day-fallback (D-0185 option b)",
         [(T, "parse_float=_number", "parse_float=Decimal"),
          (T, "except (TypeError, ValueError, RecursionError):", "except (TypeError, ValueError, RecursionError, ArithmeticError):")]),
        ("exponent-sign-plus-only", [(T, r'EXPONENT = re.compile(r"[eE]([-+]?)', r'EXPONENT = re.compile(r"[eE](\+?)')]),
        ("closing-line-end-lf-only", [(T, NEW_FENCE_TAIL, r'(.*)\n[ \t]*```\s*", re.DOTALL)')]),
        ("opening-line-end-lf-or-crlf", [(T, r'```[^`\r\n]*(?:\r\n?|\n)(.*)', r'```[^`\r\n]*\r?\n(.*)')]),
        ("closing-indent-not-ignored", [(T, NEW_FENCE_TAIL, r'(.*)(?:\r\n?|\n)```\s*", re.DOTALL)')]),
    ]
    work = Path(tempfile.mkdtemp(prefix="t27r3_"))
    base = _pytest(_copy(work, "base", []), SELECT)
    res = [{"name": "base", "summary": base["summary"], "failed": base["failed"], "imported_from": base["imported_from"]}]
    for name, edits in breaks:
        r = _pytest(_copy(work, re.sub(r"\W", "_", name), edits), SELECT)
        res.append({"name": name, "caught": bool(set(r["failed"]) - set(base["failed"])), "summary": r["summary"],
                    "red": r["failed"], "messages": {k: v[:160] for k, v in r["messages"].items()}})
    shutil.rmtree(work, ignore_errors=True)
    return res


def main():
    facts, named = decimal_facts(), probes()
    fixed = oracle_run(3000, 0)
    saved = tx.EXPONENT
    tx.EXPONENT = re.compile(r"[eE]([-+]?)0*+[0-9]{19,}")  # mutant 1, in process
    m1 = oracle_run(3000, 0)
    tx.EXPONENT = saved
    muts = mutants()
    (OUT / "probes.json").write_text(json.dumps({"q_max": Q_MAX, "grid_cents_S01": GC, "decimal": facts, "probes": named,
                                                 "oracle_fixed": fixed, "oracle_threshold_19": m1}, indent=1) + "\n")
    (OUT / "mutants.json").write_text(json.dumps(muts, indent=1) + "\n")
    metrics = {"text_py": tx.__file__, "q_max": Q_MAX,
               "oracle_fixed": {k: fixed[k] for k in ("cases", "disagreements")},
               "oracle_threshold_19": {k: m1[k] for k in ("cases", "disagreements")},
               "probes_raised": [k for k, v in named.items() if "raised" in v],
               "probes_slowest_s": max(v["s"] for v in named.values()),
               "base_summary": muts[0]["summary"], "base_failed": muts[0]["failed"],
               "mutants": {m["name"]: {"caught": m["caught"], "red": len(m["red"])} for m in muts[1:]}}
    (OUT / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
