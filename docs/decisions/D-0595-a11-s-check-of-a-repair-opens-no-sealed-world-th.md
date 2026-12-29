# D-0595: A11's check of a repair opens no sealed world: the retry's own stop, the test on a train world, and episodes on dev worlds played from file

- Date: 2026-12-29T17:17:42Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The words of the second looks had the integrity-auditor play the days on file of official runs with the repaired code. env_spec 14.7 and protocol 4.1 serve test, shift and variant worlds to official runs only, and by 7.1 every official run in the ledger is an attempt. The lead has ruled for the way that opens nothing, with the integrity-auditor's proof on dev worlds (event 5288) beside it. I looked for a sentence of the frozen text against that on dev worlds and found none: 4.1 and 14.7 seal test, shift and variant worlds alone, and 4.2 counts registered tune runs as attempts.

## Options considered

(a) in a clean clone as 10.8 has it; (b) nothing sealed is opened; (c) an exception to the seal. For the runs on dev worlds: (d) kind tune, which plays from file today; (e) kind dev

## Decision

(b), (e). The retry stops at the first prompt whose hash differs, before any new call. For the other runs that the decision names a test on a train world shows it, as in stop 10. Episodes of the arm on dev worlds whose calls or days are on file are played from file under the repaired code to their last day, with no new call, and every prompt hash and every record comes out the same, but for the run's ID, cost_usd and the entries on days and calls from file. The runner plays from file only in official and tune runs today (D-0560) and has to learn it for this.

## Why

Every opening of a sealed world is a chance to see a score. A tune run would count as an attempt (4.2). The price is that a run that ended ok is shown less than playing it again would show, and the text says so.

## How we would know it was wrong

a repair passes all three and a later look at an official run shows that it had changed a day that was played
