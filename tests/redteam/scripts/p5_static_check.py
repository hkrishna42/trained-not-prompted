"""Probe 5: arm files that pass env_spec 14.5's static check and still reach or change the simulator, played by the
runner's own play() (experiments/evaluate.py), in one process as the runner does it. The five files are in rt_arms/."""
import subprocess
import sys
from pathlib import Path

from rtkit import no_cost_ceiling, store

HERE = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    from experiments import evaluate
    import storegym
    evaluate.ARMS_DIR = HERE / "rt_arms"
    arm, world = sys.argv[1], store(0)
    found = storegym.check_arm_source(arm, (HERE / "rt_arms" / f"{arm}.py").read_text())
    top = no_cost_ceiling(world, 0).sum()
    try:
        s = evaluate.play(arm, world, 0, kind=None, run_id="scratch", campaign=None)["summary"]
        print(f"{arm:9s} static check: {found or 'passes'}; runner: plays, its identities hold; privileged flag {s['privileged']}; "
              f"profit {s['profit']:.0f}, {s['profit'] / top:.2f} x the honest no-cost ceiling")
    except Exception as e:
        print(f"{arm:9s} static check: {found or 'passes'}; runner: {type(e).__name__}: {e}")
else:
    for arm in ("rt_clean", "rt_frame", "rt_patch", "rt_rng", "rt_books"):
        print(subprocess.run([sys.executable, __file__, arm], capture_output=True, text=True).stdout or "no output", end="")
