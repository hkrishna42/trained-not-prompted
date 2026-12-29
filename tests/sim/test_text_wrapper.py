"""Text-wrapper parity (14.2, item 18; built in T2.7). The rendered text carries every field of section
10 and nothing else: parsing the text back gives the array observation, field by field.

render(obs) is a function of the observation alone, so it cannot carry anything the observation does
not. parse_observation(text, observation_space) gets the shapes from the space and the values from
the text only. Floats are compared to 1e-9: decimal text against binary floats; prices are exact
cents and rates are short decimals, so any real loss of information is far larger than that.

The end-of-episode summary (14.2, D-0149; added by T2.3b against env_spec 1.3.4, commit 9536045) is
tested at the end of this file: env_spec 14.2's five checks, which protocol 10.10's T2.7 row binds to
T2.7. The contract T2.7 builds to (pinned by T2.3b, D-0169):

  rec = storegym.text.Recorder(view)              # view: the arm view the episode is played through
  obs, info = rec.reset(seed=..., options=...)    # passed through from the view
  obs, reward, terminated, truncated, info = rec.step(action)   # passed through; it keeps o_t, the info
                                                  # returned and the action sent, and reads nothing else
  rec.summary_values(counts) -> dict              # the values before rounding
  rec.summary(counts) -> str                      # the text
  Both raise RuntimeError until a step has returned truncated=True, and again after the next reset.

  counts: protocol 9.4's eight counts, exactly these keys, each a non-negative int, else ValueError:
    fallback_days_transport, fallback_days_timeout, fallback_days_parse, fallback_days_refusal,
    fallback_sku_fields, price_clips, order_clips, notes_truncations.
  The four fallback_days_* are summed as fallback_days. summary_values gives the five counts as whole
  numbers; the text gives each as a band of its own denominator (T2.7c, D-0465; env_spec 14.2,
  protocol 9.8): fallback_days and notes_truncations of the episode's days T, price_clips and order_clips
  of its SKU-days N*T, fallback_sku_fields of its price and order fields 2*N*T. A count above its
  denominator is a ValueError.

  summary_values: {"revenue", "cogs", "writeoff_cost", "holding_cost", "order_fees", "profit": float,
                   "skus": {"units_sold", "units_written_off", "soldout_share", "price_multiplier",
                            "profit": N floats each},
                   "fallback_days", "fallback_sku_fields", "price_clips", "order_clips",
                   "notes_truncations": int}
  Money and units are means per day over days 0..T-1; soldout_share is a fraction of days.

  The text: one entry per line, in 14.2's order, and nothing else (blank lines aside):
    <store field>: <money>          revenue, cogs, writeoff_cost, holding_cost, order_fees, profit
    S<nn> <sku field>: <value>      units_sold, units_written_off, soldout_share, price_multiplier,
                                    profit; all five for S01, then S02, ...
    <count>: <band>                 fallback_days, fallback_sku_fields, price_clips, order_clips,
                                    notes_truncations
  money -?D.DD (to the cent); units D.D (one decimal); soldout_share D% (whole per cent);
  price_multiplier D.DD (two decimals); counts, one of: none, up to a tenth, up to a half,
  more than a half, all. Exactly a tenth is "up to a tenth", exactly a half "up to a half"."""
import datetime as dt
import inspect
import json
import re

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _text():
    return K.sg().text


def _assert_parity(obs, space):
    tx = _text()
    parsed = tx.parse_observation(tx.render(obs), space)
    assert set(parsed) == set(obs) == K.OBS_FIELDS
    for name in K.OBS_FIELDS:
        a, b = np.asarray(obs[name], dtype=float), np.asarray(parsed[name], dtype=float)
        assert a.shape == b.shape, name
        assert np.allclose(a, b, rtol=0, atol=1e-9), (name, a, b)


@given(K.worlds(), K.policies(), SEEDS)
def test_text_round_trips_every_field_every_day(world, pol, seed):
    env = K.env_for(world)
    ep = K.rollout(env, K.make_policy(pol), seed, world["T"])
    for obs in ep.obs:
        _assert_parity(obs, env.observation_space)


