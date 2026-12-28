"""A copy of the runner's files, for tests that stand a file in for one of the lab's (T4.2d)."""
import shutil

import experiments.evaluate as ev


def plant(monkeypatch, tree, files):
    """Points the runner at a copy of its files in `tree`, with {name: text} among them. An arm's own process loads the arm,
    and what the arm imports, from the runner's folder, so a stand-in has to be a file there."""
    for d in ("experiments", "src"):
        shutil.copytree(ev.ROOT / d, tree / d, ignore=shutil.ignore_patterns("tests", "sft", "__pycache__"))
    for name, text in files.items():
        (tree / name).write_text(text)
    for name, path in {"ROOT": tree, "ARMS_DIR": tree / "experiments" / "arms", "CHECKED": tree / "experiments"}.items():
        monkeypatch.setattr(ev, name, path)
