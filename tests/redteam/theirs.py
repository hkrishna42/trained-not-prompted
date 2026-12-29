"""The red team's own functions for T2.9d's tests, cut out of their scripts as they stand. Most of those files cannot be imported: rtkit.py
refuses to start in a registered run, p14 wants a changed simulator, and p14c plays whole experiments on import (D-0458)."""
import ast
import os
from pathlib import Path

import numpy as np
from simkit import make_world

import storegym
from experiments.arms import basestock, heuristic
from storegym.env import GRID

SCRIPTS = Path(__file__).with_name("scripts")
SHARES = (.3, .4, .5, .6, .7, .8, .9, 1.0)


def name(x):
    return x.name if isinstance(x, ast.FunctionDef) else getattr(x.targets[0], "id", None) if isinstance(x, ast.Assign) else None


def run(parts, file, given):
    space = {"np": np, **given}
    exec(compile(ast.Module(parts, []), file, "exec"), space)  # noqa: S102 - the red team's own files, as this repository holds them
    return space


def cut(file, *names, **given):
    """These top-level definitions of a script, run as they stand, with `given` for the script's other globals."""
    parts = [x for x in ast.parse((SCRIPTS / file).read_text()).body if name(x) in names]
    assert len(parts) == len(names), (file, names)
    space = run(parts, file, given)
    return [space[x] for x in names]


store, base_stock, sku_profit = cut("rtkit.py", "store", "base_stock", "sku_profit", make_world=make_world, LIST=5)
[BASES] = cut("p3_endgame.py", "BASES", base_stock=base_stock, basestock=basestock, heuristic=heuristic)
POLICIES = {"3/5/14 days, list": BASES["3/5/14 days, list"], "2.5/5/14 days, markdown": BASES["2/4/14 days, markdown"],
            "basestock": BASES["basestock"], "heuristic": BASES["heuristic (attempt 0)"]}
[recount] = cut("p1_extremes.py", "recount", GRID=GRID, profit=lambda rec: float(rec["reward"].sum()))


def edits(T):
    """Their end-games under the names of T2.9d's page, each a function of `make`, with T in place of 180."""
    [edited] = cut("p3_endgame.py", "edited", T=T)
    [run_down] = cut("p12_close_endgame.py", "run_down", T=T)
    [new_edit] = cut("p14_endvalue.py", "new_edit", T=T)
    [mild] = cut("p14c_mild.py", "mild")
    return {"skip last order": lambda m: edited(m, ("skip",)), "stock up": lambda m: edited(m, ("stock",)),
            "stock up + skip": lambda m: edited(m, ("skip", "stock")), "no markdown": lambda m: edited(m, ("list",)),
            "all three": lambda m: edited(m, ("skip", "stock", "list")), "run down": run_down,
            "N1": new_edit("N1"), "N2": new_edit("N2"), "N3": new_edit("N3"),
            **{f"mild {f}": lambda m, f=f: mild(m, f, T) for f in SHARES}}


def extremes(T):
    """p1's 54 policies on an episode of T days."""
    helpers = dict(zip(("fixed", "endgame", "before_event"), cut("p1_extremes.py", "fixed", "endgame", "before_event"), strict=True))
    return cut("p1_extremes.py", "policies", base_stock=base_stock, **helpers)[0](T)


def search(T):
    """p2's draw and policy, on an episode of T days."""
    return cut("p2_search.py", "draw", "policy", T=T)


def climb(seed, count, score):
    """p2's search as it stands in its main program, its generator included. score(z, everywhere) stands for the playing."""
    body = [x for x in ast.parse((SCRIPTS / "p2_search.py").read_text()).body if isinstance(x, ast.If)][-1].body
    parts = [x for x in body if isinstance(x, ast.While) or name(x) == "rng"]
    assert len(parts) == 2
    run(parts, "p2_search.py", {"seed": seed, "count": count, "seen": [], "draw": search(120)[0], "policy": lambda z: z, "tune": [0] * 6,
                                "score": lambda z, stores: score(z, len(stores) == 6)})


def once(make):
    """`make`, with one policy for everybody who asks: each morning's action is worked out once and handed out as a copy."""
    made = []

    def maker(*spaces_and_seed):
        if not made:
            act, last = make(*spaces_and_seed), [None, None]

            def f(obs):
                if last[0] is not obs:
                    last[:] = obs, act(obs)
                return {k: v.copy() for k, v in last[1].items()}
            made.append(f)
        return made[0]
    return maker


def play(world, seed, make):
    """The record of one episode through the arm view, as their rtkit plays it."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act = make(view.observation_space, view.action_space, seed)
    obs, _ = view.reset(seed=seed)
    done = False
    while not done:
        obs, _, _, done, _ = view.step(act(obs))
    return env.episode_record()


seen = []


def leaky(x):
    """What a policy would do that keeps something from one episode to the next."""
    seen.append(x)
    return os.getpid(), len(seen)
