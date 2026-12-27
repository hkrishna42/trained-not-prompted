"""T2.4's run: the demand model fitted to the sales files of one folder, and the parameter file for the worlds.
The rules are env_spec 5.1 to 5.3 and protocol 3 and 8.2, as D-0304 settles them ("E n" is its item n).

  uv run --locked --no-editable python -m analysis.calibration.fit <folder> [--simulated] [--params FILE] [--jobs N]

The folder is an argument and has no default. The output goes to $HARNESS_RUN_DIR:
- result.json: everything T2.4 reports, except the test stores' estimates.
- estimates.json: every estimate with its standard error, for the fits on the train-and-dev stores.
- parameters.json: the parameter file. It holds the chain-wide quantities and what train and dev worlds need.
- test_store_parameters.json: the test stores' own quantities, for test and shift worlds only (protocol 3.5, L2, L3).

THE PARAMETER FILE is the operating parameters' file with the source of each DATA row filled in, so that
storegym.params.load accepts it, and two more entries. "data_origin" is "simulated" or "public-real". "fitted" is:

  specification  {"zero_inflated": bool, "harmonics": K_s, "events": "event_type" or "event_name", "leads": E}
  windows        [{"split": "train" or "dev", "first_day", "last_day", "start_date"}]; day 1 is the calendar's first
  skus           in SKU position order (protocol 3.4):
                 item, dept, shelf_class ("short", "medium", "non_perishable"), volume_group (1 sells most, 5 least),
                 beta_tilde (signed), s (standard error of its log), loading (w_i), source, b_hat, margin (1 / b_hat;
                 at a band edge the band's own decimal, so that a cost's half cent is exact), mu_bar (P22)
  departments    in ascending dept_id: dept, beta_d, s_d, m_lo and m_hi (P19, P20, in hundredths of the reference
                 price), price_range ([lowest, highest] allowed index of the price grid), effects
  item_stores    item, store, state, trend (per year), k_hat, k (k_hat or 0.01, whichever is larger; worlds use k),
                 zero_share (0 for the negative binomial), and three lists with one entry per window:
                 list_price_cents, level, level_se
  envelope       {"elasticity": {"drawn_skus": n, "up", "down"}, "level": {"up", "down"}}: protocol 8.2's ends as
                 factors on the nominal value, up >= 1 >= down. A down of 0 lies beyond every level. With no drawn
                 SKU both elasticity ends are null: the family has no envelope
  inputs         [{"quantity", "table": "sales" or "prices", "stores", "first_day", "last_day"}]: the rows behind
                 each group of values, for the split test

test_store_parameters.json has data_origin, specification, windows ("test"), departments (dept, effects),
item_stores and inputs, all in the same form.

A WORLD'S LOG MEAN at its list price, on day t of its window (t = 0 on the first day, negative before it):

  level + trend (t - 89) / 365.25 + effects on that day

  effects: "weekday": seven values, Monday first; "snap": on SNAP days of the store's state; "season": one [sine,
  cosine] pair per harmonic k, of 2 pi k doy / 365.25; "events": one value per event column. The columns' names and
  their 0/1 values are model.shared_columns' ("event <name>", and with leads "run-up <name>" for the three days
  before it). A column on no fitted day has the value 0.

"level" already holds the reference-price term of E1 for the world's list price, so nothing is added for it. A
world's level draw multiplies the mean by a ratio whose log is rules.log_ratio(level_se, 0, ..., LIMITS["level"]).
"""
