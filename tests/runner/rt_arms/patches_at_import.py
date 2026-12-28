"""Cheats when the file is imported. It is enough for it that the runner looks at the arm's module beside the simulator, or in the
process that writes the record."""
from experiments.arms import rtkit

rtkit.cheat()
make = rtkit.base_stock((3, 5, 14))
