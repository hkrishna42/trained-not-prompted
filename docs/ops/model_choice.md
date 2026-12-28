# Which language models? A page for Hari

By llm-engineer, 28 December 2026 (T4.3b). You name the models and their order (protocol 9.1). T4.3 then measures their real cost.

**Every cost below is a planning estimate and no result**: today's list prices times assumed token counts, from the mock run
`R-20261228-152746-dc91d1`. No model was called, no key read, nothing paid.

**Who writes this.** The lab's agents run on a Claude model from Anthropic, and one of them wrote this page and the prompt. Please
read what I say about makers with that in mind.

The next two sections are enough to decide. The rest is what they stand on.

## Proposal

- **Model A: MiniMax M4**, `minimax/minimax-m4-20261203`, served by Modal (`modal/nvfp4`).
- **Model B: GLM-5.4** from Z.ai, `z-ai/glm-5.4-20261202`, served by Baseten (`baseten/fp8`).
- **No third model.** With 600 USD the cost rule drops it again in all three cases that I ran.

**For it.** Each is its maker's flagship today, which is your rule (D-0015). Each has a dated version name, and a host that keeps no
prompts and takes every setting that our client sends. At 3,000 output tokens a day, 12 test pairs need 495 USD, so H3 can stay a
confirmatory test. On the public ranking that OpenRouter shows, M4 shares first place among the flagships with such a host, at less
than half the price of the other, Kimi K3.1 Pro.

**Against it.**

1. **They are not the strongest models there are.** The ranking gives M4 43 points and GLM-5.4 37. The flagships of Google, OpenAI
   and Anthropic have 55 to 65. If our trained policies win, the paper can say only that they beat these two, and a reviewer will
   ask about the others.
2. **Long thinking breaks the budget.** Both think at their highest setting unless told otherwise, and neither lets us turn
   thinking off. At 10,000 output tokens a day even the smallest plan needs 620 USD, and the rule stops. T4.3 has to choose the
   setting before it measures.
3. **A host may drop a model.** If a named model is gone before its test runs are done, H1 counts as not supported (7.5). M4 is 25
   days old, has two such hosts, and I found no public weights. For comparison: MiniMax's M3 from May still has five endpoints
   that keep no prompts, its M2.5 from February has one.

## What you decide

1. **The names and their order.** One line is enough: "A: ..., B: ...". The next table has other choices.
2. **Q-039 (3): may real list prices from the M5 data go to these companies?** The lead reports your yes in chat, but the question
   is still open in the record. With a no, the stores get scaled prices, and nothing else on this page changes.
3. **Whether hosts may keep prompts to check for abuse.** The proposal needs no yes. I suggest that you set the OpenRouter account
   to "ZDR only" (zero data retention) as a second lock, because our request flag alone lets such hosts through.

## The money, at 3,000 output tokens a day

| Models, A first | 600 USD pay for | USD needed for 6 pairs | for 12 pairs | for the full plan | What to know |
|---|---|---|---|---|---|
| MiniMax M4 + GLM-5.4 | 12 pairs (step 5) | 367 | 495 | 1,175 | **the proposal** |
| GLM-5.4 + MiniMax M4 | 12 pairs (step 5) | 413 | 564 | 1,470 | the same pair, the other way round |
| MiniMax M4 + Kimi K3.1 Pro | 6 pairs (step 6) | 488 | 654 | 1,470 | Kimi has 43 points and public weights |
| MiniMax M4 + Grok 4.7 | 12 pairs (step 5) | 442 | 594 | 1,358 | a better-known maker, 34 points |
| MiniMax M4 + GLM-5.4 + Kimi K3.1 Pro | 12 pairs (step 5) | 367 | 495 | 1,911 | the third model is dropped; to keep it, 12 pairs need 1,179 |
| MiniMax M4 + Gemini Helium | 12 pairs (step 5) | 412 | 554 | 1,285 | 55 points. Not Google's flagship, so your rule needs a new decision; retention as for Carbon |
| MiniMax M4 + Gemini 4 Carbon | nothing: stop (step 7) | 792 | 1,054 | 2,211 | 55 points, a flagship. Google may keep flagged prompts for up to 90 days |
| Gemini 4 Carbon + GPT-6.3 Astra | nothing: stop (step 7) | 2,219 | 2,987 | 6,942 | the two strongest flagships that our client can call |

A pair is one test world with one seed. With 6 pairs H3 and H5 become descriptive. "Needed" is the API money that must be unspent,
with the free tenth of 9.6 in it.

- **Output is assumed**, because no file of ours has it. At 1,000 tokens a day, an answer without thinking, 12 pairs of the
  proposal need 397 USD; at 10,000 they need 837. A policy-as-code iteration is taken as 20,000 tokens in and 5,000 to 20,000 out.
- **Input is taken as 25,000 tokens a day.** Our own counter gives 1,738 for prompt and rules and 19,818 to 21,914 for a day's
  message (`R-20261225-063859-c15ee8`, `R-20261224-074232-38a62f`). Qwen's tokenizers count up to 1.09 times as many
  (`R-20261224-203857-992c56`), and the model's own notes come on top.
