"""The runner against the harness's record of the run (T4.2b, T4.2c): the two cases that the review of T4.2c found missing
(docs/reviews/task-T4.2c__test-engineer__r1.md, minors 1 and 2). The other cases are the table DIFFER in
experiments/tests/test_llm_arm.py. test-engineer writes only under tests/, so these two stand here and borrow that file's
throwaway lab and its official run. No lab but the throwaway one is read, and no model is called."""
from pathlib import Path

import pytest

from experiments.tests.test_llm_arm import lab, moved, official  # noqa: F401 (lab and official are fixtures)


def refused(play, capfd, arm, **case):
    """What DIFFER's own test asserts: nothing is called and nothing is written."""
    with pytest.raises(SystemExit) as e:
        play(arm=arm, **case)
    assert e.value.code == 2 and "run_id None, not R-t" in capfd.readouterr().err
    assert play.double.bodies == [] and not list(play.rd.iterdir())


@pytest.mark.parametrize("arm", ["llm-A", "naive"])
def test_another_runs_own_folder_is_refused_when_a_link_gives_it_this_runs_name(official, capfd, arm):  # noqa: F811
    """D-0303: "a link counts as the folder it leads to". The record is looked up under the name of the folder, R-a, which
    has none, and not under the name of the link, R-t, which has the record of the run that is to play."""
    refused(official, capfd, arm, rd="links/R-t", after=lambda root: moved(root.parent / "links/R-t", root / "results/R-a"))


def by_number(root):
    own = (root / "results/R-t").stat()
    return Path("/.vol", str(own.st_dev), str(own.st_ino))


def in_other_letters(root):
    moved(root / "results", root.parent / "store")
    return root.parent / "STORE/R-t"


@pytest.mark.xfail(strict=True, raises=pytest.fail.Exception,
                   reason="T4.2c review, minor 2: the next change to experiments/evaluate.py is to refuse these; then this mark goes")
@pytest.mark.parametrize("second_name", [lambda root: root / "re\u017fults/R-t", by_number, in_other_letters],
                         ids=["results with a long s", "by its number", "the folder results links to, in other letters"])
def test_a_folder_inside_a_runs_own_is_refused_by_a_second_name_that_is_no_link(official, lab, capfd, second_name):  # noqa: F811
    """D-0303: without a record a test plays only outside the results folder. Some file systems give one folder a second name
    that no link shows: this Mac's disk takes the long s for an s and any letter case for another, and /.vol names a folder
    by its device and inode. A run that made a folder inside its own could play another arm there, as a test."""
    (lab / "results/R-t").mkdir(parents=True)
    name = second_name(lab)
    if not name.exists() or not name.samefile(lab / "results/R-t"):
        pytest.skip("this file system gives the folder no such name")
    refused(official, capfd, "naive", rd=name / "x")