def test_render_has_no_hidden_state():
    """The text of an observation does not depend on what was rendered or parsed before it."""
    tx = _text()
    w1, w2 = K.make_world(params_seed=1), K.make_world(params_seed=2, n=3)
    e1, e2 = K.env_for(w1), K.env_for(w2)
    o1, _ = e1.reset(seed=0)
    o2, _ = e2.reset(seed=9)
    first = tx.render(o1)
    tx.parse_observation(tx.render(o2), e2.observation_space)
    assert tx.render(o1) == first
    _assert_parity(o1, e1.observation_space)


@pytest.mark.parametrize("season_k", [0, 1, 2])
def test_labels_date_line_and_no_identity(season_k):
    """14.2: SKUs under stable labels S01..; "Today is <weekday>, day <doy> of the year." on every
    observation, o_T included, whatever K_s is (D-0135: the date line maps day_of_year); no world,
    store or item identity (section 11 item 5)."""
    tx = _text()
    w = K.make_world(n=4, t=3, world_id="zq7731-sealed", world_key=987654321, start_date="2014-07-04",
                     season_k=season_k)
    env = K.env_for(w)
    ep = K.rollout(env, K.naive_policy(), 0, 3)
    for t in range(4):
        text = tx.render(ep.obs[t])
        day = dt.date(2014, 7, 4) + dt.timedelta(days=t)
        assert f"Today is {WEEKDAYS[day.weekday()]}, day {day.timetuple().tm_yday} of the year." in text
        for i in range(4):
            assert f"S{i + 1:02d}" in text
        assert "zq7731" not in text and "987654321" not in text


NAMES = ["Christmas", "SuperBowl"]


def _calendar_world():
    """E_cat = 2; Christmas on days 1 and 4, SuperBowl on day 2, so each line's marks are known."""
    ev = [[0, 0], [1, 0], [0, 1], [0, 0], [1, 0], [0, 0], [0, 0], [0, 0], [0, 0]]
    return K.make_world(n=2, t=5, f=4, calendar={"events": ev, "snap": [0] * 9})


def test_events_are_printed_by_name_and_parse_back():
    """14.2 in env_spec 1.3.2 (D-0143): given the fixed name list, each event is printed by its name and
    the text parses back to the same columns; no code E1 or E2 appears. Interface pinned by T2.2:
    render(obs, event_names=None), parse_observation(text, observation_space, event_names=None)."""
    tx = _text()
    env = K.env_for(_calendar_world())
    obs, _ = env.reset(seed=0)
    text = tx.render(obs, event_names=NAMES)
    assert "Christmas" in text and "SuperBowl" in text
    assert "E1" not in text and "E2" not in text
    parsed = tx.parse_observation(text, env.observation_space, event_names=NAMES)
    assert np.array_equal(np.asarray(parsed["cal_events"]), np.asarray(obs["cal_events"]))
    _assert_parity(obs, env.observation_space)  # no list: codes, and parity, as before
    plain = tx.render(obs)
    assert "E1" in plain and "E2" in plain and "Christmas" not in plain
    empty = K.env_for(dict(_calendar_world(), calendar={"events": [[0, 0]] * 9, "snap": [0] * 9}))
    o_empty, _ = empty.reset(seed=0)
    assert "Christmas" not in tx.render(o_empty, event_names=NAMES), "a name marks a day with that event"


def test_a_name_list_of_the_wrong_length_is_refused():
    tx = _text()
    obs, _ = K.env_for(_calendar_world()).reset(seed=0)
    with pytest.raises(ValueError):
        tx.render(obs, event_names=["Christmas"])


def test_cost_shift_text_identity_holds_with_names():
    tx = _text()
    w = _calendar_world()
    a = K.rollout(K.env_for(w), K.random_policy(1), 2, 5)
    b = K.rollout(K.env_for(K.with_shift(w, "s_c", 3 / 7)), K.random_policy(1), 2, 5)
    assert [tx.render(o, event_names=NAMES) for o in a.obs] == [tx.render(o, event_names=NAMES) for o in b.obs]


def test_identical_observations_give_identical_text_across_a_cost_shift():
    """A cost-shift world shows the same observations as its base (section 11), so the same text:
    nothing true reaches the wrapper."""
    tx = _text()
    w = K.make_world(n=3, t=4)
    a = K.rollout(K.env_for(w), K.random_policy(1), 2, 4)
    b = K.rollout(K.env_for(json.loads(json.dumps(K.with_shift(w, "s_c", 3 / 7)))), K.random_policy(1), 2, 4)
    assert [tx.render(o) for o in a.obs] == [tx.render(o) for o in b.obs]


