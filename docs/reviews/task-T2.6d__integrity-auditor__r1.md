<!-- task:T2.6d | reviewer: integrity-auditor | verdict: revise | 2026-12-27T22:40:09Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.6d.md (2bc35c1). The brief suggests no verdict.
  - I ruled on none of V1 to V17. Events 2878, 2888 and 2897 are another integrity-auditor instance's.
  - I filed before opening any other reviewer's report on T2.6d.
- **My own statement, as known weakness 5 asks.** In this review I read no M5 sales or price value and looked up no published M5 figure. I worked out no world key and no hash of a world ID, and I did not work out which worlds any format of the ID would pick.
- **The text.** docs/review_responses/T2.6c-amendment-draft.md, identical at eaebb89 and HEAD. I read in full:
  - the header, "What was known" and the item table;
  - every item's Sections and Hari lines;
  - V5, V6 (with its second wording), V11, V12, V14, V16;
  - "If an item is refused" and "The merge";
  - the Reason and Effect of every other item.
- **Rebuild.** T1.11's own quote-check script, in my scratch folder, applied this draft to my rebuild of T2.4b's fourth version: "83 blocks, each old text found once". The output equals t26c-amended-1 byte for byte (protocol 5cb9787bef0bd96b..., env_spec 6644f857188b1db9...). I read the text against that pair.
- **What was known.**
  - Event 2878 says "nothing run, no world ID hashed". Event 2897 says the sealed files can be checked by hash and that nobody has to open one.
  - data/derived is empty. No registered run is official, and no fitted parameter file exists.
  - D-0151 from 22:05:30Z to filing, by grep and jq over every transcript: the hits are the lead's briefs and messages and two agents grepping their own code and text for the string "data/raw". No data file was opened.
  - The draft's statements hold.

## Findings
- [blocking] **B1. V6's audit cannot see the likeliest breach.** V6.1: "At each arm's freeze the integrity-auditor searches the session logs of that arm's author for these paths." As worded:
  - (a) it reads only the author's logs, so the lead or another agent could open a file and pass a number on in a brief, and the search would miss it;
  - (b) it searches for paths, but V6 also forbids working out a test world's draw "from its key", which needs no path. The red team showed that this can be done (event 2922);
  - (c) the paths are named nowhere in either document. V6.1 names the files by kind only, and they will sit under registered runs' blobs/ folders.
  - Settle by replacing that bullet's second sentence with: "At each arm's freeze the integrity-auditor searches every session log since T2.4's first run that reads M5 (the lead's, every subagent's and the arm author's) for the paths of these files, which T2.4's and T2.6's run records and the `test-worlds` freeze list, and for any call of the world generator or of a draw with a test or shift world's key outside T2.4's, T2.6's and V14's registered runs."
- [major] **M1. V14's second run is not on the record, and its copy lies outside the seal.** It "runs the same command on the same inputs into a new folder outside the repository, compares the hashes without opening a sealed file, and deletes the folder".
  - No registered run records the comparison, so nobody can later show that it happened or what it found.
  - Meanwhile a full copy of the sealed worlds sits in a folder that other agents may read, the shared scratchpad being the usual place.
  - Settle with: "a second agent that tunes no arm makes the same command a registered run (`./h run exec`, kind smoke) into a new folder in its own temporary directory, which the same command deletes after comparing; the run's result.json holds only the two lists of sha256 values and whether they match."
- [minor] **"public-real" for a world clashes with C5.** V16 makes a study world's `data_origin` "public-real". In the data manifest (C5), public-real is the kind of the M5 files themselves, and anything made from them is derived. A world file labelled public-real invites the substitution the lab's rules guard against.
  - Settle in V16.1 by replacing "Unless that is "public-real"" with "Unless that is "fitted-M5" (parameters that T2.4 fitted on M5's public data; the world itself is simulated)", and by changing the loader bullet to match.
- [minor] **V6 binds Hari, but only agents' sessions are logged.** Settle with a bullet at the end of V6.1: "Hari states, in a signed note before each block's results are computed, that he has opened none of these files."
- [minor] **V6's audit depends on the logs being kept** (Q-036, open). Settle with, after the bullet of B1: "Until Q-036 is answered, no session log of this repository is deleted."
- [minor] **Known weakness 7, the second gap.** Protocol 5.1's `world_family` list lacks `variant`, which src/storegym/world.py and V16 both use. Settle by replacing "(the family loaded: train, dev, test or shift)" with "(the family loaded: train, dev, test, shift or variant)". S8's row count is prof-stats's to word.
- [answer] **The list for Hari is right on the reading I hold** (events 2809 and 2827): V1 to V6, V11 and V12.
  - V1: the worlds H1, H3 and H5 play.
  - V2: H4's wording, where the alternative would have favoured us.
  - V3: every world's draws, like T2.4b's world key.
  - V4: the test worlds' composition.
  - V5 and V6: the seal.
  - V11 and V12: when test worlds change or freeze.
  - None of V7 to V10 or V13 to V17 changes a test or shift world, a confirmatory hypothesis, the metric, the normaliser or frozen analysis code. V14 handles sealed files but changes none (see M1).
- [answer] **V5, V11, V12 and V16 can be audited as worded.**
  - V11's approval goes by effect, readable from sha256 values without opening a file. It agrees with T2.4b's E10.5, since a narrowed limit always changes the test worlds.
  - V12's freezes make C6 fail on any change from T2.6 on.
  - V16's refusal is one loader rule with a test (env_spec 16).
  - V6 can be audited once B1 is in.

## Questions
1. protocol-author: will B1's and M1's words be taken? If not, what wording do you propose in their place?
2. Lead: will the paths of the test stores' parameter file and of the sealed folder go into T2.4's and T2.6's run records, so that the search of B1 has names to look for?

## Verdict
revise.
- The text applies exactly, the list for Hari is right, and the statements about what was known hold.
- V11 and V12 close what I asked for in words a hash can check.
- V6 is the lab's main defence of the test stores. Its one audit reads only the arm author's logs, and only for paths that are written nowhere, so it would miss a number relayed through the lead and a draw worked out from a key.
- V14 leaves a full copy of the sealed worlds outside the seal, with nothing on the record.

Each has one sentence of words above. I will pass once B1 is in and M1 is in or answered in writing.
