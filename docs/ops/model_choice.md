# Which language models? A page for Hari

By llm-engineer, 28 December 2026 (T4.3b), third version, after two rounds with the integrity-auditor. You name the models and their
order (protocol 9.1). T4.3 then measures their real cost.

**Every cost below is a planning estimate and no result**: today's list prices times assumed token counts, from the mock run
`R-20261228-162153-245951`. No model was called, no key read, nothing paid.

**Who writes this.** The lab's agents run on a Claude model from Anthropic, and one of them wrote this page and the prompt.

**What changed.** The first version proposed Kimi K3.1 Pro and GLM-5.4 at a host called Ornn, whose own terms I had not read. They forbid
publishing outputs without a signed agreement, so that proposal is withdrawn. The first three sections are enough to decide.

## Proposal

- **Model A: MiniMax M4**, `minimax/minimax-m4-20261203`, at Modal
- **Model B: GLM-5.4** (Z.ai), `z-ai/glm-5.4-20261202`, at Wafer or Baseten
- **No third model.** With 600 USD the cost rule drops it again.

**600 USD carry this pair only if the models think little.** Both always think, and nobody has measured how much they would in our
store. An answer with full notes takes about 3,000 output tokens a day before any thinking.

| Output tokens a day, both models | GLM-5.4 at Wafer | GLM-5.4 at Baseten |
|---|---|---|
| 12 test pairs hold up to | 5,224, so about 2,200 for thinking | 4,496, so about 1,500 |
| the same, if the input is at its upper end (27,780 tokens a day, not 25,000) | 4,457, so about 1,400 | 3,703, so about 700 |
| 6 test pairs hold up to (H3 is then only descriptive) | 9,520 | 8,589 |
| above that | the rule stops and asks you | the same |

**For it.** Each is its maker's flagship today, which is your rule (D-0015). The terms of all three hosts let us record, score and
publish what the models write, as I read them. Without thinking, 12 pairs need 491 USD at Wafer or 524 at Baseten.

**Against it.**

1. **The money may not reach.** At 10,000 output tokens a day, 12 pairs need 836 USD and 6 pairs 618, and the rule stops. You would
   then choose between a higher cap, a cheaper model and fewer models.
2. **M4 hangs on one host.** Only Modal and Fireworks serve it without keeping prompts, and Fireworks' terms have a clause on
   benchmarking. MiniMax calls M4 open-weight, but I found no weights to download. If Modal drops M4 before its test runs are done,
   H1 counts as not supported (7.5), and H3, which rests on model A, is lost.
3. **They are not the strongest models there are.** The public ranking that OpenRouter shows gives M4 43 points and GLM-5.4 37; the
   flagships of Google, OpenAI and Anthropic have 55 to 65. A reviewer will ask about those.

**Why GLM-5.4 as B, and not Kimi K3.1 Pro?** Kimi has more points (43, like M4), public weights too, and can be told not to think.
With Kimi at Wafer 12 pairs need 469 USD. But Wafer is the only host with clear terms where that holds. At Prima Labs, the next
cheapest that is left, 12 pairs hold only up to 2,907 tokens. An answer with full notes is 2,903 by our own counter and 3,024 by
Qwen's, so nothing is left for thinking. Model A already hangs on one host, so I would not hang B on one as well. If points matter more
to you, write "A: MiniMax M4, B: Kimi K3.1 Pro".

## What you decide

1. **The names and their order**, in one line: "A: ..., B: ...". T4.3 picks the host, and its decision fixes the model's exact name and the
   host for the whole study. It also picks the thinking setting to start with, which tuning may change until T4.4 freezes it.
2. **Q-039 (3): may real list prices from the M5 data go to OpenRouter and to these hosts?** The record still has the question open. By
   OpenRouter's terms (6.6) you vouch that you hold the rights to what we send. With a no, the stores get scaled prices, and the rest
   of this page stands.
3. **Whether hosts may keep prompts to check for abuse.** The proposal needs no yes. Please set the OpenRouter account to "ZDR only"
   (zero data retention) as a second lock, because our request flag alone lets such hosts through.
4. **Only if you want the cheaper way: may somebody ask Ornn?** It would have to agree in writing. I have written to nobody.

## If tuning makes a model think longer

T4.3 works the cost out once. Prompt tuning may later raise the thinking setting or the output limit (9.5), and then a day costs more
than T4.3 measured. **So a longer thinking time chosen in tuning can cost test pairs, and at 6 pairs H3 its confirmatory status.**
prof-rl has proposed a rule for this (event 4419). **Both points of it wait for your signature, the same one as the rest of T2.9c's page:**