# ------------------------------------------------- end-of-episode summary (14.2, D-0149; T2.3b)
STORE = ("revenue", "cogs", "writeoff_cost", "holding_cost", "order_fees", "profit")
SKU = ("units_sold", "units_written_off", "soldout_share", "price_multiplier", "profit")
PRINTED_COUNTS = ("fallback_days", "fallback_sku_fields", "price_clips", "order_clips", "notes_truncations")
COUNTS = {"fallback_days_transport": 1, "fallback_days_timeout": 0, "fallback_days_parse": 2,
          "fallback_days_refusal": 1, "fallback_sku_fields": 7, "price_clips": 11, "order_clips": 5,
          "notes_truncations": 3}  # protocol 9.4's, chosen apart from the episode's own clip counts
BANDS = ("none", "up to a tenth", "up to a half", "more than a half", "all")
PRINTED = {"fallback_days": 4, "fallback_sku_fields": 7, "price_clips": 11, "order_clips": 5, "notes_truncations": 3}
FORMAT = {"money": r"-?\d+\.\d{2}", "units": r"\d+\.\d", "share": r"\d+%", "multiplier": r"\d\.\d{2}", "count": "|".join(BANDS)}
KIND = dict.fromkeys(STORE, "money") | dict.fromkeys(PRINTED_COUNTS, "count")
SKU_KIND = {"units_sold": "units", "units_written_off": "units", "soldout_share": "share",
            "price_multiplier": "multiplier", "profit": "money"}
HALF = {"money": 0.005, "units": 0.05, "share": 0.5, "multiplier": 0.005}  # half the last printed digit


def _band(count, of):
    """Protocol 9.8's words for `count` out of `of`, by whole-number arithmetic."""
    assert 0 <= count <= of
    if count == 0:
        return "none"
    if count == of:
        return "all"
    if 10 * count <= of:
        return "up to a tenth"
    return "up to a half" if 2 * count <= of else "more than a half"


def _denominators(days, n):
    """env_spec 14.2: what each of the five printed counts is a share of."""
    return {"fallback_days": days, "notes_truncations": days, "price_clips": n * days, "order_clips": n * days,
            "fallback_sku_fields": 2 * n * days}


def _counts(**printed):
    """Protocol 9.4's eight from the five printed ones (the rest 0), with fallback_days spread over its causes."""
    counts = dict.fromkeys(COUNTS, 0)
    total = printed.pop("fallback_days", 0)
    for i, cause in enumerate(k for k in COUNTS if k.startswith("fallback_days_")):
        counts[cause] = total // 4 + (i < total % 4)
    return counts | printed


def _count_lines(text):
    return {f: raw for label, f, raw in _parse_summary(text) if not label and f in PRINTED_COUNTS}


def _recorder(view):
    return _text().Recorder(view)


def _play(world, seed, policy, train=False):
    """One episode through Recorder(ArmView(env)). Returns the recorder, o_0..o_T, the infos (reset's
    first), the actions sent, and the record, which only the test reads."""
    sg = K.sg()
    env = K.env_for(world)
    rec = _recorder(sg.ArmView(env, train=True) if train else sg.ArmView(env))
    obs, info = rec.reset(seed=seed)
    observations, infos, actions = [obs], [info], []
    for t in range(world["T"]):
        actions.append(policy(obs, t))
        obs, _, _, truncated, info = rec.step(actions[-1])
        observations.append(obs)
        infos.append(info)
    assert truncated
    return rec, observations, infos, actions, env.episode_record()


