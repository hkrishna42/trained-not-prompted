# D-0145: Who checks that a DATA row's file pointer names a registered file: the registered parameter-file check, not the simulator loader

- Date: 2026-12-24T02:29:35Z
- Actor: lead
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.2 r2 major: test_params treats a DATA row's registered data file as any non-empty string, and its fixture data/derived/FIXTURE.parquet is not registered, so nothing ties a DATA row to a registered file. The simulator loader runs inside every episode and has no access to the ledger. The parameter file is checked by scripts/check_param_file.py under ./h run exec, which already reads the ledger's refs and decisions.

## Options considered

(a) the loader checks registration against the ledger. (b) the registered parameter-file check verifies that every DATA row's file pointer is a file registered in the ledger and unchanged (C5), and the loader checks only format. (c) leave it to C5 alone.

## Decision

(b): scripts/check_param_file.py fails any DATA row whose file is not registered and unchanged in the ledger, added by calibration-analyst in T2.4 when DATA rows first get files, and the loader checks format only

## Why

Registration is provenance, which belongs to the harness and to registered checks, not to the simulator's inner loop. The loader tests stay hermetic with a fixture path. C5 alone checks registered files but not that the parameter file points at them.

## How we would know it was wrong

An official run loads a parameter file whose DATA rows point at a file the ledger does not hold, or T2.4 closes without that check in check_param_file.py.
