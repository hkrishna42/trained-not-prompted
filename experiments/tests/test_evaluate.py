"""The runner's episode summary (protocol 5.1) against the simulator's record (env_spec 14.3), the
privileged handle (env_spec 14.5) and what a run writes. tests/runner (T2.2) covers static_profit,
order invariance and the process per episode; these cover the rest of T2.8's runner."""
import json
import os
import subprocess
import sys

import numpy as np
import pytest
import simkit as K

import experiments.evaluate as ev

FIELDS = {  # protocol 5.1, by group, as the protocol names them
    "arm", "run_id", "campaign", "world_id", "declared_worlds", "world_family", "base_world_id", "shift_family",
    "shift_level", "variant", "eval_seed", "train_seed", "privileged",
    "days_run", "pricing_regime", "profit", "revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost",
    "order_cost", "lost_sales_penalty", "terminal_adjustment", "purchase_cost",
    "demand_units", "sales_units", "lost_units", "sku_days", "stockout_sku_days", "received_units", "spoiled_units",
    "received_units_by_class", "spoiled_units_by_class", "price_change_sku_days", "above_list_sku_days",
    "median_sku_price_changes_per_week", "peak_stock_value", "mean_stock_value",
    "price_clips", "order_clips", "order_clips_by_class", "estimation_fallbacks_by_class", "fallback_days_parse",
    "fallback_days_refusal", "fallback_days_timeout", "fallback_days_transport", "fallback_days_exception",
    "fallback_sku_fields", "notes_truncations", "held_input_days", "untrained_input_days",
    "api_calls", "input_tokens", "output_tokens", "cost_usd", "served_model_mismatches",
    "static_profit",
}
CLASSES = ("short", "medium", "non_perishable")


def world(sku=None, **kw):
    """Non-perishable, short and medium SKUs (book shelf life 0, 3 and 10), with a costly lost sale,
    a disposal cost and a terminal value below 1, so every cost term is non-zero."""
    return K.make_world(n=3, t=21, sku={"shelf_life": [0, 3, 10], **(sku or {})}, lost_sale_penalty=0.2,
                        disposal_rate=0.08, terminal_value=0.6, **kw)


def episode(w, seed=3):
    env = K.env_for(w)
    ep = K.rollout(env, K.random_policy(seed), seed, w["T"])
    return env.episode_record(), ep


def test_the_summary_carries_exactly_protocol_5_1s_fields():
    rec, _ = episode(world())
    s = ev.summarize(rec, world(), arm="random", kind="dev", run_id="R-x", campaign=None)
    assert set(s) == FIELDS
    json.dumps(s, allow_nan=False)  # JSON-native, no NaN


def test_the_summary_aggregates_the_record():
    w = world()
    rec, _ = episode(w)
    s = ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign="c1")
    T, N = rec["sales"].shape
    pi = rec["price_index"]
    changes = (pi != np.vstack([np.full((1, N), 5), pi[:-1]])).sum(axis=0)
    cost = np.asarray(w["skus"]["unit_cost"])
    stock = (rec["on_hand_end"] * cost).sum(axis=1)
    assert s["profit"] == pytest.approx(rec["reward"].sum())
    assert s["days_run"] == T == 21 and s["sku_days"] == T * N and s["pricing_regime"] == "free"
    assert s["received_units"] == rec["on_hand_initial"].sum() + rec["arrivals"].sum()
    assert s["stockout_sku_days"] == int((rec["lost"] > 0).sum())
    assert s["price_change_sku_days"] == int(changes.sum())
    assert s["above_list_sku_days"] == int((pi > 5).sum())
    assert s["median_sku_price_changes_per_week"] == pytest.approx(float(np.median(changes / (T / 7))))
    assert s["peak_stock_value"] == pytest.approx(stock.max()) and s["mean_stock_value"] == pytest.approx(stock.mean())
    assert s["price_clips"] == int(rec["price_clipped"].sum()) and s["order_clips"] == int(rec["order_clipped"].sum())
    for j, c in enumerate(("non_perishable", "short", "medium")):
        assert s["spoiled_units_by_class"][c] == rec["spoiled"][:, j].sum()
        assert s["received_units_by_class"][c] == rec["on_hand_initial"][j] + rec["arrivals"][:, j].sum()
        assert s["order_clips_by_class"][c] == {"clipped": int(rec["order_clipped"][:, j].sum()), "sku_days": T}
    for key in ("revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost",
                "lost_sales_penalty", "terminal_adjustment", "purchase_cost"):
        assert s[key] == pytest.approx(rec[key].sum()) and s[key] != 0, key  # world() makes every term bite
    assert s["static_profit"] is None and s["privileged"] is False and s["campaign"] == "c1"
    assert s["eval_seed"] == 3 and s["train_seed"] is None and s["world_family"] == "small"
    assert s["declared_worlds"] == (None if rec["declared_worlds"] == "none" else rec["declared_worlds"])
    assert s["api_calls"] == 0 and s["cost_usd"] == 0.0 and s["estimation_fallbacks_by_class"] is None


