# D-0400: T3.5a closes on its acceptance; the forged compiled file and eight conditions without a test are repaired in T3.5b, before any run that counts

- Date: 2026-12-28T09:25:27Z
- Actor: lead
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Both first reviews of T3.5a find the acceptance met and say revise. The test-engineer's three majors concern the check of D-0371. (1) other_code() compares two code objects with !=, and CPython 3.12 maps a specialised instruction back to its general form before it compares. A compiled file with one forged instruction therefore plays: the run ends with exit 0 and 172 units received in place of 116, and the record carries the hash of the source. D-0382's variable does not help, because the arm's process does not get it, and D-0395's two commands leave __pycache__ out. (2) Compiled files without a source, which the integrity-auditor found too and D-0395 answers. (3) Eight conditions that the code meets and no test holds. T3.5b changes the same file next, before T4.4 freezes it. T3.5b and the pilot T3.3a both wait for the same signature of Hari's: the supplement for the one, the harness patch before T2.6 writes a world for the other.

## Options considered

(a) Repair it in T3.5a: a new runner file and its four runs from main again; then T3.5b changes the file and makes them once more. (b) Repair it in T3.5b, correct the sentences now, and let no run that counts go through the runner before T3.5b is on main (pick). (c) Name the forged file as not caught and leave it to the auditor. (d) Give the arm's and the episode's process /var/empty as well: 1.2 to 2.7 CPU seconds more for each process, by the reviewer's timing.

## Decision

(b). IN T3.5b: (1) other_code() also compares the instructions as they are stored (_co_code_adaptive), in every nested code object; the reviewer's forged file is the test, red on 4e5be568. (2) The reviewer's tests for the eight conditions go in once the author of T3.5b's tests, who did not write them, has read them; T3.5b's reviewers judge them. (3) The runner's parser gets allow_abbrev=False, with a test. (4) The docstring of evaluate.py names a compiled file without a source among the things not caught and says where it is looked for (D-0395); and it says of threads only what the two variables do: numpy's and torch's in the arm's process, not those of scipy's HiGHS. (5) D-0377's bound on the cost, a tenth of a CPU second per episode, is replaced by a twentieth of the runner's CPU time for the episode (event 3751), and T3.5b's cost run measures it again. NOW: rl-engineer corrects the sentences on T3.5a's page and answers both reports. UNTIL T3.5b IS ON MAIN no run on which a freeze, a choice or a claim rests goes through the runner: T3.3a's first run, T3.5's first run and every scored dev run wait for it. This widens event 3649.

## Why

(a) makes the same runs twice, and no run that counts lies between the two tasks. (c) leaves open the one thing that D-0371 was made to refuse, and its only trace is a file that neither git nor the record shows. (d) costs more than comparing one more field. The reviewer measured that the stored instructions are the same for all 87 of our sources when Python compiles them honestly, so (1) should refuse no honest file. The reviewer accepts this order if the sentences are corrected now and D-0395's look is made before T3.3a.

## How we would know it was wrong

A run is refused for a compiled file that Python made from the same source; or a run that counts goes through the runner before T3.5b is on main; or T3.5b is still open when T2.6's dev worlds are ready: then points (1) to (3) go in by themselves, with their own runs.
