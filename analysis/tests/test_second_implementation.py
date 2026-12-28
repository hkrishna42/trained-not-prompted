"""A small batch of second_implementation.py, so that it stays in step with confirm.py. Its docstring has the commands for a large one."""
import pytest
import second_implementation

from analysis import confirm as A


@pytest.mark.parametrize("coarse, comparisons, curves", [(False, 150, 30), (True, 100, 20)])
def test_the_second_implementation_agrees(coarse, comparisons, curves):
    tests, differs, _ = second_implementation.run(A, comparisons, curves, coarse)
    assert differs == [] and tests > 2000
    assert A.ALPHA["H4"] == 0.025 / 9
