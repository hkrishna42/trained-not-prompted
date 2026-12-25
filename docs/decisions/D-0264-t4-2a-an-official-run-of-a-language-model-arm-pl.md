# D-0264: T4.2a: an official run of a language-model arm plays one episode, so a finished official episode always sits in a run that can back a claim; D-0248's stops, limit and cap rule stand

- Date: 2026-12-25T02:24:58Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0248

## Context

integrity-auditor T4.2a r1, first major. D-0248 rule 1 and protocol 10.5 say a finished episode of a stopped run stands. The harness's run_is_citable refuses every run whose status is not ok, and every analysis with such a run among its inputs. A stop in the last episode of an official run would so have made every earlier one unusable, and the ways out (replay them, or drop them) would have been chosen with their scores on file.

## Options considered

(a) one episode per official run, enforced by the runner; (b) a harness change that lets the finished episodes of a failed run be cited; (c) exit 0 when a stop comes after a finished episode; (d) replay the finished episodes of a stopped run

## Decision

(a). The runner refuses, before any call, an official run of llm-A, llm-B or llm-C that does not name exactly one world and one seed. WHAT STANDS OF D-0248: the run stops at a served-model mismatch and on the first day past a tenth of the episode's days in transport fallbacks (18 of 180); no record is written for that episode; both rules read only the call's event and served names, never the profit; playing and not_started are on file before the episode starts; --cap-usd leaves 38 reserves beyond the expected cost, now of one episode. THE RULES FOR OFFICIAL RUNS. 1. A finished episode is one whose run the harness records as ok. It stands and is never replayed. 2. The episode of a run with infrastructure_failure, or lost with the machine, may be retried once under 10.4: the ledger note first, then a new run, same seed and campaign. 3. The episode of a run that ended in a budget stop falls under 10.5: if Hari raises the cap it is played from its first day in a new run, which is no 10.4 retry and uses none up. 4. An episode that no official run has started is a first attempt and needs no note; not_started is always empty in an official run. 5. An attempt, as D-0257 counts it, is an official run whose result.json names the episode under playing or whose episodes.jsonl holds its record. A run refused before any call has neither and is no attempt. 6. The list of episodes and their order are fixed in the run brief before the first one. What an episode scored is no reason to play, delay or drop another; one that is not played is reported as not run. 7. If the process or the harness is lost after the record is written and before the harness records the run's end, the run is not ok although it holds a record. That is 10.4's loss of the process: rule 2 applies, and 10.4 and 7.1 already say that the retry's result is used and the first score is listed beside it. For dev, tune and smoke runs, which can back no claim, D-0248's six rules stand as written.

## Why

(a) needs no change by Hari and no change to the protocol: 4.1 counts campaigns per arm, not runs. A stop then costs one episode at most, a killed process included, which (c) does not cover; (c) would also hide a stop behind an ok status. (b) would loosen the check for every arm. (d) is what 7.1 calls a second look, and a model does not repeat itself. The call log gains by it: one log per episode, so result.json's charged_usd, reported_usd and reserved_usd are that episode's, and D-0257's count is a count of runs. COST: one ./h run exec, two ledger events and one cap per episode, so T4.7 needs a launch list. NOT COVERED: other arms. A multi-episode official run of any arm that crashes loses its finished episodes in the same way (T3.7); the lead decides there. A mock run is exempt, because the harness never lets a mock run be official.

## How we would know it was wrong

an official run of a model arm names or records other than one episode; or a finished official episode turns out not to be citable for a reason other than rule 7; or T4.7's launch list proves unworkable at one run per episode
