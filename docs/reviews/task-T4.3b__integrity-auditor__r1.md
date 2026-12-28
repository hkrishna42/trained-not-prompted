<!-- task:T4.3b | reviewer: integrity-auditor | verdict: revise | 2026-12-28T16:00:25Z | S-0445 -->
## Evidence checked

**Files, at main d2eda2d9; the four reviewed files are unchanged since 55f9ded1.** The package, `./h task show T4.3b`, `experiments/llm_cost_rule.py`, its tests, `docs/review_responses/T4.3b-expected.md`, `configs/llm/cost_planning.json`, `docs/ops/model_choice.md`, protocol 7.5, 8.10, 9.1 to 9.8, 10.4 and 10.5, and D-0005, D-0015, D-0226, D-0227, D-0307, D-0473 to D-0476, D-0478.

**Order of work (git log).** Expected answers cd56a059 (10:09:58), red tests 7ea61435 (10:11:06), code 82c16c84 (10:12:41), all -05:00. The claimed order holds.

**Runs.**
- The sha256 of result.json, llm_calls.jsonl and stdout.log of R-20261228-154019-55fb38 equal those on record, and the config hash equals the file on main.
- result.json and stdout.log of R-20261228-154929-1e2c3f (main) equal that run's, by `cmp`.
- R-20261228-154918-4c308b shows 88 passed. I ran the 88 tests again in a scratch copy of HEAD: 88 passed.
- I planted 8 faults of my own there (guard count, `<` for `<=`, 30 iterations, 44 tries, two cut steps, the 90%, rounding). All 8 were caught.
- The token counts the page takes from R-20261225-063859-c15ee8, R-20261224-074232-38a62f and R-20261224-203857-992c56 are in those runs.

**Arithmetic.** I wrote a second calculation from the protocol's text, without the program. All 51 projections at all 7 steps agree, and so do the ten rows of the page's table and the prose amounts 321, 425, 451, 583, 740, 791 and 935. Amounts below marked "my check" come from that scratch script. They are not results of a registered run.

**Sources on the network, read 28 December 2026, 15:55 to 15:59 UTC, without a key.**
- OpenRouter's models, endpoints, endpoints/zdr and providers lists confirm: the seven dated IDs, their prices, points and `temperature` column; 39 and 22 endpoints without retention; 9, 14 and 5 for the older versions; Ornn as the cheapest host under the page's rule for both models; thinking at the highest setting by default, mandatory for GLM-5.4; US as the listed country of Ornn, Morph, Modal and Baseten.
- OpenRouter's documentation confirms: the request flag lets Safety Retention hosts through, Google's 90 days, the 5.5% fee, the 1.25 surcharge, and what OpenRouter stores.
- Google's, OpenAI's and Anthropic's pages confirm: at least 45 days, at least 6 months, not before 21 December 2027, 30-day retention for Opus 5.6, and the redirect of `gemini-4-argon` on 15 December.
- The makers' own pages call Kimi K3.1 Pro, GLM-5.4, MiniMax M4 and Grok 4.7 their flagships. Weights of the two proposed models are on Hugging Face, not gated.
- Also read: ornn.com's terms and privacy policy, OpenRouter's terms, its announcement of 21 December on Verified ZDR.

**Harness.** `./h check`: no FAIL. API budget 0 USD spent.