- The models are tuned in rounds: one attempt for each, then the next. Before each round the sum is made again as a warning. You are
  told if fewer pairs would fit, so before it happens. If not even 6 pairs would fit, nothing more is spent until you decide. If you do
  not raise the cap, every model gets the same smaller number of attempts.
- After the last model arm is frozen, and before the first official run of any arm on the test stores (`tier1-v1`), the sum is made a
  second time with each frozen version's own
  measured cost. It can cut the transfer set, then go to 12 pairs, to 6, or stop. It reads no score.

Until it is signed, only the budget stop of 10.5 stands, and that would leave test episodes missing.

## The money, at 3,000 output tokens a day: an answer with full notes and no thinking

| Models, A first | Hosts | 600 USD pay for | USD needed for 6 pairs | for 12 pairs | for the full plan | 12 pairs hold up to, tokens a day | 6 pairs | What to know |
|---|---|---|---|---|---|---|---|---|
| MiniMax M4 + GLM-5.4 | Modal, Wafer | 12 pairs (step 5) | 364 | 491 | 1,182 | 5,224 | 9,520 | **the proposal**, at the cheapest suitable host for each |
| MiniMax M4 + GLM-5.4 | Modal, Baseten | 12 pairs (step 5) | 388 | 524 | 1,242 | 4,496 | 8,589 | the proposal with GLM-5.4 at Baseten |
| MiniMax M4 + Kimi K3.1 Pro | Modal, Wafer | 12 pairs (step 3) | 347 | 469 | 1,143 | 4,858 | 7,808 | 43 points each; Kimi fits only at Wafer |
| Kimi K3.1 Pro + GLM-5.4 | Wafer, Wafer | 12 pairs (step 5) | 423 | 572 | 1,407 | 3,305 | 5,574 | both with public weights; no room for thinking |
| MiniMax M4 + GLM-5.4 + Kimi K3.1 Pro | Modal, Wafer, Wafer | 12 pairs (step 5) | 364 | 491 | 1,548 | 5,224 | 9,520 | the third model is dropped; to keep it, 12 pairs need 898 |
| MiniMax M4 + Grok 4.7 | Modal, xAI | 6 pairs (step 6) | 468 | 628 | 1,436 | 2,538 | 5,991 | 34 points; I did not read the terms of xAI |
| MiniMax M4 + Hy4 | Modal, DeepInfra | 12 pairs (step 3) | 309 | 419 | 1,048 | 7,391 | 12,617 | 32 points, the most room for thinking. I did not check whether Hy4 is Tencent's flagship |
| MiniMax M4 + Gemini Helium | Modal, Google | 12 pairs (step 5) | 436 | 586 | 1,359 | 3,215 | 6,271 | 55 points. Not Google's flagship, so your rule needs a new decision; flagged prompts may be kept |
| MiniMax M4 + Gemini 4 Carbon | Modal, Google | nothing: stop (step 7) | 837 | 1,113 | 2,341 | none | 649 | 55 points, a flagship; flagged prompts may be kept |
| Gemini 4 Carbon + GPT-6.3 Astra | Google, OpenAI | nothing: stop (step 7) | 2,349 | 3,159 | 7,346 | none | none | the two strongest flagships that our client can call |
| MiniMax M4 + GLM-5.4 | Modal, Ornn | 12 pairs (step 3) | 338 | 457 | 1,118 | 6,086 | 10,660 | the cheaper way, only if Ornn agrees in writing |

A pair is one test world with one seed. "Needed" is the money that must be unspent, with the free tenth of 9.6 and the fee in it. A
suitable host keeps no prompts, has terms that I could read and that hold nothing against recording or publishing, takes our settings,
and names the maker's own number format or a finer one (D-0488). MiniMax publishes no format for M4; Modal serves it in 4 bits.

- **The 600 USD contain OpenRouter's fee** of 5.5% on credits bought by card. That leaves about 568 USD of credits, and the rule may plan
  with 90% of them, about 511. If the fee came on top, M4 with Grok 4.7 would still get 12 pairs, not 6.
- **Output.** Our files have the answer without notes: 903 tokens by our own counter (`R-20261224-074232-38a62f`), 1,024 by Qwen's
  (`R-20261224-203857-992c56`). Notes may add 2,000 (9.3).
- **Input is taken as 25,000 tokens a day**: 1,738 for prompt and rules, 19,818 to 21,914 for the day by our counter
  (`R-20261225-063859-c15ee8`, `R-20261224-074232-38a62f`), up to 1.09 times as many by Qwen's, and the notes. At the upper end,
  27,780, 12 pairs need 529 USD at Wafer and 564 at Baseten.
