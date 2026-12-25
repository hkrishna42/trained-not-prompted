"""Scratch check for T3.4: crosscheck.py's anchors (naive and the budget-0 oracle) on t34-reduced-1, eval seeds
5000-5019, under two code roots, compared bit for bit: realised profits, the oracle's report, and the hash of
every day's applied price index and placed order."""
import hashlib, json, os, shutil, subprocess, sys
import numpy as np


def dump(out):
    import storegym
    from experiments import refdp
    from experiments.ppo import crosscheck as X
    w, res = X.reduced_world(), {"refdp_file": refdp.__file__}
    for s in X.EVAL_SEEDS:
        env = storegym.StoreEnv(world=w)
        view = storegym.ArmView(env)
        oracle = refdp.Oracle(view.action_space, list_only=False, budget=0)
        obs, _ = view.reset(seed=s)
        done = False
        while not done:
            obs, _, _, done, _ = view.step(oracle.act(obs, lambda: env.privileged("model")))
        rec = env.episode_record()
        rep = oracle.report()
        res[str(s)] = {"oracle": float(rec["reward"].sum()), "naive": X.naive_profit(w, s),
                       "via_crosscheck": X.oracle_profit(w, s)[0],
                       "expected_profit": rep["expected_profit"], "restricted_skus": rep["restricted_skus"],
                       "replans": rep["replans"], "methods": [k.get("method", "exact") for k in rep["skus"]],
                       "actions_sha": hashlib.sha256(rec["price_index"].tobytes() + rec["order_placed"].tobytes()).hexdigest()}
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        old, new, rd = sys.argv[2], sys.argv[3], os.environ["HARNESS_RUN_DIR"]
        shutil.copy(__file__, os.path.join(rd, "anchors_cmp.py"))
        out = {}
        for name, root in (("old", old), ("new", new)):
            p = os.path.join(rd, f"anchors_{name}.json")
            subprocess.run([sys.executable, __file__, "--dump", p], check=True, cwd=os.path.dirname(__file__),
                           env=dict(os.environ, PYTHONPATH=root, OMP_NUM_THREADS="1"))
            out[name] = json.load(open(p))
        seeds = [k for k in out["old"] if k != "refdp_file"]
        differ = {s: [k for k in out["old"][s] if out["old"][s][k] != out["new"][s][k]] for s in seeds}
        differ = {s: v for s, v in differ.items() if v}
        result = {"metrics": {"seeds_compared": len(seeds), "seeds_differing": len(differ), "identical": not differ},
                  "differing": differ, "refdp_files": {n: out[n]["refdp_file"] for n in out}}
        json.dump(result, open(os.path.join(rd, "result.json"), "w"), indent=1)
        print(json.dumps(result))
    else:
        dump(sys.argv[2])
