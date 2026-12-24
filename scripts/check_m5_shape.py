"""T2.1: check the downloaded M5 files against the shape their sources publish.

It reads identifiers, headers, calendar dates and price keys only (D-0151). Each line of a sales, price
or submission file is cut at the comma before its first value with head(); the part holding sales or
price values is never split, converted, compared, summarised or written. Row widths come from counting
commas. Demand work (T2.4) waits for the protocol freeze (T1.9).

Run it inside a registered run, with the run that listed Kaggle's files (name and bytes) as input:
  ./h run exec --actor calibration-analyst --kind dev --arm m5-shape --task T2.1 --inputs R-<listing> \
      -- uv run --locked python -I scripts/check_m5_shape.py data/raw/m5
Writes result.json (observed counts and every check) to $HARNESS_RUN_DIR; exits 1 if any check fails.
"""
import csv
import datetime as dt
import json
import os
import sys
import zipfile
from pathlib import Path

GUIDE = ("M5 Competitors' Guide, github.com/Mcompetitions/M5-methods/blob/master/M5-Competitors-Guide.pdf "
         "(sha256 f2650a2dbfb14d2c7d4482bda66c129ce5eec9341a76b76a833219559bf17109)")
DATA_TAB = "https://www.kaggle.com/competitions/m5-forecasting-accuracy/data, read 2026-12-24T03:21Z"
EVAL_TAB = "https://www.kaggle.com/competitions/m5-forecasting-accuracy/overview/evaluation, read 2026-12-24T03:21Z"

# Published figures, each with where it is printed. Not results: the reference the files are checked against.
PUBLISHED = {
    "files": (5, DATA_TAB + ": Files list and explorer summary '5 files'"),
    "series": (30490, GUIDE + ", Table 1 level 12 and section 'Submission'"),
    "items": (3049, GUIDE + ", section 'The dataset': 3,049 products"),
    "stores": (10, GUIDE + ", section 'The dataset': ten stores"),
    "states": (3, GUIDE + ", section 'The dataset': three States (CA, TX, and WI)"),
    "categories": (3, GUIDE + ", section 'The dataset': 3 product categories"),
    "departments": (7, GUIDE + ", section 'The dataset': 7 product departments"),
    "validation_last_day": (1913, DATA_TAB + ": sales_train_validation.csv [d_1 - d_1913]"),
    "evaluation_last_day": (1941, DATA_TAB + ": sales_train_evaluation.csv [d_1 - d_1941]; " + GUIDE + ", File 3: d_1941"),
    "calendar_first_date": ("2011-01-29", GUIDE + ": historical data range from 2011-01-29"),
    "calendar_last_date": ("2016-06-19", GUIDE + ": ... to 2016-06-19"),
    "calendar_last_day": (1969, EVAL_TAB + ": evaluation rows correspond to d_1942 - d_1969"),
    "horizon": (28, EVAL_TAB + ": 28 forecast days (F1-F28)"),
    "total_columns": (3913, DATA_TAB + ": Data Explorer summary '3913 columns'"),
}
CAL_FIELDS = ["date", "wm_yr_wk", "weekday", "wday", "month", "year", "event_name_1", "event_type_1",
              "event_name_2", "event_type_2", "snap_CA", "snap_TX", "snap_WI"]  # guide, File 1
PRICE_FIELDS = ["store_id", "item_id", "wm_yr_wk", "sell_price"]  # guide, File 2
SALES_ID_FIELDS = ["item_id", "dept_id", "cat_id", "store_id", "state_id"]  # guide, File 3
ZIP_NAME = "m5-forecasting-accuracy.zip"


