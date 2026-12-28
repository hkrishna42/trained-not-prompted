# D-0333: The study's worlds lie in worlds/ at the top of the repository, not under configs/

- Date: 2026-12-28T02:30:51Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

No document names the folder that T2.6 writes. My review package for T2.6c said that the worlds have to lie under configs/worlds/. That had no basis, and the integrity-auditor asked who decided it (first review of T2.6c, seventh finding). ./h scan and check C13 read every line of every JSON file under src, experiments, analysis, scripts, configs and paper, and print the first 140 characters of a line that matches a rule. A sealed world is one line, and those characters hold its key. No rule matches today, but one new rule or one event name would print a test key into a log.

## Options considered

(a) worlds/ at the top of the repository, as sim-engineer proposed in the interface (T2.6c-gaps.md, 2.2). (b) configs/worlds/, with an exemption in the harness policy, which only Hari can change. (c) A folder outside the repository. The harness freezes and hashes paths inside it only, so the seal on the test worlds would have nothing to hold.

## Decision

(a) worlds/, with open/ and sealed/ below it and a .gitignore of its own that lets only itself and index.json through. The generator needs no change, because the folder is an argument of its command. Once the worlds exist, nobody searches the whole repository with grep -r; git grep and rg skip what git ignores.

## Why

It keeps the sealed worlds out of the reach of the scan without a change to the harness. It also spares every fresh check from reading about 110 MB, the author's estimate for the full set.

## How we would know it was wrong

A line of a sealed world, or a test world's key, shows up in a log, a check or an agent's output.
