# Which language models? A page for Hari

By llm-engineer, 28 December 2026 (T4.3b). You name the models and their order (protocol 9.1). T4.3 then measures their real cost.

**Every cost below is a planning estimate and no result**: today's list prices times assumed token counts, from the mock run
`R-20261228-154019-55fb38`. No model was called, no key read, nothing paid.

**Who writes this.** The lab's agents run on a Claude model from Anthropic, and one of them wrote this page and the prompt. Please
read what I say about makers with that in mind.

The next two sections are enough to decide. The rest is what they stand on.

## Proposal

- **Model A: Kimi K3.1 Pro** (Moonshot AI), `moonshotai/kimi-k3.1-pro-20261023`
- **Model B: GLM-5.4** (Z.ai), `z-ai/glm-5.4-20261202`
- **No third model.** With 600 USD the cost rule drops it again, unless the models write very little.

**For it.** Each is its maker's flagship today, which is your rule (D-0015). Both have public weights, so others can repeat our runs
later. 39 and 22 endpoints serve them without keeping prompts. That matters, because H1 counts as not supported if a named model is
gone before its test runs are done (7.5). Among the flagships with such hosts, Kimi shares first place on the public ranking that
OpenRouter shows. At 3,000 output tokens a day, 12 test pairs need 425 USD at the cheapest suitable host, so H3 can stay a
confirmatory test.

**Against it.**

1. **They are not the strongest models there are.** The ranking gives Kimi 43 points and GLM-5.4 37; the flagships of Google, OpenAI
   and Anthropic have 55 to 65. If our trained policies win, the paper can say only that they beat these two, and a reviewer will
   ask about the others.
2. **The money holds only at a small host.** The 425 USD are at Ornn's prices, and I know Ornn only from OpenRouter's list. At the
   makers' own prices, which Modal and Baseten also charge, the pair needs 935, and the rule stops. If no small host will do,
   MiniMax M4 with GLM-5.4 fits at well-known hosts (495).
3. **Long thinking eats the budget.** Both think at their highest setting unless told otherwise, and GLM-5.4 cannot be told not to
   think. At 10,000 output tokens a day 12 pairs need 791 USD, and only 6 pairs (583) fit. T4.3 chooses the setting before it
   measures.

## What you decide

1. **The names and their order**, in one line: "A: ..., B: ...". The table below has other choices. T4.3 picks the host, and T4.4
   freezes it (9.1).
2. **Q-039 (3): may real list prices from the M5 data go to OpenRouter and to that host?** The lead reports your yes in chat, but
   the record still has the question open. With a no, the stores get scaled prices, and the rest of this page stands.
3. **Whether hosts may keep prompts to check for abuse.** The proposal needs no yes. Please set the OpenRouter account to "ZDR only"
   (zero data retention) as a second lock, because our request flag alone lets such hosts through.

## The money, at 3,000 output tokens a day

| Models, A first | Hosts | 600 USD pay for | USD needed for 6 pairs | for 12 pairs | for the full plan | What to know |
|---|---|---|---|---|---|---|
| Kimi K3.1 Pro + GLM-5.4 | Ornn, Ornn | 12 pairs (step 3) | 314 | 425 | 1,039 | **the proposal**, at the cheapest suitable host |
| Kimi K3.1 Pro + GLM-5.4 | Morph, Ornn | 12 pairs (step 5) | 365 | 496 | 1,240 | the proposal with another host for Kimi |
| Kimi K3.1 Pro + GLM-5.4 | Modal, Baseten | nothing: stop (step 7) | 685 | 935 | 2,436 | the proposal at the makers' own prices |
| MiniMax M4 + GLM-5.4 | Modal, Baseten | 12 pairs (step 5) | 367 | 495 | 1,175 | fits at well-known hosts. M4 has 43 points, only two hosts, and no public weights that I found |
| Kimi K3.1 Pro + MiniMax M4 | Ornn, Modal | 12 pairs (step 3) | 291 | 394 | 981 | the two with the most points among those with suitable hosts |
| Kimi K3.1 Pro + GLM-5.4 + MiniMax M4 | Ornn, Ornn, Modal | 12 pairs (step 4) | 314 | 425 | 1,308 | the third model is dropped; to keep it, 12 pairs need 740 |
| Kimi K3.1 Pro + Grok 4.7 | Ornn, xAI | 12 pairs (step 5) | 438 | 588 | 1,339 | a better-known maker, 34 points |
| Kimi K3.1 Pro + Gemini Helium | Ornn, Google | 12 pairs (step 5) | 407 | 548 | 1,266 | 55 points. Not Google's flagship, so your rule needs a new decision; retention as for Carbon |
| Kimi K3.1 Pro + Gemini 4 Carbon | Ornn, Google | nothing: stop (step 7) | 787 | 1,048 | 2,192 | 55 points, a flagship. Google may keep flagged prompts for up to 90 days |
| Gemini 4 Carbon + GPT-6.3 Astra | Google, OpenAI | nothing: stop (step 7) | 2,219 | 2,987 | 6,942 | the two strongest flagships that our client can call |

A pair is one test world with one seed. With 6 pairs H3 and H5 become descriptive. "Needed" is the API money that must be unspent,
with the free tenth of 9.6 in it. A suitable host keeps no prompts, takes our settings, and names the maker's own number format or a
finer one. For Kimi and GLM-5.4 the cheapest is Ornn.

- **Output is assumed**, because no file of ours has it. At 1,000 tokens a day, an answer without thinking, the proposal's 12 pairs
  need 321 USD. A policy-as-code iteration is taken as 20,000 tokens in and 5,000 to 20,000 out.
