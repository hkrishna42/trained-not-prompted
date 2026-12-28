"""World keys, world IDs and the numbers that a draw takes: env_spec 13 with V1, V3 and V18, and env_spec 16 item 20 over
many simulated keys. The file of the secret part, and who may see a key, are in test_gen_secret.py. What one draw does
with its numbers is tested in tests/calibration/test_cal_rules.py."""
import numpy as np
import pytest
import worldkit as K
from scipy.stats import kstest, truncnorm

PLACES = [("SIM_A1", 821, 1), ("SIM_A1", 821, 2), ("SIM_A1", 82, 11), ("SIM_A1", 1001, 1), ("SIM_M1", 821, 1)]


@pytest.mark.parametrize("secret", [K.SECRET, K.SECRET[::-1]], ids=["the kit's secret part", "another"])
def test_a_world_key_is_the_integer_that_env_spec_13_defines(secret):
    assert [K.generated_key(*p, secret) for p in PLACES] == [K.world_key(*p, secret) for p in PLACES]


def test_a_world_id_has_hyphens_where_the_hashed_text_has_bars():
    assert [K.gen().world_id(*p) for p in PLACES[:3]] == ["SIM_A1-821-1", "SIM_A1-821-2", "SIM_A1-82-11"]


@pytest.mark.parametrize("n_dept, n_skus", [(3, 10), (2, 5), (1, 1)])
def test_the_numbers_of_a_draw_are_one_call_cut_in_order(n_dept, n_skus):
    for place in PLACES:
        got, want = K.gen().normals(K.world_key(*place), n_dept, n_skus), K.normals(K.world_key(*place), n_dept, n_skus)
        assert len(got) == 4 and all(np.array_equal(a, b) for a, b in zip(got, want, strict=True))


def test_over_many_worlds_the_draws_have_the_distribution_that_env_spec_5_2_states():
    """Two SKUs of one department, 12,000 simulated worlds. Each ln r has the normal of its own standard error, cut to the
    limit; the scores of the two correlate as the product of their loadings; and neighbouring keys have nothing in common.

    The bound is four standard errors for each of 36 correlations. 12,000 keys, not 3,000: with the first 3,000 the kit's own
    formula gives one of 4.3 standard errors, by chance, so a right generator would have failed. This was found and mended
    before any generator existed, and the bound in standard errors did not change."""
    from analysis.calibration import rules
    s, w, limit = np.array([0.5, 0.12]), np.array([0.7, 0.55]), K.LIMIT["elasticity"]
    numbers = [K.gen().normals(K.generated_key(f"SIM_N{j // 10}", 225 + 180 * (j % 5), 1 + j // 5 % 2), 1, 2) for j in range(12000)]
    z, e, level = np.array([x[0] for x in numbers]), np.array([x[1] for x in numbers]), np.array([x[3] for x in numbers])
    log_r = np.array([rules.log_ratio(s, w, *pair, limit) for pair in zip(z, e, strict=True)])
    assert np.abs(log_r).max() < limit
    for i in range(2):
        assert kstest(log_r[:, i], truncnorm(-limit / s[i], limit / s[i], scale=s[i]).cdf).pvalue > 1e-4
        assert kstest(level[:, i], "norm").pvalue > 1e-4
    score = w * z + np.sqrt(1 - w**2) * e
    noise = 4 / np.sqrt(len(numbers))  # four standard errors of a correlation of 0
    assert abs(np.corrcoef(score.T)[0, 1] - w[0] * w[1]) < noise
    columns = np.column_stack([z, e, level])
    assert np.abs(np.corrcoef(columns.T) - np.eye(5)).max() < noise and np.abs(np.corrcoef(columns[1:].T, columns[:-1].T)[:5, 5:]).max() < noise


def _with_sku(k, **changes):
    t = K.tables(K.TINY)
    t.params["fitted"]["skus"][k].update(changes)
    t.params["fitted"]["envelope"]["elasticity"]["drawn_skus"] = sum(x["source"] in ("data", "weak") for x in t.params["fitted"]["skus"])
    return t


def test_a_changed_source_moves_no_other_skus_draw(tmp_path):
    """Every SKU has its number in the stream, an edge SKU's going unused (env_spec 13, item 2 of the order)."""
    before = K.build(tmp_path / "a", K.tables(K.TINY)).worlds
    after = K.build(tmp_path / "b", _with_sku(3, beta_tilde=-3.1, source="data", b_hat=3.1, margin=1 / 3.1)).worlds
    base = [p for p, w in before.items() if w["base_world_id"] is None]
    assert len(base) == 6
    for path in base:
        one, two = before[path]["skus"]["draw_r"], after[path]["skus"]["draw_r"]
        assert one[3] == 1 and two[3] != 1 and one[:3] + one[4:] == two[:3] + two[4:]


def test_without_any_uncertainty_a_ratio_is_one(tmp_path):
    worlds = K.build(tmp_path, _with_sku(0, s=0.0)).worlds
    assert {w["skus"]["draw_r"][0] for w in worlds.values()} == {1.0} and all(w["skus"]["draw_r"][1] != 1 for w in worlds.values())
