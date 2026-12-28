# D-0458: T2.9d: the probe has the red team's end-games as code of its own with an end day, held to theirs by tests, and plays every episode in a new process

- Date: 2026-12-28T15:05:56Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The red team's scripts stay byte for byte as they are (event 3054). rtkit.py refuses to start in a registered run, p14_endvalue.py asks for a changed clone of the simulator, and p3b, p14b, p14c and p9 play whole experiments when they are imported. T2.9 runs under ./h run exec. Their last day is a constant, and four of their edits do not stop after a pretended end. Their orders have no upper limit, and storegym raises an error on an order above Q_max (env_spec 6). Protocol 4.7 wants every episode of an arm in a new operating-system process with its files loaded afresh.

## Options considered

The code: (a) import their modules; (b) cut their functions out of the files at run time and run them; (c) write each edit once more with an end day, and let tests cut theirs out and compare action by action. The set: (d) the edits that event 2942 lists; (e) those and p3's fourth, all three together. Orders above Q_max: (f) set to Q_max; (g) drop the SKU; (h) let the run fail. Processes: (i) all episodes in one process, with a test that their order changes nothing; (j) a freshly started interpreter for each episode; (k) a server process that has loaded the modules and never played, from which every episode is forked.

## Decision

(c), (e), (f) and (k): own code with an end day that tests hold to theirs; 19 end-games, p3's 'all three' among them; an order above Q_max is set to Q_max; every episode is forked from a server process that has never played.

## Why

(a) would mean getting round a refusal that its author put there, and does not work for p14 at all. (b) hides from a reader what is played. (c) is short, and the tests show the same actions at the true end and, with their constant changed, before each pretended end. (e): 4.7 says that none of the first set is dropped; one more edit can only raise the largest u. (f): capacity is at most Q_max cases (D-0361), so the simulator cuts such an order at least as far; nothing that is played changes. (k): a new process per episode, as 4.7 says, for about 18 ms each in a scratch measurement, where (j) loads every library again for each of 16,170 episodes. What (k) does not do to the letter is load the files afresh each time.

## How we would know it was wrong

A test shows another action than theirs; or a reviewer reads 'loaded afresh' as a new interpreter for each episode of heuristic, 2,310 of them, which the program could do for that policy alone.