- **Input is taken as 25,000 tokens a day**: 1,738 for prompt and rules and 19,818 to 21,914 for the day by our own counter
  (`R-20261225-063859-c15ee8`, `R-20261224-074232-38a62f`), up to 1.09 times as many by Qwen's (`R-20261224-203857-992c56`), and
  the model's own notes.
- **Left out:** OpenRouter's fee of 5.5% on credits bought by card, and OpenAI's surcharge of a quarter on cached input, so Astra's
  row is too low.

## The models, as read today

| Model and dated ID | USD per million tokens, in / out | Hosts that keep no prompts | `temperature` | Announced retirement | Points |
|---|---|---|---|---|---|
| Kimi K3.1 Pro, `moonshotai/kimi-k3.1-pro-20261023` | 0.66 / 4.01 at Ornn; 2 / 10 at its maker and Modal | Ornn, Morph, Modal, Fireworks, Azure and others: 39 endpoints | yes | none, no rule found | 43 |
| GLM-5.4, `z-ai/glm-5.4-20261202` | 1 / 3.50 at Ornn; 1.40 / 4.40 at its maker and Baseten | Ornn, Wafer, Baseten, Modal, Amazon and others: 22 endpoints | yes | none, no rule found | 37 |
| MiniMax M4, `minimax/minimax-m4-20261203` | 0.80 / 3.10 | Modal, Fireworks | yes | none, no rule found | 43 |
| Grok 4.7, `x-ai/grok-4.7-20260916` | 2 / 6 | xAI, Google, Amazon | yes | none, no rule found | 34 |
| Gemini 4 Carbon, `google/gemini-4-carbon-20261110` | 4 / 20 | none; flagged prompts up to 90 days | yes | none; at least 45 days' notice | 55 |
| GPT-6.3 Astra, `openai/gpt-6.3-astra-20261211` | 8 / 40 | none; kept for abuse checks | no | none; at least 6 months' notice | 61 |
| Claude Opus 5.6, `anthropic/claude-opus-5.6-20261221` | 4 / 20 | none; 30 days, so our client cannot call it | no | not before 21 December 2027 | 65 |

All take `max_tokens` and `reasoning`, and the smallest context (Grok's 500,000) is ample. Claude Fable 5.2, Muse Wonder (Meta) and
Qwen4 Max (Alibaba) also lack a host that keeps no prompts. Claude Sonnet 5.6 (2 / 10, 59 points) has two, but it is not Anthropic's
flagship, and a Claude model would play with a prompt that a Claude model wrote. I looked only briefly at DeepSeek V4 Pro, Mistral
Large 4, Ergo 1.0 (Amazon), Hy4 (Tencent) and Step-5 (StepFun): each has such a host and at most 37 points, DeepSeek none listed.

**Can a name change under us?** OpenRouter documents the dated IDs as permanent, and in an official run our client marks any answer
from another version or host. Names without a date do move: since 15 December Google's own API answers `gemini-4-argon`, released in
October, with Carbon.

**How long do hosts keep a version?** Kimi K2.6 (April) still has 9 endpoints that keep no prompts, GLM-5.2 (June) 14, and MiniMax
M3 (May) 5.

## What the order decides

H3 rests on model A, which also plays the practice arm and writes the policy-as-code: 9,366 of the 15,486 simulated days at step 3.
I put the model with more points and more hosts first. The other way round, 12 pairs need 451 USD at Ornn. H1 treats all named models
alike, since the trained policies must beat each one, and a third model makes H1 harder to show.

## What is sent, and to whom

To OpenRouter, and through it to one pinned host for each model. Ornn, Morph, Modal and Baseten are listed as US companies. We call no
service of Moonshot or Z.ai. Each call holds our prompt and rules, the model's own notes, and the store's day: products S01 to S50 with
a department number and no name, their **real list prices**, the calendar with its events, and simulated costs, stock and 28 days of
sales. OpenRouter says that it stores no prompts unless we opt in, apart from suspected child-abuse material, and that it sorts a
small anonymous sample by topic.

## What I could not find out

- How many tokens these models write in our store, how each maker counts our message, and how long an answer takes. T4.3 measures it.
- How good and how lasting the small hosts are. I read their prices, number formats and one day of uptime.
- Whether any host still serves these versions in spring 2027. Acceptance has to come by 1 May (`docs/venue_memo.md`).
- What the points are worth to us. Artificial Analysis' intelligence index says nothing about running a store, and it puts my own
  maker first.

## Sources, read on 28 December 2026, 15:14 to 15:41 UTC (prices at 15:40)

- OpenRouter, without a key: `openrouter.ai/api/v1/models` (IDs, points, thinking), `/models/<id>/endpoints` (hosts, prices, settings),
  `/endpoints/zdr` (retention), `/providers` (countries). Under `openrouter.ai/docs/guides/`: `features/zdr`, `overview/models`,
  `routing/provider-selection`, `best-practices/prompt-caching`, `privacy/data-collection`; and `openrouter.ai/docs/faq` (the fee).
- Flagships: `platform.moonshot.ai/docs/models`, `docs.z.ai/guides/llm/glm-5.4`, `platform.minimax.io/docs/guides/models-intro`,
  `docs.x.ai/docs/models`, `ai.google.dev/gemini-api/docs/models`. Weights: `huggingface.co`, the pages of moonshotai, zai-org and
  MiniMaxAI.
- Retirement and retention: `ai.google.dev/gemini-api/docs/deprecations`,
  `cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions`, `developers.openai.com/api/docs/deprecations`, and under
  `platform.claude.com/docs/en/`: `about-claude/model-deprecations`, `manage-claude/api-and-data-retention`.