def test_stock_value_is_at_true_unit_cost_under_a_cost_shift():
    """Protocol 5.1: peak and mean stock value at true unit cost, which a cost shift moves (env_spec 12)."""
    w = K.with_shift(world(), "s_c", 3 / 7)
    rec, _ = episode(w)
    s = ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign=None)
    stock = (rec["on_hand_end"] * np.asarray(w["skus"]["unit_cost"]) * (1 + 3 / 7)).sum(axis=1)
    assert s["peak_stock_value"] == pytest.approx(stock.max())
    assert (s["shift_family"], s["shift_level"]) == ("s_c", pytest.approx(3 / 7))


@pytest.mark.parametrize("key", ["revenue", "purchase_cost", "on_hand_initial"])
def test_the_summary_refuses_a_record_whose_identities_fail(key):
    """env_spec 14.3: the code asserts the profit identity, the cash identity and the link."""
    w = world()
    rec, _ = episode(w)
    rec[key] = rec[key].astype(float)
    rec[key].flat[0] += 1.0
    with pytest.raises(AssertionError):
        ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign=None)


def test_static_profit_is_written_only_for_naive_official():
    w = world()
    rec, _ = episode(w)
    for arm, kind in (("naive", "dev"), ("random", "official"), ("basestock", "official")):
        assert ev.summarize(rec, w, arm=arm, kind=kind, run_id="R", campaign=None)["static_profit"] is None
    sp = ev.summarize(rec, w, arm="naive", kind="official", run_id="R", campaign=None)["static_profit"]
    assert len(sp) == 3 and all(len(r) == 8 for r in sp)
    assert [v is None for v in sp[1]] == [not (3 <= j <= 6) for j in range(8)]  # range [3, 6], null outside


@pytest.mark.parametrize("arm", ["random", "naive", "basestock"])
def test_held_and_untrained_input_days_are_null_for_the_reference_arms(arm):
    """Protocol 5.1 (v1.6.1, D-0159): the two counts are for ppo and ppo-ref only and null for every
    other arm. These arms have no network inputs, so the counts do not apply: null, not 0."""
    s = ev.play(arm, world(), 0, kind="dev", run_id="R", campaign=None)["summary"]
    assert s["held_input_days"] is None and s["untrained_input_days"] is None


FAKE_PPO = '''
import numpy as np
def features(obs):
    """input 0: total pipeline (the design fixes it at 0 when L = 1); 1: holding_rate; 2: on-hand of SKU 0."""
    return np.array([obs["pipeline"].sum(), obs["holding_rate"][0], obs["on_hand"][0].sum()])
def input_sets():
    return {0: 0.0, 1: HELD_RATE}, {2: 0.0}
def make(observation_space, action_space, seed):
    n = len(action_space["order"].nvec)
    return lambda obs: {"price": np.full(n, 5), "order": np.where(np.arange(n) == 0, 0, 1)}
'''


