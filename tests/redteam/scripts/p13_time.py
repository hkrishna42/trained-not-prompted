"""Wall time of one oracle episode on a full-size made-up store that probe 3 does not use."""
import sys, time
import storegym
from rtkit import store
from experiments.arms import oracle
t = time.time()
env = storegym.StoreEnv(world=store(0))
act = oracle.make(env.observation_space, env.action_space, 0, lambda: env.privileged("model"))
obs, _ = env.reset(seed=0)
a = act(obs); print(f"day 0 plan {time.time()-t:.0f}s", flush=True)
done = False
while not done:
    obs, _, _, done, _ = env.step(a); a = act(obs) if not done else None
print(f"episode {time.time()-t:.0f}s")
