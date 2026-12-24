"""Text-wrapper parity (14.2, item 18; built in T2.7). The rendered text carries every field of section
10 and nothing else: parsing the text back gives the array observation, field by field.

render(obs) is a function of the observation alone, so it cannot carry anything the observation does
not. parse_observation(text, observation_space) gets the shapes from the space and the values from
the text only. Floats are compared to 1e-9: decimal text against binary floats; prices are exact
cents and rates are short decimals, so any real loss of information is far larger than that."""
import datetime as dt
import json

import numpy as np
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


def test_labels_date_line_and_no_identity():
    """14.2: SKUs under stable labels S01..; "Today is <weekday>, day <doy> of the year."; no world,
    store or item identity (section 11 item 5)."""
    tx = _text()
    w = K.make_world(n=4, t=3, world_id="zq7731-sealed", world_key=987654321, start_date="2014-07-04")
    env = K.env_for(w)
    ep = K.rollout(env, K.naive_policy(), 0, 3)
    for t in range(3):
        text = tx.render(ep.obs[t])
        day = dt.date(2014, 7, 4) + dt.timedelta(days=t)
        assert f"Today is {WEEKDAYS[day.weekday()]}, day {day.timetuple().tm_yday} of the year." in text
        for i in range(4):
            assert f"S{i + 1:02d}" in text
        assert "zq7731" not in text and "987654321" not in text


def test_identical_observations_give_identical_text_across_a_cost_shift():
    """A cost-shift world shows the same observations as its base (section 11), so the same text:
    nothing true reaches the wrapper."""
    tx = _text()
    w = K.make_world(n=3, t=4)
    a = K.rollout(K.env_for(w), K.random_policy(1), 2, 4)
    b = K.rollout(K.env_for(json.loads(json.dumps(K.with_shift(w, "s_c", 3 / 7)))), K.random_policy(1), 2, 4)
    assert [tx.render(o) for o in a.obs] == [tx.render(o) for o in b.obs]
