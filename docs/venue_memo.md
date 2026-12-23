# Venue, policy and naming memo (T1.3)

Author: literature-scout. Every page below was read on **22 December 2026** (local date; some
servers already reported 23 December UTC). Quotes are kept short and are copied from the page
named. Paraphrase is marked as such. If a page did not load, this memo says so and states nothing
from it as fact.

## 0. What this memo settles

| Question | Answer, as read on 22 Dec 2026 | Source |
|---|---|---|
| Does RLJ take rolling submissions through OpenReview? | Yes. **But submissions are paused for December 2026 and reopen on 1 January 2027.** | [rlj.org/submit](https://rlj.org/submit), [rlj.org](https://rlj.org/) |
| Does RLJ acceptance by 1 May 2027 allow presentation at RLC 2027? | Yes. The cutoff is the acceptance date, not the submission date. | [rl-list post, 15 Dec 2026](https://groups.google.com/g/rl-list/c/-c8jjWsJNh0), [RLC 2027](https://rl-conference.cc/2027/index.html) |
| Format and length | RLJ style files; one-page cover page with a contributions box; main text recommended 8 pages, strict limit 12 pages; the cover page does not count. Appendices placed before the references count as main text. | [Authors Guide](https://rlj.org/authors-guide) |
| LLM use | Allowed. Authors must be humans and are responsible for correctness and originality. No LLM-use statement is required. | [rlj.org/submit](https://rlj.org/submit) |
| Code and data | RLJ has no rule requiring code or data release. Linked code must be anonymised. | [rlj.org/submit](https://rlj.org/submit), [Authors Guide](https://rlj.org/authors-guide) |
| Preprint first? | Allowed: "Authors may publish substantially similar versions on arXiv." | [rlj.org/submit](https://rlj.org/submit) |
| arXiv category | Primary **cs.LG**. Suggested cross-lists: **math.OC** and **cs.AI** (arXiv says one or two at most). | [ML classification guide](https://blog.arxiv.org/2019/12/05/arxiv-machine-learning-classification-guide/), [cross-listing](https://info.arxiv.org/help/cross.html) |
| arXiv AI-content policy | Significant use of generative AI must be reported. Authors carry full responsibility. AI tools may not be listed as authors. | [arXiv moderation](https://info.arxiv.org/help/moderation/index.html) |
| Does `storegym` collide? | No package, paper or account uses the name. One small GitHub project calls itself "StoreGym" in a nearby field, and there are confusable neighbours. Not blocking. | Section 3.1 |
| Does the working title collide? | **Yes.** An anonymous paper under review has the same main title, "Trained, Not Prompted", and the same trained-versus-prompted framing. | Section 3.2 |

## 1. Reinforcement Learning Journal (RLJ)

`rlj.cs.umass.edu` now redirects (HTTP 302) to `rlj.org`. Both the announcement and the RLC 2027
page link to `rlj.org`.

### 1.1 Submission route and timing

- Route: RLJ "accepts submissions through OpenReview on a rolling basis". There is a new volume
  four times a year. The OpenReview group is [openreview.net/group?id=RLJ](https://openreview.net/group?id=RLJ);
  the OpenReview API returns the group (title "Reinforcement Learning Journal", website rlj.org).
  An anonymous query for the invitation `RLJ/-/Submission` returned "not found" today. That fits the
  pause, but I cannot confirm the cause. ([rlj.org/submit](https://rlj.org/submit))
- **Pause:** "Submissions are paused for the winter holidays during December 2026". They reopen
  on 1 January 2027. The same sentence appears on [rlj.org](https://rlj.org/). Note that the
  15 December announcement said "Submissions are open"; the journal's site, read later, says paused.
- Review time: the announcement gives "a final decision within about eight weeks of submission",
  and says eight weeks "cannot be guaranteed". The submit page gives target durations per stage:
  EiC triage 1 week, Editor assigns reviewers 2 weeks, reviews 3 weeks, meta-review 1 week, EiC
  approval 1 week. It adds that each duration "is a goal, not a guarantee", and that holidays and
  RLC itself can cause delays.
- Decisions (paraphrase of [rlj.org/submit](https://rlj.org/submit)): there are only two decisions,
  "Accept as is" or "Reject", with no revise-and-resubmit round inside one submission. A reject
  either invites resubmission once the concerns are addressed, or imposes a 6-month wait. The page
  says a failure to support a claim usually gets the 6-month wait.
- RLC 2027: papers accepted "to RLJ by May 1, 2027 will be presented at RLC 2027". Also, "the
  cutoff is based on the acceptance date, not the submission date." There are two locations:
  Providence (Brown University) and Nyborg, Denmark (joint with EWRL, 22 to 25 August 2027).
  ([rl-list post by Josiah Hanna for the RLJ Editors-in-Chief, 15 Dec 2026](https://groups.google.com/g/rl-list/c/-c8jjWsJNh0))
- The RLC 2027 site lists "RLJ Acceptance Deadline May 1" and Providence on **August 9 - 13**. The
  15 December post gave Providence's dates as TBD. The site is the later source.
  ([rl-conference.cc/2027](https://rl-conference.cc/2027/index.html))
- *Inference, not a quoted rule:* the stage targets add up to 8 weeks. Eight weeks before 1 May 2027
  is 6 March 2027. A first submission after about 6 March therefore has no slack for RLC 2027, even
  at target speed. Any reject, even one that invites resubmission, needs a second review cycle.

### 1.2 Format and length ([Authors Guide](https://rlj.org/authors-guide), [Style Files](https://rlj.org/authors-guide/style-files))

- "You must use the provided style files." Violations may be rejected without review. Templates:
  [Overleaf](https://www.overleaf.com/read/qbrrnmgxrtpt#9b9638) and
  [zip](https://rlj.org/RLJ_Submission_Template.zip). Accepted papers use the `[accept]` option.
- Length: "recommended page limit of 8 pages and a strict page limit of 12 pages" for the main
  text. The main text is everything before the references. The cover page does not count.
  Reviewers "may penalize papers for unnecessary main text length above 8 pages".
- Cover page: the first page is a one-page cover page with title, abstract and a box stating the
  main contributions. Papers are judged primarily on those claimed contributions. Major
  contributions not on the cover page should not be claimed in the main text.
- Appendices **before** the references count as main text: within the 12 pages and peer-reviewed.
  Supplementary material **after** the references has no page limit, is "not necessarily
  reviewed", and must not hold claims or material central to the paper. A single PDF is recommended.
- After acceptance, only minor revisions are allowed. A publication agreement must be signed.

### 1.3 What gets a paper rejected (shapes how we write)

From [Supporting Claims](https://rlj.org/reviewers-guide/supporting-claims),
[Desk Rejection](https://rlj.org/editors-guide/desk-rejection) and [rlj.org/submit](https://rlj.org/submit):

- Rejection: the paper "fails to quantify uncertainty", for example by omitting error bars or not
  saying what they encode. Also rejection: it does not describe how hyperparameters were selected,
  where that could affect the message.
- Revisions at best: seed counts reported "only in the supplementary materials". Also revisions at
  best: certainty language ("outperforms") where only evidence-scoped language is supported.
- Desk rejection with a 6-month wait covers unsupported claims (e.g. "insufficient seeds, missing
  essential baselines"), missing essential related work, and overclaiming. The worked example on the
  desk-rejection page calls "3–5 seeds with min-max error bars" insufficient and asks for bootstrap
  intervals.
- Reviewers are told not to argue that the environments are too simple, or that the authors should
  have compared against work from the last six months.
- Senior reviewers must "Verify that all cited papers exist", including authors and venues. The
  page singles out generative AI as a source of fabricated references.

### 1.4 LLM use ([rlj.org/submit](https://rlj.org/submit), section "Use of Large Language Models (LLMs)")

- "The use of LLMs and other writing tools is allowed in preparing submissions."
- Conditions: "all listed authors should correspond to humans". Authors are responsible for the
  content being correct and original, and for any plagiarised text "even if the LLM is the source".
- There is **no required LLM-use disclosure** and no rule against one. The wording covers writing
  tools. It does not mention AI agents that write code or run experiments (see Doubts, section 5).

### 1.5 Code and data

- None of the RLJ pages read (submit, Authors Guide, Style Files, Reviewers Guide, Supporting
  Claims, Senior Reviewers, Technical Reviewers, Desk Rejection) requires or recommends releasing
  code or data. I found no reproducibility checklist.
- Code may go in as supplementary material. The Authors Guide lists "code, extra figures, and
  videos" as examples. Reviewers are not obliged to look at it.
- Anonymity covers code: double-blind review "applies to any materials linked from the submission,
  such as code". ([rlj.org/submit](https://rlj.org/submit))

### 1.6 Anonymity, preprints, dual submission ([rlj.org/submit](https://rlj.org/submit))

- Review is double-blind. Identifying information can lead to rejection without review. Rejected
  and withdrawn papers and their reviews are not made public.
- "Authors may publish substantially similar versions on arXiv." Workshops are allowed, and dual
  submission with RLDM is explicitly allowed. Parallel submission to other conferences or journals
  is not allowed.

### 1.7 Disclosure of funding and competing interests ([rlj.org/submit](https://rlj.org/submit))

- "Authors must disclose all sources of funding" and any relationships or interests that could
  reasonably be seen as influencing the work. That includes competing interests and financial
  relationships related to the subject. The window is the "18 months preceding submission".

### 1.8 Publication terms ([rlj.org/submit](https://rlj.org/submit), [rlj.org](https://rlj.org/))

- Open access under CC BY. Copyright stays with the authors. "This journal does not charge
  publication fees".

### 1.9 What follows for this project (my reading; for the lead and paper-writer)

1. **Anonymised code link.** The repository is public under Hari's GitHub account (D-0020). The
   RLJ submission must not link it. It needs an anonymised copy or anonymised supplementary code.
   The AI-assistance disclosure in the review version must not name Hari, his account or the
   repository. The arXiv preprint itself is allowed.
2. **Main text holds the evidence.** Seed counts, uncertainty intervals, the tuning method and the
   tuning budget must sit in the main text or in an appendix before the references. The lab-paper
   plan of "all-seeds results in the appendix; prompts in the appendix" works if the central parts
   are before the references. Anything after the references is not necessarily reviewed.
3. **Cover-page contributions are the rubric.** T7.1's claims map should become the cover-page box
   almost one-to-one, with scoped wording ("our experiments support ...").
4. **Competing interests.** PLAN.md calls the paper the first step of a startup idea. Under RLJ's
   rule that is plausibly a relationship to disclose. Funding for the API and GPU spend also
   counts. Hari decides the wording.
5. **The AI-assistance disclosure (D-0009) is compatible with both venues.** RLJ allows LLM use with
   human authors. arXiv requires reporting significant generative-AI use (section 2.2).
6. **Timing.** Nothing can be submitted before 1 January 2027. To have a chance at RLC 2027, plan a
   first submission well before early March 2027 (inference in 1.1).

## 2. arXiv

### 2.1 Category

- [Category taxonomy](https://arxiv.org/category_taxonomy): cs.LG covers "all aspects of machine
  learning research" including reinforcement learning. It says cs.LG "is also an appropriate primary
  category for applications of machine learning methods". math.OC is "Operations research, linear
  programming, control theory". cs.AI covers planning and uncertainty in AI.
- [arXiv Machine Learning Classification Guide](https://blog.arxiv.org/2019/12/05/arxiv-machine-learning-classification-guide/)
  (5 Dec 2019): "In general reinforcement learning papers should have cs.LG as primary". The
  exceptions are math.OC, econ.GN, eess.SY or stat.ML where those fit better. The rule of thumb is
  to ask which single community is the main audience.
- [Cross-listing](https://info.arxiv.org/help/cross.html): "It is rarely appropriate to add more
  than one or two cross-lists." Bad cross-lists are removed.
- Recommendation (not a decision): primary **cs.LG** (RL audience, matches the RLJ target).
  Cross-list **math.OC** (inventory and pricing are operations research) and **cs.AI** (prompted
  language-model agents). The alternative is primary math.OC, if Hari sees operations-research
  readers as the main audience.

### 2.2 Policy on AI-generated content

- [arXiv moderation, "Policy for authors' use of generative AI language tools"](https://info.arxiv.org/help/moderation/index.html#policy-for-authors-use-of-generative-ai-language-tools)
  has three points:
  1. Authors must report "any significant use of sophisticated tools", which explicitly includes
     text-to-text generative AI, "consistent with subject standards for methodology".
  2. Each author takes "full responsibility for all its contents". That holds however the content
     was generated, including AI-generated errors, incorrect references or plagiarism.
  3. Generative AI tools "should not be listed as an author".
- [arXiv blog, 1 Oct 2026, updated rate-limit policy](https://blog.arxiv.org/2026/10/01/updated-rate-limit-policy/):
  arXiv permits AI "as a tool in support of their research as long as it is disclosed". The research
  must also meet the scholarly-interest standards. The post links to the policy above. It also
  reports more "dense, AI-written papers" and "thin papers of narrow scope".
- **Not verified at source:** a "one-strike" rule announced in May 2026 by the chair of arXiv's CS
  section. It is said to impose a one-year ban for "incontrovertible evidence" of unchecked LLM
  output, such as hallucinated references, followed by a requirement to publish in peer-reviewed
  venues first. I found it only in press reports
  ([TechCrunch, 16 May 2026](https://techcrunch.com/2026/05/16/research-repository-arxiv-will-ban-authors-for-a-year-if-they-let-ai-do-all-the-work)).
  TechCrunch cites an X post (x.com/tdietterich/status/2055000956144935055), which returned
  HTTP 402 and could not be read. The rule is not on the arXiv moderation page as read today, and I
  found no arXiv blog post about it. Treat it as a plausible risk, not a stated rule. Our citation
  ledger (C9) is the relevant guard either way.

### 2.3 Other arXiv rules that apply

- Endorsement: "arXiv requires that users be endorsed before submitting their first paper to arXiv
  or a new category." An institutional email and claimed papers can speed this up; otherwise an
  established author must endorse. ([Endorsement](https://info.arxiv.org/help/endorsement.html))
  Whether Hari is already endorsed for cs.LG is unknown.
- Rate limit: up to two new submissions per calendar month and three active at once.
  ([moderation](https://info.arxiv.org/help/moderation/index.html#submission-rate),
  [blog, 1 Oct 2026](https://blog.arxiv.org/2026/10/01/updated-rate-limit-policy/))
- CS review and position papers need prior peer review
  ([blog, 31 Oct 2025](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/)).
  This does not apply here: ours is a research article with new results.
- Not read: arXiv's licence page. Which arXiv licence suits a later CC BY journal version is
  unchecked.

## 3. Names

Searches run on 22 Dec 2026: PyPI JSON API; GitHub repository, code and user search (`gh api`);
arXiv web search (title and all fields) and arXiv API; OpenReview notes search API; Hugging Face
models, datasets and spaces API; Crossref; and web search (standard and extended). Semantic Scholar
returned "Too Many Requests" twice and is **not covered**. I did not search trademark registers.

### 3.1 `storegym`

| Where | Hit | Real collision? |
|---|---|---|
| PyPI | `storegym`, `store-gym`, `store_gym`: all 404 (unregistered). `store-gym` and `store_gym` normalise to the same PyPI name. | No |
| GitHub accounts | `storegym`, `store-gym`: no such user or org | No |
| GitHub repo | [wdwd720/ROBOT-AUTOPILOT](https://github.com/wdwd720/ROBOT-AUTOPILOT), created 2026-05-17, 0 stars. Its README is titled "StoreGym" and describes "an agentic robot-training autopilot for small businesses", with simulation gates for retail shelf tasks. | **Partial.** Same name, nearby field (retail stores, simulated training). No package and no paper; low visibility. |
| GitHub repos | [WalterMolinaro/Backend-storeGym-E-commerce-web-app](https://github.com/WalterMolinaro/Backend-storeGym-E-commerce-web-app) and the matching Frontend repo, 2021, a student e-commerce project | No (different field, dormant) |
| GitHub code | 438 files contain the token; those sampled are Laravel `StoreGymRequest` classes, expired-domain lists, and a `--gym` option in [m30m/cfgrabber](https://github.com/m30m/cfgrabber) | No |
| arXiv | `storegym`: 0 results (title and all fields). "store gym": 1 result, [2006.10497](https://arxiv.org/abs/2006.10497) (COVID-19 exposure risk), unrelated | No |
| OpenReview | `storegym`: 0 notes | No |
| Hugging Face | `storegym`: 0 models, datasets or spaces | No |
| Web | storegym.com answers HTTP 200, but its page text did not render, so it is unverified. Web-search snippets describe it and Instagram accounts (`storegym_1`, `emporio_storegym`) as fitness and sporting-goods shops. StoreGyms.com was sold as a drop-shipping store on Flippa. Snippets only; pages not opened. | No (fitness retail, not software) |
| Confusable neighbour | [Q-Store Gym](https://huggingface.co/spaces/nandeshjeyalakshmi/q-store-gym), a Hugging Face space from April 2026 built for the OpenEnv Hackathon. It calls itself a dark-store RL simulator, with pricing and sourcing actions, a 4-step lead time and perishable waste. It includes a gym wrapper and saved PPO artefacts. | Name: confusable. **Content: a novelty near-miss for T1.2** (see Doubts) |
| Confusable neighbour | ShopGym, [arXiv 2605.16116](https://arxiv.org/abs/2605.16116) (Savadikar et al., May 2026), an e-commerce web-agent benchmark. Also the repo [codealisha99/shopgym](https://github.com/codealisha99/shopgym). | Name: confusable in "agents + retail". Different task. |
| Name neighbour | Storehouse, [arXiv 2207.03851](https://arxiv.org/abs/2207.03851) (Cestero et al., 2022), an RL environment for warehouse management | Different name and task |

Other hits for nearby names, listed for T1.2 (not name collisions): the Hugging Face spaces
[orphis/store-env](https://huggingface.co/spaces/orphis/store-env) ("Kirana Store OpenEnv"),
[Code-Father/Fashion-Store-env](https://huggingface.co/spaces/Code-Father/Fashion-Store-env)
("90-day Indian fashion retail OpenEnv simulation"),
[Varad36/retail_supply_env](https://huggingface.co/spaces/Varad36/retail_supply_env),
[havehopes/smart-retail-env](https://huggingface.co/spaces/havehopes/smart-retail-env) and
[royal-mohammed-zaid/retail-env](https://huggingface.co/spaces/royal-mohammed-zaid/retail-env)
(tags include reinforcement-learning and dynamic-pricing). All were created in March and April 2026,
apparently for the same hackathon. I read only their metadata.

**Verdict on `storegym`:** free as a package name, GitHub namespace and paper name. It is not
distinctive: one tiny GitHub project already calls itself StoreGym near our field, and Q-Store Gym
and ShopGym are easy to confuse with it. Usable. Hari decides under D-0012.

### 3.2 Working title "Trained, Not Prompted"

| Where | Hit | Real collision? |
|---|---|---|
| GitHub | [sanim-yousuf/trained-not-prompted](https://github.com/sanim-yousuf/trained-not-prompted), created 2026-11-23, one commit, MIT. Its README names the paper **"Trained, Not Prompted: Read-out Choice and Benign Padding in Small-LLM Email Threat Detection"** and says "Anonymous submission, under review". The study compares prompted, probed and fine-tuned small open models for email filtering. | **Yes.** Same main title, same trained-versus-prompted framing, different field. It will probably appear in print under that title. |
| arXiv | Title search for "trained, not prompted": 39 results, **none** with the phrase. arXiv's search drops "not" and stems the words, so matches like "Training-Free Prompt ..." appear. All-fields search: 317 results (not individually checked). Neither the email paper nor any other arXiv title uses the phrase. | No arXiv title collision today |
| OpenReview | One note matches: OFFIDEX ("Training Office Assistants to Clarify Before They Deliver", ICLR 2027 submission). The phrase appears in its **abstract** ("the habit is trained, not prompted"). | Phrase use, not a title collision |
| Crossref | Inverted title: **"Prompted, Not Trained: On Zero-Shot Classification of Synthetic Aperture Imagery with Vision-Language Models"**, IGARSS 2026, [doi:10.1109/igarss60577.2026.11730691](https://doi.org/10.1109/igarss60577.2026.11730691) | Near miss (inverse wording, different field) |
| arXiv | [2612.01670](https://arxiv.org/abs/2612.01670) "Known by Construction ..." showed up in web search; the phrase is not on its abstract page | No |
| GitHub code | 96 files contain the phrase, mostly as a tagline. Examples: the [Fireworks cookbook](https://github.com/fw-ai-external/cookbook) RL case study ("trained, not prompted"), [Arvex-GH/Eddi](https://github.com/Arvex-GH/Eddi), [OfferGuard](https://github.com/aryaniftikhar05-droid/OfferGuard), [BazaarBATNA](https://github.com/paymybills/BazaarBATNA) ("Strategy is trained, not prompted.", an LLM negotiation environment), [RLPost](https://github.com/khwahish1509/RLPost) | Phrase is a common slogan |
| Hugging Face | [Ayaab/intent-judge-gemma4-e4b](https://huggingface.co/Ayaab/intent-judge-gemma4-e4b) model card, "trained, not prompted" as a tagline | Tagline only |
| Web | Medium, news and patent hits use the phrase loosely; none is a paper title | No |

**Verdict on the title:** a real collision with the main title. The colliding work is not yet
public as a paper, and its subtitle and field differ. The phrase is also a widespread slogan, so the
main title would not be distinctive even without that paper. Hari decides under D-0012. A
distinguishing subtitle alone may not be enough if both papers are cited as "Trained, Not Prompted".

### 3.3 Repository name `trained-not-prompted`

- GitHub already has [sanim-yousuf/trained-not-prompted](https://github.com/sanim-yousuf/trained-not-prompted)
  alongside ours (`hkrishna42/trained-not-prompted`). GitHub allows that; the two are only
  confusable.
- PyPI `trained-not-prompted`: 404 (unregistered). Our `pyproject.toml` uses that distribution name.
  Nothing is published.

## 4. Check against the decisions

- **D-0010** (arXiv, then RLJ rolling track) was to be judged wrong if "the rolling track or the RLC
  2027 date is not as stated, or the venue's policy rules out a prior preprint or the AI-assistance
  disclosure". None of these holds: rolling track confirmed, 1 May 2027 acceptance cutoff confirmed,
  arXiv preprint explicitly allowed, and no disclosure rule against us. **New fact for Hari:**
  submissions are paused until 1 January 2027. The 15 December announcement on which D-0010 rests
  said they were open.
- **D-0009 / D-0017** (Hari sole author, AI-assistance disclosure): consistent with RLJ (human
  authors only) and with arXiv (AI not an author; significant generative-AI use must be reported).
  RLJ also requires a funding and competing-interests disclosure (1.7). The planned disclosure does
  not yet cover that.
- **D-0012** (names after this check): the inputs are sections 3.1 to 3.3. The title has a real
  collision; `storegym` has none that blocks it.

## 5. Doubts and open points

1. RLJ's LLM rule covers "LLMs and other writing tools ... in preparing submissions". It is silent
   on AI agents that wrote the code and ran the experiments. Nothing forbids this, and
   responsibility rests with the author. If Hari wants certainty, the route is the RLJ editors
   ([rlj.org/contact](https://rlj.org/contact)). That would be a message sent by Hari, not by an
   agent.
2. The May 2026 arXiv "one-strike" rule is known only from press reports (2.2).
3. Whether Hari has arXiv endorsement for cs.LG is unknown (2.3). His affiliation line is still open
   (D-0017).
4. Competing-interest wording for RLJ, given the startup idea and how compute and API spend are
   funded (1.7, 1.9 item 4).
5. Q-Store Gym (3.1) is a store RL simulator with pricing, ordering with lead time, perishables and
   PPO. It looks like a hackathon project, but T1.2 should read it as a novelty near-miss, together
   with the other OpenEnv retail spaces and BazaarBATNA.
6. Not covered: Semantic Scholar (rate-limited), trademark registers, arXiv's licence page, the full
   text of the 317 arXiv all-fields hits, and storegym.com's page content.

## 6. Pages read on 22 December 2026

- https://rlj.org/ (redirect from https://rlj.cs.umass.edu/)
- https://rlj.org/submit
- https://rlj.org/authors-guide
- https://rlj.org/authors-guide/style-files
- https://rlj.org/reviewers-guide
- https://rlj.org/reviewers-guide/supporting-claims
- https://rlj.org/reviewers-guide/senior-reviewers
- https://rlj.org/reviewers-guide/technical-reviewers
- https://rlj.org/editors-guide/desk-rejection
- https://rlj.org/news
- https://api2.openreview.net/groups?id=RLJ
- https://groups.google.com/g/rl-list/c/-c8jjWsJNh0
- https://rl-conference.cc/2027/index.html
- https://info.arxiv.org/help/moderation/index.html
- https://info.arxiv.org/help/cross.html
- https://info.arxiv.org/help/endorsement.html
- https://info.arxiv.org/help/policies/content-types.html
- https://arxiv.org/category_taxonomy
- https://blog.arxiv.org/2019/12/05/arxiv-machine-learning-classification-guide/
- https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/
- https://blog.arxiv.org/2026/10/01/updated-rate-limit-policy/
- https://techcrunch.com/2026/05/16/research-repository-arxiv-will-ban-authors-for-a-year-if-they-let-ai-do-all-the-work (press report)
- Did not load: https://x.com/tdietterich/status/2055000956144935055 (HTTP 402); the text of https://storegym.com/ (empty)
- Name searches: the PyPI, GitHub, arXiv, OpenReview, Hugging Face and Crossref queries listed in section 3, with the hits linked there
