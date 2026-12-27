"""A writer of tiny files in M5's layout (header names from T2.1's run R-20261224-032557-f56186), for the
loader's tests. Values are test input, not data. A cell may hold "?": code that converts it fails, which is
how a test shows that a row or a day was never parsed."""
import datetime as dt
import json

MARK = "SIM_"


def write(folder, sales, prices, *, days, calendar_days=None, start="2011-01-29", events=(), snap=(),
          states=("CA", "TX"), marked=True, calendar_order=None):
    """sales: {(item, dept, cat, store, state): [value per day]}; prices: [(store, item, week index, price)];
    events: [(day, name, type)], days from 1; snap: {(state, day)}. marked=False writes files without the
    simulated marker, as M5's are, for the tests of the refusal."""
    folder.mkdir(parents=True, exist_ok=True)
    n = calendar_days or days
    first = dt.date.fromisoformat(start)
    head = ["date", "wm_yr_wk", "weekday", "wday", "month", "year", "d", "event_name_1", "event_type_1",
            "event_name_2", "event_type_2", *(f"snap_{s}" for s in states)]
    order = calendar_order or head
    rows = []
    for i in range(n):
        d = first + dt.timedelta(days=i)
        todays = [(nm, ty) for day, nm, ty in events if day == i + 1] + [("", "")] * 2
        row = {"date": d.isoformat(), "wm_yr_wk": 10001 + i // 7, "weekday": d.strftime("%A"), "wday": i % 7 + 1,
               "month": d.month, "year": d.year, "d": f"d_{i + 1}", "event_name_1": todays[0][0],
               "event_type_1": todays[0][1], "event_name_2": todays[1][0], "event_type_2": todays[1][1],
               **{f"snap_{s}": int((s, i + 1) in snap) for s in states}}
        rows.append(",".join(str(row[c]) for c in order))
    (folder / "calendar.csv").write_text("\n".join([",".join(order), *rows]) + "\n")
    suffix = "simulated" if marked else "evaluation"
    lines = ["id,item_id,dept_id,cat_id,store_id,state_id," + ",".join(f"d_{i}" for i in range(1, days + 1))]
    for (item, dept, cat, store, state), values in sales.items():
        lines.append(f"{item}_{store}_{suffix},{item},{dept},{cat},{store},{state}," + ",".join(map(str, values)))
    (folder / "sales_train_evaluation.csv").write_text("\n".join(lines) + "\n")
    lines = ["store_id,item_id,wm_yr_wk,sell_price"] + [f"{s},{i},{10001 + w},{p}" for s, i, w, p in prices]
    (folder / "sell_prices.csv").write_text("\n".join(lines) + "\n")
    if marked:
        (folder / "SIMULATED.json").write_text(json.dumps({"origin": "simulated"}))
    return folder
