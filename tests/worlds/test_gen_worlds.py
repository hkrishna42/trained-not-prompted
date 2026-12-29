"""What the world files hold: env_spec 5.1, 5.2, 10, 12.1 and 13, protocol 3.2 to 3.5, 7.5 (S8, S9) and 8.1, and 2.5's table.
Every expected value is worked out here from the kit's tables, one field at a time, and none with the generator's code."""
import json
import math
from fractions import Fraction

import numpy as np
import pytest
import worldkit as K

import storegym.world

T, W, H, F = 180, 28, 28, 14  # P02 to P05
WORLD = {"data_origin", "family", "world_id", "base_world_id", "world_key", "N", "n_dept", "season_k", "T", "W", "H", "F", "q_max", "lambda_max", "price_grid", "age_bins", "pipeline_bins",
         "holding_rate", "order_fee", "d_cap", "n_min", "j_init", "picking_share", "lost_sale_penalty", "disposal_rate", "terminal_value", "pricing_regime", "start_date", "calendar",
         "shift", "variants", "skus"}
SKUS = {"dept", "list_price", "unit_cost", "case_pack", "lead_time", "shelf_life", "price_range", "draw_r", "elasticity", "log_base", "dispersion", "zero_share", "source"}
CONSTANTS = {"T": T, "W": W, "H": H, "F": F, "q_max": 64, "lambda_max": 8, "price_grid": [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2], "age_bins": 61, "pipeline_bins": 12, "holding_rate": 0.25,
             "order_fee": 0.25, "d_cap": 21, "n_min": 2, "j_init": 3, "picking_share": 0, "lost_sale_penalty": 0, "disposal_rate": 0, "terminal_value": 1.0}  # env_spec 4, 15.2 and 15.3
PACKS_UNDER_P42 = {"full": [12, 24, 16, 12, 12, 12, 12, 12, 12, 16], "tiny": [12, 12, 24, 12, 12]}  # P42 at 12, by hand: max(12, n_i) for perishables


@pytest.fixture(params=["full", "tiny"])
def run(request):
    return request.getfixturevalue(request.param)


def close(values, tolerance=1e-10):
    return pytest.approx(values, abs=tolerance, rel=tolerance)


# ---------------------------------------------------------------- which worlds, and who they are
def test_there_is_one_base_world_for_each_store_window_and_draw(run):
    """Protocol 3.5: one draw in a train or dev store-window, two in a test one. The reserve store has none."""
    want = {}
    for split, role, draws in (("train", "train_dev", (1,)), ("dev", "train_dev", (1,)), ("test", "test", (1, 2))):
        for store in run.shape.of_role(role):
            for first, _ in run.shape.windows[split]:
                want |= {f"{store}-{first}-{n}": (split, K.world_key(store, first, n)) for n in draws}
    got = {w["world_id"]: (w["family"], w["world_key"]) for _, w in run.base}
    assert got == want and len(run.base) == len(want)
    assert all(w["base_world_id"] is None and w["data_origin"] == "simulated" for _, w in run.base)


def test_every_test_world_has_each_moved_world_once(run):
    """S8's regime, S9's four variants and every level of the index. Nothing is made from a train or dev world."""
    base = {w["world_id"] for _, w in run.pairs("sealed/test")}
    suffixes = {"sealed/constrained": ["constrained"], "sealed/shift": [x["name"] for x in run.index["levels"]], "sealed/variant": list(K.VARIANTS)}
    for folder, names in suffixes.items():
        worlds = [w for _, w in run.pairs(folder)]
        assert sorted(w["world_id"] for w in worlds) == sorted(f"{b}.{name}" for b in base for name in names)
        assert all(w["base_world_id"] == w["world_id"].partition(".")[0] for w in worlds)


def test_the_keys_of_the_base_worlds_differ_and_a_moved_world_keeps_its_bases(run):
    keys = {w["world_id"]: w["world_key"] for _, w in run.base}
    assert len(set(keys.values())) == len(keys)
    assert all(w["world_key"] == keys[w["base_world_id"]] for _, w in run.moved) and run.moved


def test_a_world_file_has_exactly_the_keys_of_the_interface(run):
    """An item's or a store's name in a world would tell an arm more than a position does (env_spec 10, D-0047)."""
    assert all(set(w) == WORLD and set(w["skus"]) == SKUS and set(w["calendar"]) == {"events", "snap"} for w in run.worlds.values())