@pytest.mark.parametrize("held_rate", [0.25, 0.40])
def test_held_and_untrained_input_days_count_a_constructed_episode(tmp_path, monkeypatch, held_rate):
    """Protocol 4.3, 5.1 (D-0159), by hand. A fake ppo arm never orders SKU 0, so its on-hand (input
    2, in C_run at 0) is non-zero exactly on the days before its day-0 stock runs out; the pipeline is
    empty at lead time 1 and the holding rate is 0.25, so with C fixed at (0, 0.25) no day is a
    held-input day, and with 0.40 every day is."""
    (tmp_path / "ppo.py").write_text(FAKE_PPO.replace("HELD_RATE", str(held_rate)))
    monkeypatch.setattr(ev, "ARMS_DIR", tmp_path)
    w = world(sku={"lead_time": [1, 1, 1]})
    s = ev.play("ppo", w, 0, kind="dev", run_id="R", campaign=None)["summary"]
    env = K.env_for(w)
    ep = K.rollout(env, lambda o, t: {"price": np.full(3, 5), "order": np.array([0, 1, 1])}, 0, w["T"])
    stocked = sum(ep.obs[t]["on_hand"][0].sum() != 0 for t in range(w["T"]))
    assert 0 < stocked < w["T"]
    assert s["untrained_input_days"] == stocked
    assert s["held_input_days"] == (0 if held_rate == 0.25 else w["T"])


def test_the_privileged_handle_goes_only_to_the_three_reference_arms():
    """env_spec 14.5: kind model to oracle and oracle-list, kind hindsight to hindsight, none to others."""
    env = K.env_for(world())
    env.reset(seed=0)
    for arm in ("naive", "random", "basestock", "heuristic", "pto", "ppo", "pac-A", "llm-A", "oracles"):
        assert ev.privileged_handle(arm, env) is None, arm
    assert "shocks" not in ev.privileged_handle("oracle", env)()
    assert "shocks" not in ev.privileged_handle("oracle-list", env)()
    assert "shocks" in ev.privileged_handle("hindsight", env)()


def run(tmp_path, kind, seeds=(0, 1), arm="basestock"):
    wpath = tmp_path / "w.json"
    wpath.write_text(json.dumps(world(family="dev", world_id="dev-x")))
    rd = tmp_path / f"run-{kind}"
    rd.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS="dev", HARNESS_RUN_DIR=str(rd), HARNESS_RUN_ID="R-t")
    out = subprocess.run([sys.executable, "-m", "experiments.evaluate", "--arm", arm, "--world", str(wpath),
                          "--seeds", *map(str, seeds)], cwd=ev.ROOT, env=env, capture_output=True, text=True,
                         check=False, timeout=600)
    assert out.returncode == 0, out.stderr
    return rd


def test_a_run_writes_episodes_and_a_result_without_a_score(tmp_path):
    """Protocol 4.2: a dev-world run before an arm's attempt 0 writes no score in result.json; the
    runner never does, so every result.json holds counts only. Episodes are in the order given."""
    rd = run(tmp_path, "dev", seeds=(2, 0))
    eps = [json.loads(x) for x in (rd / "episodes.jsonl").read_text().splitlines()]
    assert [e["eval_seed"] for e in eps] == [2, 0] and all(e["arm"] == "basestock" for e in eps)
    res = json.loads((rd / "result.json").read_text())
    assert set(res["metrics"]) == {"episodes", "store_days"} and res["metrics"] == {"episodes": 2, "store_days": 42}
    assert not (rd / "trajectories").exists()


def test_an_official_run_writes_one_trajectory_per_episode(tmp_path):
    """Protocol 5.1: the action, price, order, sales, lost sales, spoilage and stock per SKU-day."""
    rd = run(tmp_path, "official", seeds=(0, 1))
    files = sorted((rd / "trajectories").iterdir())
    assert [f.name for f in files] == ["dev-x__seed0.npz", "dev-x__seed1.npz"]
    with np.load(files[0]) as z:
        assert set(z.files) == {"action_price", "action_order", "price_index", "price", "order_placed", "sales",
                                "lost", "spoiled", "on_hand_end"}
        assert all(z[k].shape == (21, 3) for k in z.files)


def test_an_arm_that_is_not_built_is_refused(tmp_path):
    with pytest.raises(AssertionError, match="oracle"):
        run(tmp_path, "dev", arm="oracle")