**Refused.** The guard refused one inline script of mine that read `harness/ledger/`. I did not repeat it by another route, so I have not traced event 3506 (Hari's yes in chat). `./h brief` lists Q-039 as waiting on Hari, as the page says.

## Findings

- [blocking] **The page does not tell Hari what the proposed host's own terms say, and he is asked to approve sending real list prices there.** The whole money case rests on Ornn, for both models. The page lists Ornn under "Hosts that keep no prompts" on OpenRouter's word and says "I know Ornn only from OpenRouter's list". That list, a source of the page, links Ornn's terms and privacy policy. They say:
  - Terms, section 6: "Company Data" includes "outputs, metadata, API responses". None of it may be used for "external publication" or "benchmarking" without a signed written agreement. Section 3 (6) and (7) restrict recording API responses and using output to benchmark a competing product.
  - Terms, section 4: Ornn may "store" and "otherwise use" what we send as needed to "provide, maintain, secure, improve, and support" its services.
  - Privacy policy: "prompts" are among what is collected, kept "as long as reasonably necessary". I found no statement of zero retention in either text.
  - OpenRouter's terms, section 5: the user agrees to comply with each model's terms and is "solely responsible" for reviewing them.

  On the other side, OpenRouter writes that its ZDR providers give it contractual commitments, and lists Ornn as "Zero retention". I do not know which text governs calls through OpenRouter, or whether these general terms are meant for inference. That is the point: the acceptance asks for data retention and for what speaks against the proposal, and this bears on publishing the paper's results as well as on the prices. To lift this: the page states these clauses with their source and day, and says what is unresolved and how it would be settled before any call.

- [major] **"At 1,000 tokens a day, an answer without thinking" is wrong, and it makes the 3,000 case look roomier than it is.** The files do have the answer's size: 903 tokens a day by our counter (R-20261224-074232-38a62f), 1,024 by Qwen's (R-20261224-203857-992c56). `scripts/text_tokens.py` builds that reply from prices and orders only, without notes. Protocol 9.3 allows up to 2,000 tokens of notes in every reply. An answer with full notes and no thinking is therefore about 2,900 tokens, which leaves about 100 of the headline's 3,000 for thinking. GLM-5.4 cannot be told not to think. So "Output is assumed, because no file of ours has it" is not right either, 321 USD is not the price of an answer without thinking, and the sentence that 425 USD keeps H3 confirmatory needs this beside it. By my check the proposal at Ornn holds 12 pairs up to about 6,350 output tokens a day. That limit would help Hari more than the 3,000 case alone.

- [major] **The page says nothing of reading R4, and says something that hides it.** Against-point 3 ends: "T4.3 chooses the setting before it measures." Protocol 9.5 lets attempts 1 to 8 change the reasoning setting and the output limit afterwards, and the projection is made once. By my check, if 3,000 tokens are measured and a kept attempt then writes 6,000, the work planned at step 3 costs about 590 USD against the limit of 540. At 10,000 it costs about 729, above the cap, and 10.5 stops the campaign with test episodes missing. To the package's question 1: no sentence on this is on the page, so the question of whether one is enough does not arise yet. Someone has to say in writing what bounds this cost.

- [major] **The page leaves out that MiniMax calls M4 open-weight, which weakens its case for GLM-5.4 as model B.** It says "no public weights that I found". True today: MiniMaxAI has no M4 on Hugging Face. But `platform.minimax.io/docs/guides/models-intro`, a source the page names, calls M4 an "open-weight flagship", and OpenRouter's description does too. Press reports of the launch say the weights are promised, without a date. M4 has more points than GLM-5.4 (43 against 37), and the pair Kimi with M4 is cheaper in the page's own table (394 against 425). Public weights and the number of hosts are what is left for GLM-5.4. The page never sets the two side by side and says why B is not M4.

- [minor] The page does not mention Verified ZDR, OpenRouter's audited tier of 21 December. The announcement names Modal as the first audited provider. I could not tell whether Ornn is in it. It bears on the choice between the 425 and the 935 USD host.
- [minor] The 5.5% fee is named as left out, but not what it does. If the 600 USD must contain it, they buy about 568 USD of credits. Then 6 pairs at 10,000 tokens (583) and 12 pairs with Grok 4.7 (588) no longer fit. Say whether the cap holds the fee.
- [minor] The input parts add up to more than 25,000 at their upper end: (1,738 + 21,914) x 1.09 is 25,780 before up to 2,000 tokens of notes. By my check 27,780 tokens give 455 USD in place of 425.
- [minor] "9,366 of the 15,486 simulated days" counts six reflection calls as days. The days are 9,360 of 15,480.
- [minor] "The two with the most points among those with suitable hosts" holds only because the rule asks for `temperature`. Claude Sonnet 5.6 (59), Claude Opus 5.5 (55) and GPT-6.1 Terra (47) have hosts without retention and do not take it there. Gemini 4 Neon (59) is not on the page, while the weaker Gemini Helium is.
- [minor] "OpenRouter documents the dated IDs as permanent" is about the name: "Permanent slug for the model that never changes". It does not promise that a host serves the same weights, and our client compares reported names only.
- [minor] The lists behind the counts, points and prices were not kept. They change by the day, so a later reader cannot check the page.
- [minor] `docs/review_responses/T2.9c-supplement.md` (U5), which the acceptance and the expected answers cite, is not on main. It is on an unmerged branch (0b88ce1f).
- [minor] The program accepts the same model twice in one choice.
- [minor] C13 had stopped at "made up" in a docstring, and the sentence was reworded to "constructed". The commit and the package say so openly and the meaning is kept. The usual route for a false alarm is a waiver with its reason.

**On the package's question 5, does the text lean?** I found no leaning towards Anthropic. The page discloses the author's model twice, and no Claude model is proposed. The leaning I found is towards the page's own proposal: the three omissions above (Ornn's terms, R4, M4's weights) all favour it.

**On the brief.** It hinted at no verdict. The package named its weaknesses.

## Questions

1. Which terms govern our calls to Ornn through OpenRouter, and do they allow us to log the outputs, publish scores made from them, and release what we plan to release? What is the source?
2. Would the proposal stand if Ornn is ruled out? The page's next host for Kimi is Morph, with GLM-5.4 still at Ornn. What does the pair cost with no part at Ornn, short of the makers' prices?
3. How many output tokens a day remain for thinking in the 3,000 case, once the answer and the notes are counted?
4. What bounds the cost if a kept prompt attempt raises the reasoning setting or the output limit after T4.3's projection?
5. Why is GLM-5.4 model B and not MiniMax M4, given its points, its price and the maker's statement on weights?
6. Do the 600 USD contain OpenRouter's fee?

## Verdict

revise. The program does what protocol 9.6 says: every count is at its place in the text, the hand cases hold, a second calculation agrees everywhere, and the tests catch planted faults. Part 1 of the acceptance is met. The page's prices, counts, points, dates and retirement rules are what their sources say. It is not yet complete where it matters most to the reader: it asks Hari to choose a pair that the money carries only at one small host, and to let real list prices go there, without telling him what that host's own terms say on storing inputs and publishing outputs. It also mislabels the low output case, hides that the thinking setting can still change after the projection, and omits the maker's statement that weighs against its choice of model B. I found no fabrication. My verdict changes to pass when the blocking point is on the page with its sources and the three major points are corrected or answered with evidence.