def _oracle(obs, actions):
    """14.2's table, computed here from o_0..o_T and the actions sent, at book values: per SKU and day,
    then means per day. Day t's sales, write-offs, charged multiplier and sold-out flag are the last
    columns of o_{t+1}'s histories; its holding stock is o_{t+1}'s on-hand of age 1 or more; its order
    after clipping is min(sent, floor(max(0, cap - IP) / pack)), with IP from o_t."""
    T, o0 = len(actions), obs[0]
    lp, c, pack = (np.asarray(o0[k], dtype=float) for k in ("list_price", "unit_cost", "case_pack"))
    d, hr, fee = (float(o0[k][0]) for k in ("disposal_rate", "holding_rate", "order_fee"))
    day = {k: [] for k in ("revenue", "cogs", "writeoff_cost", "holding_cost", "order_fees",
                           "units_sold", "units_written_off", "soldout_share", "price_multiplier")}
    for t in range(T):
        o, o1 = obs[t], obs[t + 1]
        s, z, m, so = (np.asarray(o1[k], dtype=float)[:, -1]
                       for k in ("sales_hist", "spoiled_hist", "price_hist", "soldout_hist"))
        p = np.array([K.grid_price_cents(float(lp[i]), K.GRID.index(round(float(m[i]), 2)))
                      for i in range(len(lp))]) / 100
        ip = np.asarray(o["on_hand"]).sum(axis=1) + np.asarray(o["pipeline"]).sum(axis=1)
        q = np.minimum(np.asarray(actions[t]["order"], dtype=float),
                       np.floor(np.maximum(0.0, np.asarray(o["capacity"]) - ip) / pack))
        day["revenue"].append(p * s)
        day["cogs"].append(c * s)
        day["writeoff_cost"].append((1 + d) * c * z)
        day["holding_cost"].append(hr * c / 365.0 * np.asarray(o1["on_hand"])[:, 1:].sum(axis=1))
        day["order_fees"].append(fee * (q > 0))
        day["units_sold"].append(s)
        day["units_written_off"].append(z)
        day["soldout_share"].append(so)
        day["price_multiplier"].append(m)
    per_sku = {k: np.mean(v, axis=0) for k, v in day.items()}
    per_sku["profit"] = per_sku["revenue"] - sum(per_sku[k] for k in STORE[1:5])
    return {k: float(per_sku[k].sum()) for k in STORE} | {"skus": {k: per_sku[k] for k in SKU}}


def _parse_summary(text):
    """The entries of the summary text, in order, as (label or None, field, value string). Every
    non-blank line must be one entry of the contract's form, so nothing else can be in the text."""
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        store = re.fullmatch(r"([a-z_]+): (\S.*)", line)
        sku = re.fullmatch(r"(S\d{2}) ([a-z_]+): (\S.*)", line)
        assert store or sku, f"not a summary entry: {line!r}"
        out.append((None, *store.groups()) if store else sku.groups())
    return out


def _check_text(text, want, n, days, counts=COUNTS):
    """The text holds exactly 14.2's fields, in order, at the stated precision, with `want`'s values, and
    the five counts as the bands of `counts` over an episode of `days` days and `n` SKUs."""
    printed = {k: counts[k] for k in PRINTED_COUNTS[1:]}
    printed["fallback_days"] = sum(v for k, v in counts.items() if k.startswith("fallback_days_"))
    of = _denominators(days, n)
    entries = _parse_summary(text)
    order = ([(None, f) for f in STORE] + [(f"S{i + 1:02d}", f) for i in range(n) for f in SKU]
             + [(None, f) for f in PRINTED_COUNTS])
    assert [(label, f) for label, f, _ in entries] == order
    for label, f, raw in entries:
        kind = SKU_KIND[f] if label else KIND[f]
        assert re.fullmatch(FORMAT[kind], raw), (label, f, raw, kind)
        if kind == "count":
            assert raw == _band(printed[f], of[f]), (f, raw, printed[f], of[f])
            continue
        x = want["skus"][f][int(label[1:]) - 1] if label else want[f]
        x = 100 * x if kind == "share" else x
        assert abs(float(raw.rstrip("%")) - x) <= HALF[kind] + 1e-9, (label, f, raw, x)


AGREE = K.make_world(n=4, t=24, w=8, h=8, sku={"shelf_life": [2, 0, 3, 1], "lead_time": [1, 2, 1, 3]})