def read_csv(path):
    """calendar.csv only: dates, weeks and events, no sales or price values."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def head(line: str, n: int) -> list[str]:
    """The first n comma-separated fields. The rest of the line is sliced off unsplit and never looked at."""
    end = -1
    for _ in range(n):
        end = line.index(",", end + 1)
    return line[:end].split(",")


def read_ids(path, n: int):
    """Header, the first n (identifier) fields of each row, and the set of row widths."""
    ids, widths = [], set()
    with open(path, encoding="utf-8", newline="") as f:
        header = f.readline().rstrip("\r\n").split(",")
        for line in f:
            widths.add(line.count(",") + 1)
            ids.append(head(line, n))
    return header, ids, widths


def check(root: Path, pub: dict, listing: dict) -> list[dict]:
    out = []

    def add(name, observed, key=None, published=None, source=None, ok=None):
        if key:
            published, source = pub[key]
        out.append({"name": name, "observed": observed, "published": published, "source": source,
                    "ok": bool(observed == published if ok is None else ok)})

    lsrc = "Kaggle API file list (input run)"
    csvs = sorted(p.name for p in root.glob("*.csv"))
    add("csv files present", csvs, published=sorted(listing), source=lsrc)
    add("csv file count", len(csvs), "files")
    for name in sorted(listing):
        add(f"{name} bytes", (root / name).stat().st_size if (root / name).is_file() else None, published=listing[name], source=lsrc)
    with zipfile.ZipFile(root / ZIP_NAME) as z:
        add("zip entries (name, bytes)", sorted((i.filename, i.file_size) for i in z.infolist()), published=sorted(listing.items()), source=lsrc)

    # calendar.csv
    ch, crows = read_csv(root / "calendar.csv")
    add("calendar.csv guide fields present", [f for f in CAL_FIELDS if f not in ch], published=[], source=GUIDE + ", File 1 field list")
    add("calendar.csv fields beyond the guide's list (reported, not judged)", [f for f in ch if f not in CAL_FIELDS], published=None, source=None, ok=True)
    first, last = (dt.date.fromisoformat(pub[k][0]) for k in ("calendar_first_date", "calendar_last_date"))
    span = (last - first).days + 1
    add("calendar.csv rows = days in the published date range", len(crows), published=span, source=pub["calendar_first_date"][1] + "; " + pub["calendar_last_date"][1])
    dates = [r[ch.index("date")] for r in crows]
    add("calendar.csv first date", dates[0] if dates else None, "calendar_first_date")
    add("calendar.csv last date", dates[-1] if dates else None, "calendar_last_date")
    add("calendar.csv dates consecutive", dates == [str(first + dt.timedelta(days=i)) for i in range(len(dates))], published=True, source="daily calendar")
    if "d" in ch:
        dcol = [r[ch.index("d")] for r in crows]
        add("calendar.csv d column is d_1..d_n in order", dcol == [f"d_{i}" for i in range(1, len(dcol) + 1)], published=True, source=EVAL_TAB)
        add("calendar.csv last d", dcol[-1] if dcol else None, published=f"d_{pub['calendar_last_day'][0]}", source=pub["calendar_last_day"][1])
    weeks = {r[ch.index("wm_yr_wk")] for r in crows}

    # sales_train_validation.csv and sales_train_evaluation.csv
    pairs, ncols = {}, len(ch)
    for suffix, key in (("validation", "validation_last_day"), ("evaluation", "evaluation_last_day")):
        name = f"sales_train_{suffix}.csv"
        header, ids, widths = read_ids(root / name, 6)
        ncols += len(header)
        n = pub[key][0]
        expected = ["id", *SALES_ID_FIELDS, *(f"d_{i}" for i in range(1, n + 1))]
        add(f"{name} header is id, guide id fields, d_1..d_{n}", header == expected, published=True, source=pub[key][1] + "; " + GUIDE + ", File 3")
        add(f"{name} last day column", header[-1], published=f"d_{n}", source=pub[key][1])
        add(f"{name} rows", len(ids), "series")
        add(f"{name} every row has the header's width", sorted(widths), published=[len(expected)], source="header")
        col = {f: [r[i + 1] for r in ids] for i, f in enumerate(SALES_ID_FIELDS)}
        p = set(zip(col["item_id"], col["store_id"], strict=True))
        pairs[suffix] = p
        add(f"{name} distinct (item_id, store_id)", len(p), "series")
        add(f"{name} distinct item_id", len(set(col["item_id"])), "items")
        add(f"{name} distinct store_id", len(set(col["store_id"])), "stores")
        add(f"{name} distinct state_id", len(set(col["state_id"])), "states")
        add(f"{name} distinct cat_id", len(set(col["cat_id"])), "categories")
        add(f"{name} distinct dept_id", len(set(col["dept_id"])), "departments")
        add(f"{name} every item in every store", len(p), published=len(set(col["item_id"])) * len(set(col["store_id"])), source=GUIDE + ": 3,049 products sold across ten stores")
        bad = sum(r[0] != f"{r[1]}_{r[4]}_{suffix}" for r in ids)
        add(f"{name} id = item_id_store_id_{suffix}", bad, published=0, source=EVAL_TAB + ": id concatenates item_id and store_id")
    add("validation and evaluation files hold the same series", pairs["validation"] == pairs["evaluation"], published=True, source=DATA_TAB)

    # sell_prices.csv, streamed: the three key fields only; the sell_price field is never split out
    pidx = {pair: k for k, pair in enumerate(sorted(pairs["evaluation"]))}
    widx = {wk: j for j, wk in enumerate(sorted(weeks))}
    unknown_pairs, unknown_weeks, keys, nrows = set(), set(), set(), 0
    with open(root / "sell_prices.csv", encoding="utf-8", newline="") as f:
        ph = f.readline().rstrip("\r\n").split(",")
        s, i, w = (ph.index(x) if x in ph[:3] else 0 for x in ("store_id", "item_id", "wm_yr_wk"))
        for line in f:
            r = head(line, 3)
            nrows += 1
            pk, wk = pidx.get((r[i], r[s])), widx.get(r[w])
            if pk is None:
                unknown_pairs.add((r[i], r[s]))
            if wk is None:
                unknown_weeks.add(r[w])
            keys.add((pk or 0) * (len(widx) + 1) + (len(widx) if wk is None else wk))  # exact when both are known
    add("sell_prices.csv fields", ph, published=PRICE_FIELDS, source=GUIDE + ", File 2 field list")
    add("sell_prices.csv (item_id, store_id) not among the sales series", len(unknown_pairs), published=0, source=GUIDE + ": prices of the products sold per store")
    add("sell_prices.csv wm_yr_wk not in calendar.csv", len(unknown_weeks), published=0, source=GUIDE + ", File 2: wm_yr_wk, the id of the week")
    add("sell_prices.csv (store, item, week) keys unique", len(keys), published=nrows, source=GUIDE + ": price provided per week and store")
    bound = len(pidx) * len(widx)
    add("sell_prices.csv rows <= series x calendar weeks", nrows, published=f"<= {bound}", source="bound from the series count and the calendar's weeks", ok=nrows <= bound)
    add("sell_prices.csv rows (no published count found; reported, not judged)", nrows, published=None, source=None, ok=True)

    # sample_submission.csv
    sh, srows, _ = read_ids(root / "sample_submission.csv", 1)
    h = pub["horizon"][0]
    add("sample_submission.csv header", sh, published=["id", *(f"F{k}" for k in range(1, h + 1))], source=pub["horizon"][1])
    want = sorted(f"{it}_{st}_{sx}" for sx in ("validation", "evaluation") for it, st in pairs["evaluation"])
    add("sample_submission.csv ids", sorted(r[0] for r in srows) == want, published=True, source=EVAL_TAB + ": one validation and one evaluation row per series")
    add("sample_submission.csv rows", len(srows), published=2 * pub["series"][0], source=EVAL_TAB + "; " + pub["series"][1])

    add("columns across the five CSV files", ncols + len(ph) + len(sh), "total_columns")
    return out


def main():
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir or len(sys.argv) != 2:
        sys.exit("run inside ./h run exec with the data folder as the one argument")
    inputs = [x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x]
    if len(inputs) != 1:
        sys.exit("--inputs must name the one run that listed Kaggle's competition files")
    log = Path(__file__).resolve().parents[1] / "results" / inputs[0] / "stdout.log"
    with open(log, newline="") as f:
        listing = {r["name"]: int(r["size"]) for r in csv.DictReader(f)}
    checks = check(Path(sys.argv[1]), PUBLISHED, listing)
    for c in checks:
        print(f"{'PASS' if c['ok'] else 'FAIL'}  {c['name']}: observed {c['observed']!r}; published {c['published']!r}; source {c['source']}")
    failed = [c["name"] for c in checks if not c["ok"]]
    print(f"{len(checks) - len(failed)} of {len(checks)} checks pass")
    metrics = {"checks": len(checks), "failed": len(failed)}
    with open(Path(run_dir) / "result.json", "w") as f:
        json.dump({"metrics": metrics, "failed": failed, "listing_run": inputs[0], "checks": checks}, f, indent=1)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
