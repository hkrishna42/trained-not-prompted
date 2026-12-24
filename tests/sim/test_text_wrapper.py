"""Text-wrapper parity (14.2, item 18; built in T2.7). The rendered text carries every field of section
10 and nothing else: parsing the text back gives the array observation, field by field.

render(obs) is a function of the observation alone, so it cannot carry anything the observation does
not. parse_observation(text, observation_space) gets the shapes from the space and the values from
the text only. Floats are compared to 1e-9: decimal text against binary floats; prices are exact
cents and rates are short decimals, so any real loss of information is far larger than that."""
import datetime as dt
import json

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
