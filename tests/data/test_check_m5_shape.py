"""T2.1: the M5 shape check passes a tree of the published shape and fails one that is not.

The tree is a tiny synthetic fixture written to pytest's tmp_path: two items, two stores, four days.
It is test input for the checker, not data, and never goes under data/. Every sales and price value
is "?", so a checker that converted or compared one would fail here (D-0151).
"""
import importlib.util
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("check_m5_shape", ROOT / "scripts" / "check_m5_shape.py")
cms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cms)

PUB = {
    "files": 5, "series": 4, "items": 2, "stores": 2, "states": 1, "categories": 1, "departments": 1,
    "validation_last_day": 3, "evaluation_last_day": 4, "calendar_first_date": "2011-01-29",
    "calendar_last_date": "2011-02-01", "calendar_last_day": 4, "horizon": 2,
    "total_columns": len(cms.CAL_FIELDS) + 1 + (6 + 3) + (6 + 4) + (1 + 2) + len(cms.PRICE_FIELDS),
}
PUB = {k: (v, "fixture") for k, v in PUB.items()}
SERIES = [(f"FOODS_1_00{i}", f"CA_{s}") for i in (1, 2) for s in (1, 2)]


def write_tree(d: Path, drop_series: bool = False) -> dict:
    cal = ["date,wm_yr_wk,weekday,wday,month,year,d,event_name_1,event_type_1,event_name_2,event_type_2,snap_CA,snap_TX,snap_WI"]
    for i, date in enumerate(["2011-01-29", "2011-01-30", "2011-01-31", "2011-02-01"], 1):
        cal.append(f"{date},{11101 if i < 3 else 11102},Saturday,1,1,2011,d_{i},,,,,0,0,0")
    rows = SERIES[:-1] if drop_series else SERIES
    files = {"calendar.csv": cal, "sell_prices.csv": ["store_id,item_id,wm_yr_wk,sell_price"]}
    for suffix, n in (("validation", 3), ("evaluation", 4)):
        files[f"sales_train_{suffix}.csv"] = ["id,item_id,dept_id,cat_id,store_id,state_id," + ",".join(f"d_{j}" for j in range(1, n + 1))]
        files[f"sales_train_{suffix}.csv"] += [f"{it}_{st}_{suffix},{it},FOODS_1,FOODS,{st},CA," + ",".join("?" * n) for it, st in rows]
    files["sell_prices.csv"] += [f"{st},{it},{wk},?" for it, st in SERIES for wk in (11101, 11102)]
    files["sample_submission.csv"] = ["id,F1,F2"] + [f"{it}_{st}_{sx},0,0" for sx in ("validation", "evaluation") for it, st in SERIES]
    for name, lines in files.items():
        (d / name).write_text("\n".join(lines) + "\n")
    with zipfile.ZipFile(d / cms.ZIP_NAME, "w") as z:
        for name in files:
            z.write(d / name, name)
    return {name: (d / name).stat().st_size for name in files}


def test_published_shape_passes(tmp_path):
    sizes = write_tree(tmp_path)
    checks = cms.check(tmp_path, PUB, sizes)
    assert [c["name"] for c in checks if not c["ok"]] == []


def test_missing_series_fails(tmp_path):
    sizes = write_tree(tmp_path, drop_series=True)
    failed = {c["name"] for c in cms.check(tmp_path, PUB, sizes) if not c["ok"]}
    assert {"sales_train_evaluation.csv rows", "sample_submission.csv ids"} <= failed
