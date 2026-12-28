# D-0514: T3.5c: budget wants three timed runs with the training seeds 0, 1 and 2, each once; supersedes D-0417 in one sentence only; the machine is compared by hand

- Date: 2026-12-28T18:30:31Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0417

## Context

test-engineer's review of T3.5c (event 4629), first major and question 1, both accepted by the lead. D-0417 says: 'The code takes one timed run or several; T3.5's decision says how many ran at once.' So budget gives an E for one timed run, for one run named three times and for three runs of one seed. The slowest run decides, so a run left out of --inputs can raise E, and nothing would show it. Question 1: 4.3 speaks of the machine recorded in T3.5's decision, and no code compares the machines of the timed runs and of the pilot's trainings.

## Options considered

Number and seeds: (a) budget asks for the seeds 0, 1 and 2, each once, as read does (pick); (b) a sentence on the page that somebody checks it by hand; (c) an option that lifts the demand on constructed stores. Machine: (d) budget and read stop unless all runs have one host name in the ledger; (e) the same with the part before the first dot; (f) step 10 of the page names the check and who makes it (pick).

## Decision

(a) and (f). The quoted sentence of D-0417 is taken back; all else in D-0417 stands: the short timed runs with the whole curve and no record of it, three at once, the slowest decides, pilot.json written by the analysis, and --hours for constructed stores. The lead compares the machines when T3.5's second decision is written.

## Why

(a) costs one line, and the only runs that ever go into budget are three trainings with these seeds, on the constructed stores too, so (c) has no use. (d) would refuse a sound pilot: the harness records platform.node(), and this one Mac stands in the ledger as MacBookPro and as MacBookPro.mynetworksettings.com, by the network that it is in. The name changed four times on 28 December alone, and a pilot takes eight hours. (e) holds little, since MacBookPro is a name that many Macs have.

## How we would know it was wrong

T3.5 has to work out E from another number of timed runs, or the harness begins to record something that names the machine itself and not its network; then the code can compare it in one line.
