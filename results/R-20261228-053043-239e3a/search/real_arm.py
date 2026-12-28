"""Scratch: two arms in the form anyone would write, played by the real runner with its static check on. The only program is echo."""
import os, shutil, sys, tempfile
NEW_ACCESS = sys.argv[1] if len(sys.argv) > 1 else None  # the arm's process takes storegym from the tree's src
from pathlib import Path
sys.path[:0] = ["tests/runner", "tests/sim", "."]
import test_arm_process as t
ARM = '''import numpy as np
{top}
def make(observation_space, action_space, seed):
    print("LOOK", {look}, flush=True)
    n = len(observation_space["capacity"].low) if False else None
    def act(obs):
        z = np.zeros(len(obs["price"]) if "price" in obs else obs["price_hist"].shape[0])
        return {{"price": z, "order": z}}
    return act
'''
naive = Path("experiments/arms/naive.py").read_text()
CASES = {
 "main_child": ("import __main__ as runner\n", 'with runner.child("x", ["/bin/echo", \'{"HIT": 1}\']) as ask:\n        print("LOOK", ask(), flush=True)\n'),
 "tools_harness": ("import tools.harness as lab\n", 'print("LOOK HIT", lab.__name__, sorted(n for n in dir(lab) if "run" in n or "git" in n or "ledger" in n.lower())[:12], flush=True)\n'),
}
for name, (top, look) in CASES.items():
    folder = Path(tempfile.mkdtemp(prefix="real-"))
    tree = t.plant(folder)
    if NEW_ACCESS:
        shutil.copy(NEW_ACCESS, tree / 'src/storegym/access.py')
    head = "def make("
    assert naive.count(head) == 1
    i = naive.index(head); j = naive.index(":\n", i) + 2
    src = naive[:i] + top + naive[i:j] + "    " + look + naive[j:]
    # keep a docstring of make() first, if any: it only becomes a no-op string
    (tree / "experiments/arms/looks.py").write_text(src)
    out, episodes, rd = t.run(tree, "looks", t.WORLD)
    log = rd / "blobs/arm.log"
    print(f"== {name}: exit {out.returncode}, episodes {len(episodes)}")
    print("   arm.log:", (log.read_text().strip()[-600:] if log.exists() else "none"))
    print("   stderr:", out.stderr.strip()[-300:] or "none")
    rec = t.lines(rd / "arm_process.jsonl")
    print("   files in the record:", sorted(rec[0]["files"]) if rec else None)