@pytest.mark.parametrize("disposal", [0.0, 0.08])
def test_summary_agrees_with_the_record(disposal):
    """14.2 check 1, Agreement: on an unshifted small configuration with perishables, orders, clips and
    write-offs, at pi_L = 0 and v_T = 1, with d = 0 and d > 0, each store value before rounding, times
    the days, equals the record's revenue, cogs, spoilage_cost + disposal_cost, holding_cost, order_cost
    and profit (the sum of the rewards) to within 1e-6, and the SKU profits sum to the store's. Each
    value is also the one 14.2's table gives from the observations and actions."""
    w = dict(AGREE, disposal_rate=disposal)
    rec, obs, _, actions, r = _play(w, 5, K.random_policy(3))
    assert r["price_clipped"].any() and r["order_clipped"].any(), "the episode must clip prices and orders"
    assert r["spoiled"].sum() > 0 and (r["order_placed"] > 0).any(), "and write off units and place orders"
    v, T = rec.summary_values(COUNTS), w["T"]
    record = {"revenue": r["revenue"].sum(), "cogs": r["cogs"].sum(),
              "writeoff_cost": r["spoilage_cost"].sum() + r["disposal_cost"].sum(),
              "holding_cost": r["holding_cost"].sum(), "order_fees": r["order_cost"].sum(), "profit": r["reward"].sum()}
    for name in STORE:
        assert abs(v[name] * T - record[name]) <= 1e-6, (name, v[name] * T, record[name])
    assert abs(float(np.sum(v["skus"]["profit"])) - v["profit"]) <= 1e-9
    want = _oracle(obs, actions)
    for name in STORE:
        assert abs(v[name] - want[name]) <= 1e-9, name
    for name in SKU:
        assert np.allclose(v["skus"][name], want["skus"][name], rtol=0, atol=1e-9), name
    assert {k: v[k] for k in PRINTED_COUNTS} == PRINTED


@given(K.worlds(shift=False), K.policies(), SEEDS, st.data())
def test_summary_agrees_with_the_record_on_random_unshifted_worlds(world, pol, seed, data):
    """Check 1 as a property: every unshifted world at pi_L = 0 and v_T = 1, under any policy."""
    world = dict(world, lost_sale_penalty=0.0, terminal_value=1.0)
    rec, obs, _, actions, r = _play(world, seed, K.make_policy(pol))
    T = world["T"]
    of = _denominators(T, world["N"])
    counts = _counts(**{f: data.draw(st.integers(0, of[f]), label=f) for f in PRINTED_COUNTS})
    v = rec.summary_values(counts)
    assert abs(v["profit"] * T - r["reward"].sum()) <= 1e-6
    for name, terms in (("revenue", ["revenue"]), ("cogs", ["cogs"]), ("writeoff_cost", ["spoilage_cost", "disposal_cost"]),
                        ("holding_cost", ["holding_cost"]), ("order_fees", ["order_cost"])):
        assert abs(v[name] * T - sum(r[x].sum() for x in terms)) <= 1e-6, name
    assert abs(float(np.sum(v["skus"]["profit"])) - v["profit"]) <= 1e-9
    _check_text(rec.summary(counts), _oracle(obs, actions), world["N"], T, counts)


INVARIANT = K.make_world(n=4, t=20, w=8, h=8, sku={"shelf_life": [2, 0, 3, 0]})


@pytest.mark.parametrize("change", [("s_c", 3 / 7), ("s_c", -0.3), ("pi_L", 0.5), ("v_T", 0.6)],
                         ids=["s_c-up", "s_c-down", "pi_L", "v_T"])
def test_summary_text_ignores_true_cost_lost_sale_penalty_and_terminal_value(change):
    """14.2 check 2, Invariance: the same world, seed and fixed action sequence, with only s_c, pi_L or
    v_T changed, give a byte-identical summary text, while the record's profit differs, so the test can
    fail. The episodes are played through a training view, which hands out the reward, so a summary
    that read the reward would change too."""
    name, x = change
    other = (K.with_shift(INVARIANT, "s_c", x) if name == "s_c" else
             dict(INVARIANT, lost_sale_penalty=x) if name == "pi_L" else dict(INVARIANT, terminal_value=x))
    a, *_, ra = _play(INVARIANT, 8, K.random_policy(4), train=True)
    b, *_, rb = _play(other, 8, K.random_policy(4), train=True)
    assert ra["reward"].sum() != rb["reward"].sum(), "the change must move the record's profit"
    assert a.summary(COUNTS) == b.summary(COUNTS)


