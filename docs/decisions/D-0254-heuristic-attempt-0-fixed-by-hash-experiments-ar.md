# D-0254: heuristic attempt 0 fixed by hash: experiments/arms/heuristic.py sha256 79144994711c2ba9e7e0738b9287cffcca471ea64de80f5eb8c4bdb63d1db24f

- Date: 2026-12-25T00:59:37Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.2 fixes attempt 0 by the SHA-256 of its committed file, recorded in a decision before the arm's first dev-world run that writes a score (for heuristic, the pilot T3.3a). The file is committed at 5f18a9f on branch worktree-agent-a6d9a4c787b7284b6. No dev, train, test or shift world has been played by this arm: none exists yet.

## Options considered

Record the arm's own file only, or also the file under experiments/ it imports; or copy that code into the arm's file so that one hash covers everything.

## Decision

Attempt 0 is experiments/arms/heuristic.py with sha256 79144994711c2ba9e7e0738b9287cffcca471ea64de80f5eb8c4bdb63d1db24f, holding theta = protocol 4.10's last column: dz (0, 0, 0), m_cap 1, m_Q 1, K = 2 with D = (2, 1), m_psi 1, m_O and D_O off, b 0, weekday on, w = H. It imports critical_ratio, the normal quantile, the list index and the 7-day minimum from experiments/arms/basestock.py, whose sha256 is 2e6a908102b033418a8099ae776e9dbf86cf02a797858ec774f1fc003db49b1c. A tuning attempt changes neither basestock.py nor the formulas in heuristic.py, only THETA. The freeze arm:heuristic (T3.6) names both files.

## Why

The protocol's hash is of the arm's one editable file. The critical ratio and the normal quantile are part of what H* does, so a change to basestock.py would change attempt 0 without changing the arm's hash; the second hash closes that.

## How we would know it was wrong

shasum -a 256 of either file on main differs from the value above when the pilot starts: then attempt 0 has changed and its hash must be recorded again, by a decision that supersedes this one, before any dev run.
