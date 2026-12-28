"""Reference values on one made-up store: naive, oracle-list, oracle and hindsight (T3.3), with wall time."""
import sys, time
import storegym
from rtkit import store, profit, no_cost_ceiling
from experiments.arms import naive, oracle, oracle_list, hindsight
w = store(int(sys.argv[1]), n=int(sys.argv[2]), t=int(sys.argv[3]))
def run(m, kind=None):
    env = storegym.StoreEnv(world=w); view = storegym.ArmView(env)
    act = m.make(view.observation_space, view.action_space, 0, *([lambda: env.privileged(kind)] if kind else []))
    obs, _ = view.reset(seed=0); done = False
    while not done:
        obs, _, _, done, _ = view.step(act(obs))
    return profit(env.episode_record()), (act.report().get("bound") if kind == "hindsight" else None)
for n, m, k in (("naive", naive, None), ("oracle-list", oracle_list, "model"), ("oracle", oracle, "model"), ("hindsight", hindsight, "hindsight")):
    t = time.time(); J, b = run(m, k); print(n, round(J, 1), "" if b is None else f"bound {b:.1f}", f"{time.time()-t:.1f}s", flush=True)
print("ceiling", no_cost_ceiling(w, 0).sum())
