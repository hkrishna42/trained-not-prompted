"""Scratch breakage for T3.4's no-peek test (prof-rl r1): the same test as experiments/tests/test_ppo.py's
test_future_demand_parameters_do_not_reach_the_past, with the trained train.Policy wrapped so that it reads
tomorrow's demand parameter from the world and orders one more case when it jumps. The test must fail."""
import math
import sys

sys.path[:0] = ["/Users/hari/Desktop/retail-sim/.claude/worktrees/agent-a73dded850820e108", "/Users/hari/Desktop/retail-sim/.claude/worktrees/agent-a73dded850820e108/tests/sim", "/Users/hari/Desktop/retail-sim/.claude/worktrees/agent-a73dded850820e108/experiments/tests"]
import numpy as np
import simkit as K
import test_ppo as T
from hypothesis import given, settings
from hypothesis import strategies as st
from test_no_peek import _same_up_to, future_perturbed

from experiments.ppo import train as P


def peeking_policy(world):
    pol, lb, w = P.Policy(T.no_peek_checkpoint()), np.asarray(world["skus"]["log_base"]), world["W"]

    def act(obs, t):
        a = pol.act(obs)
        if w + t + 1 < len(lb) and lb[w + t + 1, 0] > lb[w + t, 0] + 1:   # day t + 1 demand parameter: the future
            a["order"] = a["order"] + 1
        return a
    return act


@settings(max_examples=40, derandomize=True, deadline=None, database=None)
@given(K.worlds(), st.integers(0, 2**31), st.data())
def test_a_peeking_policy_is_caught(world, seed, data):
    world = T.pinned(world)
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    factor = data.draw(st.sampled_from([math.log(50.0), -math.log(50.0)]))
    other = future_perturbed(world, t, factor)
    a = K.rollout(K.env_for(world), peeking_policy(world), seed, world["T"])
    b = K.rollout(K.env_for(other), peeking_policy(other), seed, world["T"])
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True),         "the perturbation must reach the simulator"