# ---------------------------------------------------------------- the store
def test_the_constants_are_env_specs(run):
    n = {"N": len(run.shape.skus), "n_dept": len(run.shape.departments), "season_k": run.shape.spec["harmonics"]}
    for _, w in run.base:
        assert {k: w[k] for k in CONSTANTS | n} == CONSTANTS | n
        assert (w["pricing_regime"], w["shift"], w["variants"]) == ("free", None, [])


def test_the_calendar_starts_on_the_windows_first_day_and_shows_the_stores_snap_days(run):
    """T + F rows (env_spec 9). The columns are every event of the whole calendar in V8's order, with its run-up behind it."""
    columns = list(K.days_on(run.shape).values())
    for e, w in run.base:
        days = range(e["first_day"], e["first_day"] + T + F)
        assert w["start_date"] == K.date_of(e["first_day"]).isoformat()
        assert w["calendar"]["events"] == [[int(day in on) for on in columns] for day in days]
        assert w["calendar"]["snap"] == [K.snap_on(run.shape.stores[e["store"]][0], day) for day in days]
    assert any(any(map(any, w["calendar"]["events"][T:])) for _, w in run.base)  # an event after a window's last day is seen


# ---------------------------------------------------------------- the SKUs
def exact_margin(sku) -> Fraction:
    """env_spec 5.2, step 3, in exact arithmetic: 1 / b_hat, or the edge of the band as the decimal it is."""
    at_an_edge = sku.source not in ("data", "weak")
    return Fraction(str(K.margin(sku))) if at_an_edge else 1 / Fraction(str(K.b_hat(sku)))


def test_the_book_cost_is_rounded_with_a_half_cent_up(run):
    ties = set()
    for e, w in run.base:
        rows, at = run.item_stores(e)
        for i, (sku, row) in enumerate(zip(run.shape.skus, rows, strict=True)):
            cents = row["list_price_cents"][at]
            cost = cents * (1 - exact_margin(sku))
            assert (w["skus"]["list_price"][i], w["skus"]["unit_cost"][i]) == (cents / 100, math.floor(cost + Fraction(1, 2)) / 100)
            ties |= {sku.source} if cost % 1 == Fraction(1, 2) else set()
    if run.shape is K.FULL:
        assert ties >= {"edge_elastic", "edge_inelastic", "wrong_sign"}  # the kit's prices put a half cent on every edge, and on one `data` SKU


def test_what_an_item_has_at_its_position_in_every_world(run):
    """env_spec 16 item 23, and D-0047: position i is the same item in every world."""
    skus, departments = run.shape.skus, sorted(run.shape.departments)
    for e, w in run.base:
        rows, _ = run.item_stores(e)
        assert {k: w["skus"][k] for k in ("dept", "case_pack", "lead_time", "shelf_life", "price_range", "source", "dispersion", "zero_share")} == {
            "dept": [departments.index(x.dept) for x in skus], "case_pack": [x.pack for x in skus], "lead_time": [1] * len(skus), "shelf_life": [x.life for x in skus],
            "price_range": [run.shape.departments[x.dept][4] for x in skus], "source": [x.source for x in skus], "dispersion": [r["k"] for r in rows], "zero_share": [r["zero_share"] for r in rows]}
    floored = {w["world_id"] for _, w in run.base if 0.01 in w["skus"]["dispersion"]}
    assert floored == ({"SIM_A3-225-1", "SIM_A3-405-1", "SIM_A3-613-1"} if run.shape is K.FULL else set())  # k, and not k_hat = 0.004


# ---------------------------------------------------------------- the draws
def drawn(run, w) -> tuple[list, list]:
    """(ln r, the log of the level's ratio) of a base world, from its key alone (env_spec 5.2 steps 4 and 5, 13)."""
    departments, skus = sorted(run.shape.departments), run.shape.skus
    z_dept, e_sku, _, e_level = K.normals(w["world_key"], len(departments), len(skus))
    log_r = []
    for sku, e in zip(skus, e_sku, strict=True):
        z = sku.loading * z_dept[departments.index(sku.dept)] + math.sqrt(1 - sku.loading**2) * e
        log_r.append(K.log_ratio(sku.s, z, K.LIMIT["elasticity"]) if sku.source in ("data", "weak") else 0.0)
    store, first, _ = w["world_id"].split("-")
    rows, at = run.item_stores({"store": store, "first_day": int(first)})
    return log_r, [K.log_ratio(row["level_se"][at], z, K.LIMIT["level"]) for row, z in zip(rows, e_level, strict=True)]


