<!-- task:T2.6d | reviewer: prof-rl | verdict: pass | 2026-12-27T23:06:12Z | S-0445 -->
## Evidence checked

Round 2. I reviewed the changed blocks, V6 as a whole, and V18 to V20, which I did not rule on. V1 to V17 outside my round 1 part I read only where they changed.

**My statement on looking ahead.** I opened no M5 sales or price value and looked up no published M5 figure. I worked out no world key, no hash of a world ID, no random number from a key, and not which worlds a format of the ID would pick. I read no score of an arm on a world of the study. In the ledger notes on V18 to V20 I saw the red team's figures on made-up stores.

**Read.**
- `docs/review_packages/T2.6d.md`, section "Round 2"; `docs/review_responses/T2.6d-round1.md` in full; my own round 1 report.
- `docs/review_responses/T2.6c-amendment-draft.md` (0b30d72): V6, V18 to V20, "Points that need no text", the headers and registers, "What is mine", "If an item is refused", "The merge".
- The two amended pairs against each other (`t26c-amended-1` and `t26c-amended-2`), both documents, line by line. Protocol 4.1 (the three controls) and 4.8 in place in the new pair.
- D-0309; `docs/review_responses/T2.9a-words.md`, V18 to V20 and X1 to X3; events 2930, 2938 and 2940 (the other prof-rl).
- Code: a search for `SeedSequence` and for world keys in `src`, `experiments` and `analysis`, tests left out.

**Ran.** `./h check`: no line other than PASS. `git diff --stat prereg-v1 HEAD` on both frozen documents: no difference. `./h run list --kind official`: no run listed. I opened no other reviewer's round 2 report; one, prof-or's, was on file by name when I looked.

**The amended pair changed while I read it.** My first comparison showed `D-[V18]` in it. A few minutes later both files, written at 23:04:54 UTC, held `D-0309` in those places and no `D-[V18]`. That is the filling-in that "The merge", point 2, announces. The sha256 values in the package and in the answers to round 1 were therefore made for the earlier files. I could not recompute them (the guard refuses it), and I did not run the block script.

**My round 1 findings.**

| Finding | Settled? |
|---|---|
| 1, major: files called "open" | Yes. V6.10 stands at my place in 4.8, V6.11 gives the arms' authors what they need, and V6.2 has the audit look for it. One gap in my own words is minor 1 below |
| 2, major: the shocks | Yes. V6.1 in both wordings and V6.2 name the key, the draw and the shocks |
| 3, minor: which record holds the level | Yes, V7.1 |
| 4, minor: S8's row count | Yes, V4.14. It counts `ppo` ten times and leaves `oracle-list` out, as 7.5 does |
| 5, minor: two task texts | Yes, by the lead's record (events 2924 and 2925, which I did not open) |

**The question put to me: can the audit do what V6.10, V6.11 and V18.2 ask?** Yes, within limits that the text states or that follow from it.
- **V6.10 with V6.2.** The paths are known: the `open-worlds` freeze names the open worlds, the open record and the authors' file, and T2.4's run record names its parameter files. An author's ordinary training and scoring commands also carry train and dev paths, so a search gives many lawful hits, and the auditor has to read them.
- **V6.11.** The file can be made without a fitted value: the list of fixed inputs comes from env_spec's rules, the event names from the calendar, and the levels from 8.1 and the extension decision. `ppo-ref`'s author gets its levels there too.
- **V18.2.** The list can be empty, as 4.1 asks. Today the only use of `SeedSequence` that my search found is in `src/storegym/env.py`, which is no arm's file. The search for the test worlds' keys has to be a program that prints only names and whether two things match, which V6.1 allows. It finds a key that is written out. It does not find one that is disguised, and nobody should claim that it does.

**V18 for the arms.**
- It closes the route for code inside an episode. The key itself still has only 48 bits, so somebody could try all keys without knowing `r`. At the red team's speed (38,820 keys in 3.8 seconds, event 2922) that is my own arithmetic of roughly 900 years on their machine. The words file names the remaining limit, a person with many graphics cards.
- A key of a train or dev world, which programs may load, does not lead back to `r`, which has 256 bits.
- Rules that pick worlds by hash order, the seeds, S8's and the shifted worlds' shared shocks, `C` and `ppo-ref`'s levels do not change.

**V19 and V20.** Neither gives an arm information or changes a tuning budget. I have nothing against them in my field, and leave the numbers to prof-stats and prof-or.

## Findings

No blocking and no major finding.

- [minor] **1. V6.10 lets an author's program load a world, and does not say that it may not show what it loaded.** The words are mine from round 1. A few lines of the author's own code that load a train world and print its elasticities open no file by hand, and V6.2 looks for "every opening". The first half of the sentence before it, "no world's true parameter values", already forbids it, so the rule holds. Only the audit could be read too narrowly.
  - *Words,* protocol 4.8, V6.10: after "as env_spec 14.7 allows" add ", but show the author no true parameter and no key of one".
  - *Words,* protocol 4.1, V6.2: "every opening by that arm's author of a file that 4.8 keeps closed" gains ", or command of that author's that shows what such a file holds".
  - *Direction:* against us, as V6.10.
- [minor] **2. The sha256 of the amended pair.** Before the text goes to Hari, the lead should record the values of the pair as it now stands, with `D-0309` filled in, and say that nothing else differs from the pair that the package names.

The brief hints at no verdict. It points to the evidence and says where the author departed from the lead's joins. I agree with both departures: the secret part exists before T2.4 reads M5, so the search has to start there, and official runs do work out the shocks.

## Questions

1. Is minor 1 taken? If so, a ledger note with the two changed blocks is enough for me, and I need no third round. If the lead prefers to leave the text as it is, my verdict stands, because 4.8's own sentence forbids the case.
2. Does V6.10 need Hari's approval? That is the integrity-auditor's to say. From my side: it relaxes nothing and binds our own arms' authors most.

## Verdict

pass. Both of my major findings are closed in the words I asked for, and the three minor ones are settled. V18 closes a route by which code could have known every later shock, and it moves no seed, budget, pairing or choice of world. The audit can do what V6.10, V6.11 and V18.2 ask, if nobody claims that it finds a disguised key. What is left is one clarification of my own wording and one record of hashes, and neither changes what the text requires. This verdict covers the text only. T2.6c's code has to be held against it at its own review.
