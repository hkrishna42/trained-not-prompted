"""experiments/ runs from the repository root (python -m experiments.<module>); the root goes on sys.path so that
a bare `pytest experiments/tests` imports it too."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
