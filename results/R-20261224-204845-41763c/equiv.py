"""Scratch equivalence check for T3.4's review fixes: train both implementations for 20 rollouts with
attempt 0's settings on t34-reduced-1 under the code root given, score every checkpoint on eval seeds
5000-5004, and dump everything; with --compare, run both roots in fresh processes and compare bit for bit."""
import json, os, shutil, subprocess, sys
import numpy as np


def dump(out):
    import torch
    torch.set_num_threads(1)
    from experiments.ppo import crosscheck as X, sb3_ref as S, train as P
    w = X.reduced_world()
    res = {}
    for impl, fn, seed in (("single", P.train, 300), ("sb3", S.train_sb3, 310)):
        cks = fn(X.train_views(w, P.HP["n_stores"]), [w], fixed=X.fixed_of(w), seed=seed, rollouts=20, checkpoints=20)
        for k, ck in enumerate(cks):
            res[f"{impl}_{k}_net"] = np.concatenate([t.numpy().ravel() for t in ck["net"].values()])
            for f in ("mean", "var", "first", "c_run", "fixed_row", "held_cols"):
                res[f"{impl}_{k}_{f}"] = np.asarray(ck[f])
            ev = X.evaluate(ck, w, range(5000, 5005))
            res[f"{impl}_{k}_profit"] = np.array([e["profit"] for e in ev])
            res[f"{impl}_{k}_counts"] = np.array([[e["held_input_days"], e["untrained_input_days"], e["clip_input_days"]] for e in ev])
    np.savez(out, **res)


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        old, new, rd = sys.argv[2], sys.argv[3], os.environ["HARNESS_RUN_DIR"]
        shutil.copy(__file__, os.path.join(rd, "equiv.py"))
        tmp = os.path.join(os.path.dirname(__file__), "dumps")
        os.makedirs(tmp, exist_ok=True)
        for name, root in (("old", old), ("new", new)):
            env = dict(os.environ, PYTHONPATH=root, OMP_NUM_THREADS="1")
            subprocess.run([sys.executable, __file__, "--dump", os.path.join(tmp, name + ".npz")], env=env, check=True,
                           cwd=os.path.dirname(__file__))
        a, b = np.load(os.path.join(tmp, "old.npz")), np.load(os.path.join(tmp, "new.npz"))
        diff = sorted(k for k in a.files if not np.array_equal(a[k], b[k]))
        result = {"metrics": {"arrays_compared": len(a.files), "arrays_differing": len(diff),
                              "identical": not diff and sorted(a.files) == sorted(b.files)},
                  "differing": diff, "old_root": old, "new_root": new,
                  "final_profit_mean": {i: float(a[f"{i}_19_profit"].mean()) for i in ("single", "sb3")}}
        json.dump(result, open(os.path.join(rd, "result.json"), "w"), indent=1)
        print(json.dumps(result["metrics"]))
    else:
        dump(sys.argv[2])