- A policy-as-code iteration is taken as 20,000 tokens in and 20,000 out. Astra's row leaves out OpenAI's surcharge on cached input.

## What the hosts' own terms say

We would not sign up at a host, but its terms bind us: OpenRouter's terms (31 August 2026) say that we must keep to them, that we alone
are responsible for reading them (5.1), and that OpenRouter waives nothing in them (5.8). This is my reading, and I am no lawyer.

| Host, and what I read | May we record, score, publish and release outputs? | Are prompts stored? | Unresolved |
|---|---|---|---|
| **Modal**: terms (May 2026), security guide | Nothing against it. Outputs are ours; we must check them before publishing | No, never written to disk. It says that an outside audit confirms this; I did not read the report | M4's licence and its weights: I found neither |
| **Baseten**: terms (no date), ZDR policy (9 December 2026) | Nothing against it. Outputs are ours; no competing product | Not by default for this service. Never used for training | nothing that I saw |
| **Wafer**: terms (28 November 2026), ZDR page | Nothing against it. Outputs are ours; no competing service; the model's licence applies, and GLM-5.4's sets no such limit | Not saved; kept in memory for a time. Request data without content is kept | It may end an account with or without cause and notice (4). Its privacy policy did not load for me; if nobody can read it when T4.3 fixes the hosts, GLM-5.4 goes to Baseten. Parts of the terms are written for a personal subscription |
| **Ornn**: terms (April 2026), privacy policy (March 2026) | **Not without a signed agreement.** It counts outputs as its own data: no publishing, no benchmarks, no systematic recording (3, 6) | Its policy says that prompts are collected and kept as long as reasonably necessary (no number). OpenRouter lists it as keeping none | Which text holds for calls through OpenRouter. Only Ornn can say |
| **Morph**, **KT** | I could not read their terms: a bot check at Morph, an error page at KT | OpenRouter lists both as keeping none | everything |

**Not used**, because a clause might touch a paper that compares models: Fireworks, Inference.net, Together and Doubleword
(benchmarking), Parasail (performance data about its platform), Prima Labs (wants to be asked before automated use), and three more
that are cheaper than Wafer for GLM-5.4 or than Prima Labs for Kimi:

- Pearl Research (GLM-5.4): no competitive benchmarking, no publishing of its results or of performance data, no automated access (8.2).
- Relace (Kimi): no publication of material obtained from its services.
- Sail Research (Kimi): it may store responses, and that cannot be turned off (3.3).

River and Friendli are cheaper than Wafer too, but name no number format.

**The makers** would not see our calls. I found no ban on publishing in their terms. Moonshot may train on what customers send "unless
otherwise expressly agreed in writing". MiniMax and Z.ai may use it to improve their services, Z.ai for training only where safety
needs it.

**Verified ZDR** is OpenRouter's new tier (21 December 2026) for hosts that pass an audit every quarter or Stripe's security review.
Modal is the first audited host. The public lists do not show the tier, so I cannot say whether Baseten, Wafer or Ornn have it.

## The models, as read today

| Model and dated ID | USD per million tokens, in / out | Endpoints that keep no prompts | `temperature` | Announced retirement | Points |
|---|---|---|---|---|---|
| MiniMax M4, `minimax/minimax-m4-20261203` | 0.80 / 3.10 | 2: Modal, Fireworks | yes | none, no rule found | 43 |
| GLM-5.4, `z-ai/glm-5.4-20261202` | 1.20 / 4.00 at Wafer; 1.40 / 4.40 at its maker, Baseten and Modal | 22 | yes | none, no rule found | 37 |
| Kimi K3.1 Pro, `moonshotai/kimi-k3.1-pro-20261023` | 0.54 / 8.10 at Wafer; 2 / 10 at its maker, Baseten and Modal | 39 | yes | none, no rule found | 43 |
| Grok 4.7, `x-ai/grok-4.7-20260916` | 2 / 6 | 4: xAI, Google, Amazon | yes | none, no rule found | 34 |
| Gemini 4 Carbon, `google/gemini-4-carbon-20261110` | 4 / 20 | none; flagged prompts up to 90 days | yes | none; at least 45 days' notice | 55 |
| GPT-6.3 Astra, `openai/gpt-6.3-astra-20261211` | 8 / 40 | none; kept for abuse checks | no | none; at least 6 months' notice | 61 |
| Claude Opus 5.6, `anthropic/claude-opus-5.6-20261221` | 4 / 20 | none; 30 days, so our client cannot call it | no | not before 21 December 2027 | 65 |

