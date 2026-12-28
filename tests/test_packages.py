"""T2.4c: analysis/ and scripts/ are packages of their own (D-0406). Without an __init__.py in them, Python prefers a regular
package of the same name from any later place on its path, and the environment's packages are such a place."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["analysis", "scripts"])
def test_a_package_of_the_same_name_behind_the_checkout_does_not_play(tmp_path, name):
    """In a real process, started from the checkout as the programs are. Python looks in the working directory first (-c and
    -m), then in PYTHONPATH, where the planted package stands, then in the environment's packages."""
    planted = tmp_path / name / "__init__.py"
    planted.parent.mkdir()
    planted.touch()
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, "-c", f"import {name}; print({name}.__file__)"], cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    assert done.stdout.strip() == str(ROOT / name / "__init__.py")