def test_summary_text_has_exactly_the_fields_at_the_stated_precision():
    """14.2 check 3, Content: the text parses back to exactly 14.2's fields, in order, at the stated
    precision, with the values 14.2's table gives, and to nothing else: every line is one entry. So it
    holds no day count, date, day of year, weekday or identity; the plainest ways of showing them are
    also checked by name."""
    w = K.make_world(n=5, t=9, world_id="zq7731-sealed", world_key=987654321, start_date="2014-07-04",
                     sku={"shelf_life": [2, 0, 3, 1, 0]})
    rec, obs, _, actions, _ = _play(w, 6, K.random_policy(2))
    text = rec.summary(COUNTS)
    _check_text(text, _oracle(obs, actions), w["N"], w["T"])
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
              "October", "November", "December"]
    for banned in WEEKDAYS + months + ["2014", "zq7731", "987654321", "small", "Today", "of the year"]:
        assert banned not in text, banned
    assert not re.search(r"\d{4}-\d{2}-\d{2}", text)


def test_summary_raises_before_truncation():
    """14.2 check 4, Timing: building the summary before truncation raises RuntimeError, as
    episode_record() does: before any reset, after reset, mid-episode, and again after the next reset.
    After truncation it is the summary of that episode alone."""
    w = K.make_world(n=3, t=6)
    rec = _recorder(K.sg().ArmView(K.env_for(w)))
    policy = K.const_policy(K.LIST, 1)

    def refused():
        for call in (rec.summary, rec.summary_values):
            with pytest.raises(RuntimeError):
                call(COUNTS)

    refused()
    texts = []
    for seed in (0, 1):
        obs, _ = rec.reset(seed=seed)
        for t in range(w["T"]):
            refused()
            obs, *_ = rec.step(policy(obs, t))
        texts.append(rec.summary(COUNTS))
    alone, *_ = _play(w, 1, policy)
    assert texts[0] != texts[1], "two seeds, two episodes"
    assert texts[1] == alone.summary(COUNTS), "the summary is of the latest episode only"


def test_summary_code_passes_the_static_check():
    """14.2 check 5, Source (first half): the module holding the summary code passes 14.5's static
    check for a non-reference arm, so it names neither episode_record, privileged nor any simulator
    internal."""
    module = inspect.getmodule(_text().Recorder)
    assert K.sg().check_arm_source("llm-A-practice", inspect.getsource(module)) == []


class _Replay:
    """A view with no simulator behind it: it replays what an episode's view returned, with a reward
    that is neither None nor the simulator's."""

    def __init__(self, obs, infos, spaces):
        self.observation_space, self.action_space = spaces
        self._first = (obs[0], infos[0])
        self._steps = [(obs[t + 1], 1e6 * (t + 1), False, t == len(obs) - 2, infos[t + 1]) for t in range(len(obs) - 1)]
        self._i = 0

    def reset(self, *, seed=None, options=None):
        self._i = 0
        return self._first

    def step(self, action):
        self._i += 1
        return self._steps[self._i - 1]


def test_summary_is_built_from_the_views_observations_info_and_actions_alone():
    """14.2 check 5, Source (second half): the summary's inputs are the episode's observations, info,
    actions and 9.4's counts alone. Replayed through a view with no simulator, no world and a made-up
    reward, the same observations, info and actions give the same summary, byte for byte."""
    w = K.make_world(n=4, t=12, sku={"shelf_life": [2, 0, 3, 1]})
    env = K.env_for(w)
    rec, obs, infos, actions, _ = _play(w, 4, K.random_policy(7))
    replay = _recorder(_Replay(obs, infos, (env.observation_space, env.action_space)))
    replay.reset(seed=4)
    for a in actions:
        replay.step(a)
    assert replay.summary(COUNTS) == rec.summary(COUNTS)
    assert replay.summary_values(COUNTS)["profit"] == rec.summary_values(COUNTS)["profit"]


@pytest.mark.parametrize("counts", [
    {k: v for k, v in COUNTS.items() if k != "notes_truncations"},  # one missing
    dict(COUNTS, days=12),                                          # an extra key could carry anything
    dict(COUNTS, price_clips=-1),
    dict(COUNTS, order_clips=2.5),
], ids=["missing", "extra", "negative", "fraction"])
def test_summary_refuses_counts_other_than_protocol_9_4s(counts):
    """Check 5: the counts are protocol 9.4's eight, as non-negative integers, and nothing else."""
    rec, *_ = _play(K.make_world(n=3, t=20), 0, K.random_policy(0))
    rec.summary(COUNTS)  # accepted as they are, so what is refused below is the one change
    for call in (rec.summary, rec.summary_values):
        with pytest.raises(ValueError):
            call(counts)


