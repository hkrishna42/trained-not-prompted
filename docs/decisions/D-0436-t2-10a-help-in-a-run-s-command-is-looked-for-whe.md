# D-0436: T2.10a: --help in a run's command is looked for where any run is recognised, -h is not, and a withheld look that decides is said in one sentence on each side

- Date: 2026-12-28T13:39:46Z
- Actor: stats-analyst
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

report.py is opened again for two changes (event 4116). The lead chose that a run whose command asks for --help is no fit of the recorded sales, because first_fit() had taken R-20261228-113853-15576d (event 3956) for one. With it goes prof-stats' new minor of event 4113: a zero-day row says that its withheld look decides the verdict. Left to the code were three points: where the condition on --help sits, whether -h counts too, and where the words stand on the in-sample side, which had no sentences.

## Options considered

(1) The condition in first_fit() alone, or in runs_of(), which first_fit() and the check of the two runs against the ledger both use. (2) --help alone, or -h too. (3) The words as a column of their own on both sides, inside the reason for the withheld look, or as a sentence on each side.

## Decision

(1) In runs_of(). (2) --help alone. (3) One sentence on each side, in the closed file and in the open one: 'The withheld look decides this verdict.' and 'In-sample the withheld look decides the verdict.' The table prints both in its column of sentences.

## Why

(1) The two places recognise a run in the same way, so one condition serves both, and a run that only asked for help is refused as the fit or the count with a clear message. (2) The two errors do not weigh the same. A run taken for a fit that was none makes the report say that the definitions were changed after the first fit: that speaks against us, and the caption names the run, so it is found. A fit that is missed could make it say 'fixed before' although it was not. Other programs in a shell line take -h, so looking for it could miss a fit. (3) The table prints the row's sentences already and T2.10's text takes them over; a column would be empty in almost every row, and in the reason the words would read as a part of the reason.

## How we would know it was wrong

A command that asks for --help fits recorded sales as well, in one shell line, and is older than the fit that the report names as the first. No run in the ledger is of that kind today, and by event 4116 nobody starts one before T2.4's first fit. Or a reader takes the in-sample sentence for one on the held-out verdict.
