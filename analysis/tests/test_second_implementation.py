"""A small batch of second_implementation.py, so that it stays in step with confirm.py. Its docstring has the commands for a large one."""
import subprocess
import sys

import pytest
import second_implementation

from analysis import confirm as A


@pytest.mark.parametrize("coarse, comparisons, curves", [(False, 150, 30), (True, 100, 20)])
def test_the_second_implementation_agrees(coarse, comparisons, curves):
    tests, differs, _ = second_implementation.run(A, comparisons, curves, coarse)
    assert differs == [] and tests > 2000
    assert A.ALPHA["H4"] == 0.025 / 9


@pytest.mark.parametrize("argv, found, code, said", [
    (["3", "1"], (12, [], {"met": 1}), 0, "\n12 tests compared, 0 cases differ\n{'met': 1}\n"),
    (["3", "1", "coarse"], (12, [("curves", 0, "x")], {}), 1, "('curves', 0, 'x')\n12 tests compared, 1 cases differ\n{}\n"),
    (["planted"], [("one", 3), ("another", 1)], 0, "one: 3 cases differ\nanother: 1 cases differ\n"),
    (["planted"], [("one", 3), ("another", 0)], 1, "one: 3 cases differ\nanother: NO cases differ\n")])
def test_its_exit_says_what_it_found(monkeypatch, capsys, argv, found, code, said):
    """Section 15 of docs/review_responses/T3.7d-expected.md. What is printed stays as it was."""
    monkeypatch.setattr(second_implementation, "run", lambda *_: found)
    monkeypatch.setattr(second_implementation, "planted", lambda _: iter(found))
    assert second_implementation.main(argv) == code and capsys.readouterr().out == said


@pytest.mark.parametrize("delta, code", [("0.05", 0), ("0.06", 1)])
def test_the_program_ends_with_that_exit(delta, code):
    """The whole program, once as it is and once against a confirm.py with another smallest difference of interest."""
    words = ("import runpy, sys; from analysis import confirm; confirm.DELTA = float(sys.argv.pop(1)); "
             "runpy.run_module('analysis.tests.second_implementation', run_name='__main__')")
    ended = subprocess.run([sys.executable, "-c", words, delta, "40", "4"], check=False, capture_output=True, text=True, cwd=A.R.ROOT)
    assert ended.returncode == code and "tests compared" in ended.stdout, ended.stderr[-500:]
