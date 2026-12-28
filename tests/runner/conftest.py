"""The runner tests reuse the simulator tests' world builder (tests/sim/simkit.py), and import experiments/ from the
repository root, as experiments/tests/conftest.py does."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]