def test_the_elasticities_are_the_estimates_times_the_worlds_own_draw(run):
    for _, w in run.base:
        r = [math.exp(x) for x in drawn(run, w)[0]]
        assert w["skus"]["draw_r"] == close(r)
        assert w["skus"]["elasticity"] == close([-K.b_hat(sku) * x for sku, x in zip(run.shape.skus, r, strict=True)])
        for sku, x in zip(run.shape.skus, w["skus"]["draw_r"], strict=True):
            assert x == 1.0 if sku.source not in ("data", "weak") else 3 ** (-1 / 3) < x < 3 ** (1 / 3)


@pytest.mark.parametrize("shape", [K.FULL, K.TINY], ids=lambda x: x.name)
def test_the_draw_itself_leaves_an_edge_sku_at_r_1_and_draws_the_others(shape, tmp_path):
    """env_spec 16 item 19 (T2.6a). Asked of base_worlds alone. Through the command, the split test, check_world or the
    checks of the inputs refuse most faults of this draw first, and then no test ever sees what was drawn."""
    from analysis.calibration import m5
    t = K.tables(shape)
    K.write(tmp_path, t)
    params, test_params = (json.loads((tmp_path / K.NAMES[k]).read_text()) for k in ("params", "test_params"))
    calendar = m5.read_calendar(tmp_path / K.NAMES["calendar"], simulated=True)
    roles = m5.split_stores(params["fitted"]["stores"])
    made = K.gen().base_worlds(params, test_params, calendar, roles, t.secret)
    worlds = [b.world for bases in made.values() for b in bases]
    assert worlds
    for w in worlds:
        for sku, r, beta in zip(shape.skus, w["skus"]["draw_r"], w["skus"]["elasticity"], strict=True):
            if sku.source in ("data", "weak"):
                assert r != 1.0 and 3 ** (-1 / 3) < r < 3 ** (1 / 3) and beta == close(-K.b_hat(sku) * r)
            else:
                assert r == 1.0 and beta == close(-K.b_hat(sku))


def test_the_two_draws_of_a_test_store_window_differ_in_the_draw_alone(run):
    worlds = {w["world_id"]: w for _, w in run.pairs("sealed/test")}
    for name in [n for n in worlds if n.endswith("-1")]:
        one, two = worlds[name], worlds[name[:-1] + "2"]
        assert {k for k in WORLD if one[k] != two[k]} == {"world_id", "world_key", "skus"}
        assert {k for k in SKUS if one["skus"][k] != two["skus"][k]} == {"draw_r", "elasticity", "log_base"}


def log_means(run, e) -> np.ndarray:
    """env_spec 5.1 at list price, by day (-W to T - 1) and SKU, without the level's draw."""
    (rows, at), on = run.item_stores(e), K.days_on(run.shape)
    effects = {x["dept"]: x["effects"] for x in run.fit_of(e["store"])["departments"]}
    out = np.empty((W + T, len(rows)))
    for d in range(-W, T):
        day = e["first_day"] + d
        date, snap = K.date_of(day), K.snap_on(run.shape.stores[e["store"]][0], day)
        angle = 2 * math.pi * date.timetuple().tm_yday / 365.25
        for i, (sku, row) in enumerate(zip(run.shape.skus, rows, strict=True)):
            x = effects[sku.dept]
            season = sum(a * math.sin(k * angle) + b * math.cos(k * angle) for k, (a, b) in enumerate(x["season"], 1))
            events = sum(v for name, v in x["events"].items() if day in on[name])
            out[d + W, i] = row["level"][at] + row["trend"] * (d - 89) / 365.25 + x["weekday"][date.weekday()] + x["snap"] * snap + season + events
    return out


def test_the_log_mean_is_env_spec_5_1s_times_the_levels_draw(run):
    """Days -W to T - 1, one row each. The test worlds take their own fit's effects (protocol 3.5, L2)."""
    for e, w in run.base:
        level = drawn(run, w)[1]
        assert np.array(w["skus"]["log_base"]) == close(log_means(run, e) + np.array(level))
        assert all(abs(x) < K.LIMIT["level"] for x in level)


