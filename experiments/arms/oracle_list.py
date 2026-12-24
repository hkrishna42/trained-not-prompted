"""`oracle-list` (protocol 4.5, D-0073): the model-oracle with every price held at list (grid index 5),
so only its orders are planned. The same planner and the same privileged("model") knowledge as
`oracle`; holding list is an ordinary action, allowed under either regime (env_spec 14.4). A reference
for the pricing share (protocol 5.6), not a bound.
"""
from experiments.refdp import Oracle


def make(observation_space, action_space, seed, privileged):
    oracle = Oracle(action_space, list_only=True)

    def act(obs):
        return oracle.act(obs, privileged)

    act.report = oracle.report
    return act
