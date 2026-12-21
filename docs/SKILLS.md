# Plugins and skills

Everything here was read on 18 December 2026 at the commits listed. Third-party content was reviewed
by reading it and by a static scan for network calls, command execution, credential access,
destructive commands and instruction-injection patterns. Nothing from these repositories was executed
during the review. A static review lowers risk; it does not remove it. Re-review before updating any pin.

## 1. Plugins (Hari installs these; see START_HERE.md)

| Plugin | Version at review | Commit | Licence | What we use it for |
|---|---|---|---|---|
| superpowers (obra/superpowers) | 7.1.0 | `522986dabe61efd8bee711a6ffe30df679cf6195` | MIT | The engineering workflow: `writing-plans`, `subagent-driven-development`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`, `using-git-worktrees`, `requesting-code-review`, `receiving-code-review`, `dispatching-parallel-agents` |
| ponytail (DietrichGebert/ponytail) | 5.4.0 | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | MIT | Smallest working change: `/ponytail full` for simulator code, `/ponytail lite` for metrics and evaluation code; `ponytail-review` on merges |

Notes from the review:

- **superpowers** ships 15 skills and one SessionStart hook that injects its bootstrap text. Its
  `brainstorming` skill expects to question a human. In this project those questions are answered
  from `PLAN.md` and the protocol, then by prof-advisor, and only then by Hari (`CLAUDE.md` says so).
- **ponytail** runs Node hooks on session start, on each prompt and when a subagent starts, so Node
  must be on the non-interactive PATH. It keeps a per-project task board as a CSV under
  `~/.config/ponytail/`. It has an optional webhook setting that posts each task row to a URL; it is
  empty by default. Leave it empty. Ponytail's own rules already say never to cut validation, error
  handling or tests; `CLAUDE.md` adds that it never removes an invariant check, an audit log line or a
  provenance field.
- Plugin versions move. Task T0.1 records the versions actually installed (`claude plugin list`) in a
  decision record.

## 2. Third-party skills installed by `tools/install_skills.sh`

The script clones each repository at the pinned commit, copies only the listed skill folders into
`.claude/skills/`, adds the upstream licence as `LICENSE.upstream`, and writes
`.claude/skills/VENDOR.lock`. Compare that file with this table before committing.

| Skill | Source repository | Commit | Tree hash in VENDOR.lock | Used by |
|---|---|---|---|---|
| ml-paper-writing | Orchestra-Research/AI-Research-SKILLs | `773a5294` | `33fc7e44fa3d1f9a` | paper-writer |
| grpo-rl-training | same | `773a5294` | `c9dfd456c3e5d335` | rl-engineer (stretch tier) |
| vllm | same | `773a5294` | `66a8014877e59f0c` | rl-engineer (stretch tier) |
| peer-review | K-Dense-AI/scientific-agent-skills | `157fc7be` | `a8160dc92d977d1a` | review board |
| scientific-critical-thinking | same | `157fc7be` | `e36ee3352a8fc4d5` | review board |
| statistical-analysis | same | `157fc7be` | `f647f3cc840ec96d` | stats-analyst, prof-stats |
| hypothesis-generation | same | `157fc7be` | `176f39dd6f4cca67` | protocol-author (pre-registration scaffold) |
| citation-management | same | `157fc7be` | `1522c7df6107a74c` | literature-scout |
| stable-baselines3 | same | `157fc7be` | `e8f8af6e588e6346` | rl-engineer (library cross-check) |
| statsmodels | same | `157fc7be` | `04ab9465b8092dc3` | calibration-analyst |
| results-writing | Alexyskoutnev/research-skills | `3c71e68c` | `b7ebea0d4d552896` | paper-writer |
| sentence-audit | same | `3c71e68c` | `03303861837806bf` | paper-writer |
| intro-related-writing | same | `3c71e68c` | `b9a86cb927a7d8c5` | paper-writer |
| abstract-writing | same | `3c71e68c` | `a2a9632be097af29` | paper-writer |
| proofreading | skousik/claude-skills | `9dbdf629` | `3d94436a8fb15bd7` | paper-writer |
| figure-making | same | `9dbdf629` | `f79aa1fdb6d6b557` | stats-analyst |
| vastai | vast-ai/vast-cli (the official CLI's skill file) | `cb79df86` | `8794a18d6afee9eb` | run-operator |

All five repositories carry an MIT licence at these commits. Full commit hashes are in the script.

Notes from the review:

- **citation-management** includes scripts that query OpenAlex, PubMed, Google Scholar and DOI
  services. Use the DOI and OpenAlex ones. Verification still means fetching the source and
  recording `./h ref add`; a script's output is not a verified citation.
- **grpo-rl-training** contains an example reward function that executes generated code. It is for
  code-generation tasks and is not to be used here.
- **ml-paper-writing** ships venue templates for several conferences but not the RL Journal's; get
  the current RLJ template from the journal (T1.3).
- **peer-review**, **hypothesis-generation**, **statistical-analysis**: the scan found no network
  calls in their bundled scripts.
- **vastai** is reference material only. Rentals go through `tools/vast.sh`; the guard blocks the
  raw create and destroy commands the skill describes.

Looked at and deliberately not installed:

- Orchestra's `academic-plotting` (its diagram workflow asks for an image-model API key; our
  figures come only from run outputs) and its `autoresearch` orchestration skill (a second
  orchestrator would compete with this harness).
- K-Dense's `literature-review` (includes a script that calls an external model API to generate
  schematics) and the rest of its library (177 skills by its own count).
- The remaining section skills in Alexyskoutnev/research-skills (method, caption, conclusion,
  supplement, rebuttal, figure-creation). Add them to the script later if the paper-writer wants them.

## 3. karpathy/autoresearch

Not a skill; a small repository (MIT, commit `228791fb499afffb54b46200aca536f79142f117`) whose
`program.md` defines a loop: edit one file, run a fixed-budget experiment, read one metric, keep or
discard, repeat. Our skill `lab-autoresearch` adapts that loop for tuning each arm, and changes four
things on purpose: it runs on dev worlds only, it has a fixed number of attempts where the original
says never to stop, every attempt is a registered run, and permissions stay on where the original
suggests turning them off. The same loop, with a model editing a policy file, is the policy-as-code
arm of the experiment.

## 4. Project skills (in `.claude/skills/`, protected)

| Skill | For |
|---|---|
| lab-harness | recording work with `./h` |
| lab-integrity | what never to do, and what to do instead |
| lab-runs | registered runs, kinds, outputs, official rules, remote runs |
| lab-review | requesting and writing reviews; gates |
| lab-dispatch | the lead's briefing and parallel dispatch |
| lab-autoresearch | the bounded tuning loop |
| lab-vastai | GPU runbook through `tools/vast.sh` |
| lab-eval-stats | scores, seeds, intervals, paired comparisons |
| lab-sim-testing | invariants, no-peek, parity, exploit audits |
| lab-calibration | demand calibration without overclaiming |
| lab-llm-arms | the three language-model arms |
| lab-finetune | the stretch fine-tuning tier |
| lab-paper | claims map, generated numbers, citations |
| lab-wrapup | end-of-session routine (`/lab-wrapup`) |

Each agent preloads `lab-harness`, `lab-integrity` and the skills for its role (see the `skills:`
list in each file under `.claude/agents/`).

## 5. Updating

Change a pin only on purpose: read the diff between the old and new commit, rerun the static scan,
update the script and this table together, run the script, then `./h kit approve --actor hari`.