# ---------------------------------------------------------------- the moved worlds
def test_a_moved_world_differs_from_its_base_in_the_one_change_alone(run):
    """V4 and V7. A shift's value is the index's double, so that an episode's shift_level can be matched to it."""
    base = {w["world_id"]: w for _, w in run.pairs("sealed/test")}
    level = {x["name"]: x for x in run.index["levels"]}
    packs = PACKS_UNDER_P42[run.shape.name]
    for e, w in run.moved:
        name = w["world_id"].partition(".")[2]
        want = {**base[w["base_world_id"]], "world_id": w["world_id"], "base_world_id": w["base_world_id"]}
        if name == "constrained":
            want |= {"pricing_regime": "constrained"}  # its family stays test
        elif name in level:
            want |= {"family": "shift", "shift": {"factor": level[name]["factor"], "value": level[name]["value"]}}
        else:
            want |= {"family": "variant", "variants": [{"param": name, "value": K.VARIANTS[name][1]}]}
            if name == "P42":
                want["skus"] = {**want["skus"], "case_pack": packs}
        assert w == want, e["path"]


def test_every_world_passes_the_loaders_rules(run):
    """V5: check_world applies all of them but the seal's table, to a world of any family."""
    assert [storegym.world.check_world(w) for w in run.worlds.values()] == [None] * len(run.worlds)


# ---------------------------------------------------------------- nothing is typed that a file gives
CHANGED = {"P03": ("30", {"W": 30}), "P04": ("21", {"H": 21}), "P05": ("12", {"F": 12}), "P07": ("48", {"q_max": 48}), "P25": ("6", {"lambda_max": 6}), "P31": (0.3, {"holding_rate": 0.3}),
           "P32": (0.5, {"order_fee": 0.5}), "P39": (14, {"d_cap": 14}), "P40": (3, {"n_min": 3}), "P41": (2, {"j_init": 2}), "P43": (0.2, {"picking_share": 0.2}),
           "P44": (0.1, {"lost_sale_penalty": 0.1}), "P45": (0.05, {"disposal_rate": 0.05}), "P46": (0.9, {"terminal_value": 0.9}),
           "P33": ([1, 2, 3, 5, 6, 10, 12, 20], {}), "P34": (3.0, {}), "P35": ([3, 6], {}), "P36": ([9, 20], {}), "P42": ({"perishable": 5, "non_perishable": 10}, {})}


def changed_operating(t):
    for p, (value, _) in CHANGED.items():
        K.set_parameter(t, p, **({"spec_default": value} if p in K.TEXT else {"default": value, "spec_default": str(value)}))
    return t


def test_the_worlds_follow_another_operating_file(tmp_path):
    """Every value that a world takes from it, changed at once, within its range."""
    worlds = K.build(tmp_path, changed_operating(K.tables(K.TINY))).worlds
    want = {k: v for _, values in CHANGED.values() for k, v in values.items()}
    assert worlds
    for w in worlds.values():
        assert {k: w[k] for k in want} == want
        # by hand: n_i = 12, 6, 20, 3 and 6 at three days a case; of the two short items, with 3 to 6 days, the slower gets 6 and the other 4
        assert w["skus"]["shelf_life"] == [0, 4, 0, 20, 6] and w["skus"]["case_pack"] == ([12, 12, 20, 12, 12] if w["world_id"].endswith(".P42") else [12, 6, 20, 5, 6])
        assert len(w["skus"]["log_base"]) == 30 + T and len(w["calendar"]["events"]) == len(w["calendar"]["snap"]) == T + 12


def test_the_order_in_which_a_file_lists_its_rows_moves_no_world(tmp_path, tiny):
    """A department's number is its place in ascending dept_id (V3 and 2.5), an item-store is known by its two names and an
    effect by its column's. So a file in another order gives the same worlds, unless the generator refuses it, which the
    words leave to it."""
    assert tiny.index
    for part in ("departments", "item_stores", "events"):
        t = K.tables(K.TINY)
        for table in (t.params["fitted"], t.test_params):
            if part == "events":
                for d in table["departments"]:
                    d["effects"]["events"] = dict(reversed(d["effects"]["events"].items()))
            else:
                table[part].reverse()
        try:
            worlds = K.build(tmp_path / part, t).worlds
        except ValueError:
            continue
        assert worlds == tiny.worlds, part
