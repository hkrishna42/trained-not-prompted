"""The runner tests reuse the simulator tests' world builder (tests/sim/simkit.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim"))