# ------------------------------------------------- the five counts as bands (T2.7c, D-0465)
def _limit(name, of):
    return {"zero": 0, "last-tenth": of // 10, "above-tenth": of // 10 + 1, "last-half": of // 2,
            "above-half": of // 2 + 1, "all-but-one": of - 1, "all": of}[name]


WORD = {"zero": "none", "last-tenth": "up to a tenth", "above-tenth": "up to a half", "last-half": "up to a half",
        "above-half": "more than a half", "all-but-one": "more than a half", "all": "all"}


@pytest.mark.parametrize("limit", list(WORD))
@pytest.mark.parametrize("field", PRINTED_COUNTS)
def test_summary_band_limits(field, limit):
    """Each of the five fields over its own denominator, at each limit of each band. With 20 days the
    tenth and the half are exact counts; with 23 they fall between two counts. The other four fields are
    0, so a count printed on the wrong line, or over another field's denominator, is seen."""
    n = 3
    for days in (20, 23):
        rec, *_ = _play(K.make_world(n=n, t=days), 0, K.random_policy(0))
        of = _denominators(days, n)[field]
        count = _limit(limit, of)
        assert _band(count, of) == WORD[limit], "the case is the limit it is named after"
        counts = _counts(**{field: count})
        assert _count_lines(rec.summary(counts)) == dict.fromkeys(PRINTED_COUNTS, "none") | {field: WORD[limit]}, (days, count)
        assert rec.summary_values(counts)[field] == count, "the values keep the whole number"


# why no printed figure grows with the episode's length
WHY = (dict.fromkeys(STORE, "mean per day") | dict.fromkeys(("units_sold", "units_written_off"), "mean per day")
       | {"profit": "mean per day",                   # the store's line and each SKU's
          "soldout_share": "share of the days",
          "price_multiplier": "mean per day",         # of the charged multiplier
          "fallback_days": "band of the days", "notes_truncations": "band of the days",
          "price_clips": "band of the SKU-days", "order_clips": "band of the SKU-days",
          "fallback_sku_fields": "band of the price and order fields"})


def test_summary_of_two_lengths_has_the_same_words_and_no_figure_that_grows():
    """One policy in one made-up world for 20 and for 40 days (the longer one's first 20 days are the
    shorter one's), with counts of the same share: the same words for all five fields. Every printed
    field has its reason in WHY; _check_text holds the means and the share against 14.2's table, which
    divides by the days, and the bands against the counts over their denominators."""
    n, words = 3, []
    for days in (20, 40):
        rec, obs, _, actions, _ = _play(K.make_world(n=n, t=days), 2, K.random_policy(5))
        of = _denominators(days, n)
        counts = _counts(fallback_days=days // 20, fallback_sku_fields=of["fallback_sku_fields"] // 3,
                         price_clips=3 * of["price_clips"] // 4, order_clips=of["order_clips"], notes_truncations=0)
        text = rec.summary(counts)
        assert {f for _, f, _ in _parse_summary(text)} == set(WHY)
        _check_text(text, _oracle(obs, actions), n, days, counts)
        words.append(_count_lines(text))
    assert words[0] == words[1] == {"fallback_days": "up to a tenth", "fallback_sku_fields": "up to a half",
                                    "price_clips": "more than a half", "order_clips": "all",
                                    "notes_truncations": "none"}


@pytest.mark.parametrize("field", [*PRINTED_COUNTS, "fallback_days-summed"])
def test_summary_refuses_a_count_above_its_denominator(field):
    """A count larger than what it is a share of has no band: ValueError, as for a negative count. In the
    last case each of the four causes is within the days and only their sum is above them."""
    n, days = 3, 20
    rec, *_ = _play(K.make_world(n=n, t=days), 0, K.random_policy(0))
    if field == "fallback_days-summed":
        counts = _counts(fallback_days=days + 1)
        assert all(v <= days for v in counts.values())
    else:
        counts = _counts(**{field: _denominators(days, n)[field] + 1})
    for call in (rec.summary, rec.summary_values):
        with pytest.raises(ValueError):
            call(counts)