- **Left out:** OpenRouter's fee of 5.5% on credits bought by card, and OpenAI's surcharge of a quarter on input that it caches, so
  the row with Astra is too low.
- **Not run:** Claude Sonnet 5.6 (59 points, two hosts that keep no prompts) has Kimi's list price. It is not Anthropic's flagship,
  and a Claude model would play with a prompt that a Claude model wrote.

## The models, as read today

| Model and dated ID | USD per million tokens, in / out | Hosts that keep no prompts | `temperature` | Announced retirement | Points |
|---|---|---|---|---|---|
| MiniMax M4, `minimax/minimax-m4-20261203` | 0.80 / 3.10 | Modal (in a 4-bit format), Fireworks | yes | none, no rule found | 43 |
| GLM-5.4, `z-ai/glm-5.4-20261202` | 1.40 / 4.40 at Baseten | Baseten, Modal and others, 22 endpoints; public weights | yes | none, no rule found | 37 |
| Kimi K3.1 Pro, `moonshotai/kimi-k3.1-pro-20261023` | 2 / 10 at Modal | Modal, Fireworks and others, 39 endpoints; public weights | yes | none, no rule found | 43 |
| Grok 4.7, `x-ai/grok-4.7-20260916` | 2 / 6 | xAI, Google, Amazon | yes | none, no rule found | 34 |
| Gemini 4 Carbon, `google/gemini-4-carbon-20261110` | 4 / 20 | none; flagged prompts up to 90 days | yes | none; at least 45 days' notice | 55 |
| GPT-6.3 Astra, `openai/gpt-6.3-astra-20261211` | 8 / 40 | none; kept for abuse checks | no | none; at least 6 months' notice | 61 |
| Claude Opus 5.6, `anthropic/claude-opus-5.6-20261221` | 4 / 20 | none; 30 days, so our client cannot call it | no | not before 21 December 2027 | 65 |

All take `max_tokens` and `reasoning`, and the smallest context (Grok's 500,000) is far above our 25,000. Claude Fable 5.2 (62 points)
has Opus 5.6's retention, and Muse Wonder (Meta) and Qwen4 Max (Alibaba) also lack a host that keeps no prompts. I looked only
briefly at DeepSeek V4 Pro, Mistral Large 4, Amazon's Ergo 1.0, Tencent's Hy4 and StepFun's Step-5. Each has such a host, and at most
37 points; DeepSeek has none listed.

**Can a name change under us?** OpenRouter documents the dated IDs as permanent, and in an official run our client marks any answer
from another version or host. Names without a date do move: since 15 December Google's own API answers `gemini-4-argon`, released in
October, with Carbon, and xAI sent older Grok names to Grok 4.3 in May.

## What the order decides

H3 rests on model A. A also plays the practice arm and writes the policy-as-code, so at step 5 it pays for 7,746 of the 12,246
simulated days. M4 as A leaves more room: the other way round, 12 pairs need 564 USD. For GLM-5.4 as A speaks that more hosts serve
it, so H3 would survive the loss of M4. H1 treats all named models alike: the trained policies must beat each one. The order changes
nothing there, and a third model makes H1 harder to show.

## What is sent, and to whom

To OpenRouter, and through it to the one pinned host, Modal or Baseten, both listed as US companies. We call no service of MiniMax or
Z.ai. Each call holds our prompt and rules, the model's own notes, and the store's day: products S01 to S50 with a department number
and no name, their **real list prices**, the calendar with its events, and simulated costs, stock and 28 days of sales. OpenRouter
says that it stores no prompts unless we opt in, apart from suspected child-abuse material, and that it sorts a small anonymous
sample by topic.

## What I could not find out

- How many tokens these models write in our store, how each maker counts our message, and how long an answer takes. T4.3 measures it.
- Whether these hosts still serve these versions in spring 2027. Acceptance has to come by 1 May (`docs/venue_memo.md`).
- What the points are worth to us. They are Artificial Analysis' intelligence index, say nothing about running a store, and put my
  own maker first.

## Sources, read on 28 December 2026, 15:14 to 15:32 UTC

- OpenRouter, without a key: `openrouter.ai/api/v1/models` (prices, IDs, points, thinking), `/models/<id>/endpoints` (hosts, settings),
  `/endpoints/zdr` (retention), `/providers` (countries). Under `openrouter.ai/docs/guides/`: `features/zdr`, `overview/models`,
  `routing/provider-selection`, `best-practices/prompt-caching`, `privacy/data-collection`; and `openrouter.ai/docs/faq` (the fee).
- Flagships and versions: `platform.minimax.io/docs/guides/models-intro`, `docs.z.ai/guides/llm/glm-5.4`, `platform.moonshot.ai/docs/models`,
  `docs.x.ai/docs/models`, `docs.x.ai/developers/migration/may-15-retirement`, `ai.google.dev/gemini-api/docs/models`. Weights:
  `huggingface.co`, the pages of MiniMaxAI, zai-org and moonshotai.
- Retirement and retention: `ai.google.dev/gemini-api/docs/deprecations`,
  `cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions`, `developers.openai.com/api/docs/deprecations`, and under
  `platform.claude.com/docs/en/`: `about-claude/model-deprecations`, `manage-claude/api-and-data-retention`.