All of them take `max_tokens` and `reasoning`, the other two settings that our client sends. The smallest context, Grok's 500,000 tokens,
is ample for a call of about 28,000 tokens in.

**Stronger models that fall out, and by which rule.** Gemini 4 Neon (59 points) falls out like Carbon, because Google may keep flagged
prompts. Claude Sonnet 5.6 (59), Claude Opus 5.5 (55) and GPT-6.1 Terra (47) do have hosts that keep nothing. They fall out because
they do not take `temperature` there, which our settings include, and because none is its maker's flagship. If you would play without that
setting, tell me and I add them. Claude Fable 5.2, Muse Wonder (Meta) and Qwen4 Max (Alibaba) lack a host that keeps no prompts. I
looked only briefly at Hy4 (Tencent, 32), Step-5 (StepFun, 37), Ergo 1.0 (Amazon, 35), DeepSeek V4 Pro (no points listed) and Mistral
Large 4 (24).

**Can a model change under us?** OpenRouter documents that a dated ID never changes its name. It does not promise the same weights
behind it, and our client, which compares names, would not notice a change.

**How long do hosts keep a version?** Kimi K2.6 (April) still has 9 endpoints that keep no prompts, GLM-5.2 (June) 14, MiniMax M3 (May) 5.

## What the order decides

H3 rests on model A, which also plays the practice arm and writes the policy-as-code: 7,740 of the 12,240 simulated days at step 5. I
put M4 first because it is cheaper and has more points. The other way round, 12 pairs need 540 USD and hold only up to 4,144 tokens,
but H3 would rest on a model with many hosts and public weights. For H1 the order does not matter: the trained policies must beat each
named model.

## What is sent, and to whom

To OpenRouter, and through it to one pinned host for each model; Modal, Baseten and Wafer are listed as US companies. Each
call holds our prompt and rules, the model's own notes, and the store's day: products S01 to S50 with a department number and no name,
their **real list prices**, the calendar with its events, and simulated costs, stock and 28 days of sales. OpenRouter says that it stores no prompts unless we opt in, apart from suspected child-abuse material, and that it sorts a small
anonymous sample by topic.

## What I could not find out

- How good and how lasting the small hosts are. Nobody has tested their answers.
- Whether any host still serves these versions in spring 2027. Acceptance has to come by 1 May (`docs/venue_memo.md`).
- What the points are worth to us. Artificial Analysis' index says nothing about running a store, and it puts my own maker first.

## Sources, read on 28 December 2026

**Terms, 16:01 to 16:31 UTC.** `openrouter.ai/terms`; `modal.com/legal/terms`, `modal.com/docs/guide/security`;
`www.baseten.co/terms-and-conditions`, `/zdr-policy`; `www.wafer.ai/terms`, `docs.wafer.ai/serverless/zero-data-retention`;
`ornn.com/terms-of-use`, `/privacy-policy`; `platform.moonshot.ai/docs/agreement/`; `docs.z.ai/legal-agreement/`;
`platform.minimax.io/docs/guides/terms-of-service`; for the hosts "not used" the terms that OpenRouter's list links;
`openrouter.ai/blog/announcements/verified-zdr`.

**Counts, points and prices, 16:04 UTC** (Helium, Carbon and Astra 16:11): OpenRouter's public lists, without a key. Its terms leave me
unsure whether a copy may stand in a public repository, so the files are kept outside it (D-0491). The prices used are in
`configs/llm/cost_planning.json`. SHA-256 of `openrouter.ai/api/v1/...`:

- `models`: `d4f2ebfcf2324658468b88ecbe5773168b100762e0489eeca225c502ec3fdb59`
- `endpoints/zdr`: `dc39cc5bdf3286ecf61fa25e017e930182c217fb9395778244e6c727a2313af4`
- `providers`: `30751d5c76474b218f2613aa83703575a6b0bfb1b0ba8c211016d54e92183bbc`
- `models/<id>/endpoints`: M4 `9b648fc8ae72cae1d6d22a878c824e1319cc209415b87247e8e0fc102e28389b`, GLM-5.4 `00b37abaa3a5396cbc729460b87c051912829525b1d2d425bb661247d71ec9f6`,
  Kimi `994a7c48908ac97bd92ede0e65084e20110effd32b9f08cb7faf138c809dffea`

**The rest, 15:14 to 16:07 UTC.** OpenRouter's guides and FAQ; the makers' model pages; for M4's weights
`platform.minimax.io/docs/guides/models-intro` and `huggingface.co/MiniMaxAI`; the deprecation and data pages of Google, OpenAI and
Anthropic.
