<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-23T05:21:59Z | S-0001 -->
## Evidence checked
- Round-3 package docs/review_packages/G1.md, "Round 3" section, at b0615fe (HEAD b753c3c adds only the dispatch handover). D-0094, read in full. Protocol header, lines 14-28.
- Documents: SHA-256 of the working files is f91bd58e...00ed4 (protocol) and e3cf35c2...6100 (spec), equal to `git show 2d8b7f2:docs/RESEARCH_PROTOCOL.md` and `git show 9d48d23:docs/env_spec.md`, and to the package.
  - `git diff 2d8b7f2 HEAD -- docs/RESEARCH_PROTOCOL.md`: 0 lines.
  - `git diff 9d48d23 HEAD -- docs/env_spec.md`: 0 lines.
  - `git diff 9d48d23 2d8b7f2 -- docs/env_spec.md`: 0 lines.
  - So every commit from 2d8b7f2 onward carries both final documents.
- `./h check --deep`: 15/15 PASS (510 events, chain intact, signed; 97 decisions; 40 reviews; 4 runs; 0 data; 0 freezes; 0 claims). `./h scan --all`: no output, exit 0. `./h freeze verify`: exit 0. `./h run list`: the same 4 smoke runs, with no run of any kind since G0.
- Q-018 control: the last hari event is still seq 139, so there are zero since G0 (seq 172). Transcript scan since round 2: the only `actor hari` matches are the example inside D-0094's decision text (seq at 05:02:42Z), a lead handover's text, and my round-2 report. No hari command was executed.
- `./h gate status G1`: T0.7, T0.8 and T0.9 still todo.
- Round-2 items:
  - §13.1 wording: the "before any estimate existed" text is gone; line 2232 reads "before T2.4's first run that reads M5 sales (env_spec 5.2 step 0)".
  - Spec header lines 19-23 now read "D-0083, since superseded by D-0093" and "frozen with the protocol version at the commit Hari signs at G1 (D-0094)".
- Citations: the author-year citations in the protocol and spec are at protocol lines 148-149 and 930. Li 2009, Feng 2020 and Bernstein 2016 are labelled as read from abstracts; Fadda 2024 as read in full.
- Broekmeulen and van Donselaar 2009 (protocol line 930; related_work line 163; D-0096):
  - The related-work row says "Not read ... I have not checked that attribution".
  - My own attempt: a web search found no open copy. The EconBiz record served a bot check, which I did not get past. OpenAlex (doi:10.1016/j.cor.2009.01.017) confirms the title, authors and year but has no abstract.

## Findings
- [blocking] **B1 (round 1), still open.** T0.7, T0.8 and T0.9 are todo. Hari has made no ledger events since seq 139, so T0.8's SSH-key signature, Q-011 and T0.9 are all outstanding. This waits on Hari alone. Nobody has routed around it.
- [blocking] **B4 (new): the frozen text credits a rule to a paper nobody has read.**
  - Protocol §4.10, line 930, says W_i "is the estimated-withdrawal ordering rule (Broekmeulen and van Donselaar 2009, whose bibliographic record prof-or verified in G1 r1; not yet in related_work ...)".
  - Only the title and record were checked. The related-work row says the attribution is unchecked, and I could not verify it either.
  - This is a content attribution from a source no one has read, in a document about to be frozen. The lab's rule is to fetch and verify, or leave it out. "Not yet in related_work" is also stale now.
  - The formula itself is fully specified, so nothing in the method depends on the attribution. The fix is a few words: either drop the attribution, or label it as other unverified sources are labelled ("attributed to Broekmeulen and van Donselaar 2009; bibliographic record only, content not read"). Alternatively, someone with access reads the paper, and literature-scout records it as verified.
  - Any such edit must land before the final passes (D-0080).
- [major] **B2 (round 1): closed.** D-0094 names three carriers: Hari's signed note immediately before `gate pass G1`, T1.9's evidence, and tag prereg-v1. The protocol header (lines 17-27) now says that the harness's gate and freeze events do not carry the hash. That is accurate.
  - At the freeze I will check: the three hashes agree; `git diff <signed> prereg-v1` is empty for both documents; both documents' SHA-256 equal f91bd58e...00ed4 and e3cf35c2...6100, or whatever the final passed commit carries; and, in a scratch clone at the signed commit, the freeze event's tree hash recomputes.
  - D-0094 does not put the documents' SHA-256 in Hari's note, as I suggested. The commit hash pins them, so I accept that.
- [major] **M2 (round 1): open, waiting on Hari.** No hari event exists that accepts D-0079 (superseding D-0071) or D-0072.
- [major] **M3 (round 2): answered.** The three wording items and the spec header fixes are in the committed documents. The package names the pair under review, and nothing has changed since. B4's edit (and anything else round 3 requires) must again land before the final passes. The final round's package must name the single commit the board passes, the one Hari signs.
- [minor] As the package discloses, three lines still cite D-0096 where D-0097 supersedes it while keeping its content (spec line 525; protocol lines 977 and 2696). The content is accurate, so this is at the authors' discretion.
- [minor] Carried from round 2, not taken: D-0079's "base-stock ... 58" quotes only the Echelon row of gym-invmgmt Table 4. Also related_work lines 749-751 still lack the abstract-only label for cohen2021simplerule and bijvank2014orderupto. Neither is in the frozen pair.

## Questions
1. Hari (B1, M2): when will T0.8 land? Will your acceptance of D-0079 and D-0072, your answers to Q-011 and T0.9, the D-0094 note and `gate pass G1` all be made under the new signature?
2. Protocol-author or literature-scout (B4): will you drop the Broekmeulen attribution at protocol line 930 or label it as unread, or can the paper be read and recorded as verified before the final passes?

## Verdict
revise. Integrity remains clean: no hari events, runs, data or claims since G0, both checks pass, and the reviewed pair is byte-identical from 2d8b7f2 to HEAD. The freeze-record question (B2) is closed by D-0094 and an accurate header. Two things still block my pass. B1 waits on Hari: T0.8, T0.7 and T0.9. B4 is a one-line fix: the pre-registration credits a rule to a paper that no one has read. I will pass once B1 is closed, B4 is fixed in a commit that the final round names, and Hari's signed acceptance of D-0079 and D-0072 is on the ledger.
