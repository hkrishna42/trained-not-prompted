"""T2.9d's tests import experiments/ and tests/redteam/ from the repository root, and the test kit's world builder (tests/sim/simkit.py), as
tests/runner does."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]
