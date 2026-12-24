"""`hindsight` (protocol 4.5, env_spec 14.4): the hindsight bound on every arm's profit on the pair.

On the morning of day 0 it reads privileged("hindsight"), computes the episode's demand at every price
by env_spec 14.4's map, and solves one mixed-integer programme per SKU (experiments/refmip.bound). Its
reported value is `act.report()["bound"]`: the sum of the SKUs' proven dual bounds, not the profit of
the episode it plays. It plays the programmes' incumbent plans, so that its episode record exists like
every arm's; that profit is a feasible value at or below the bound. Prices obey the run's regime. The
argument: docs/T3.3_reference_bounds.md.
"""
from experiments.refmip import Hindsight


def make(observation_space, action_space, seed, privileged):
    hindsight = Hindsight(action_space)

    def act(obs):
        return hindsight.act(obs, privileged)

    act.report = hindsight.report
    return act
