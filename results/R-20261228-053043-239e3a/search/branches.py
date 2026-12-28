import subprocess, sys
import storegym
assert "/over/storegym/" in storegym.__file__, storegym.__file__
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout
for b in sys.argv[1:]:
    files = [f for f in git("ls-tree", "-r", "--name-only", b, "--", "experiments/arms", "experiments/ppo/train.py", "experiments/refdp.py", "experiments/refmip.py", "experiments/refmodel.py", "src/storegym/text.py").split() if f.endswith(".py")]
    bad = {}
    for f in files:
        arm = "oracle" if "ref" in f or "oracle" in f or "hindsight" in f else "ppo" if "ppo" in f else "llm-A"
        if v := storegym.check_arm_source(arm, git("show", f"{b}:{f}")): bad[f] = v
    print(f"{b:36s} {git('rev-parse', '--short', b).strip()} {len(files)} files, refused: {bad or 'none'}")
