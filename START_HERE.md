# Start here (Hari)

This kit turns an empty repository into a lab: a plan, 69 tasks, 21 agents, a review board, a
recording harness with guardrails, and a tracker page. You do the trust-establishing steps below by
hand, once. After that the lead agent runs the work and you answer questions and sign three gates.

## Before you begin

- Claude Code, current release (the agent files use fields added up to v2.1.271). Check with `claude --version`.
- `uv` (it runs `./h` on Python 3.12.13), a system `python3` 3.9 or later (it runs the hooks), git,
  and Node (ponytail's hooks need it).
- The vast.ai CLI already configured on this machine, as you have it.
- API keys for the model providers you want in the prompted arms, exported in your shell. Never put
  them in the repository.
- Read `PLAN.md` (ten minutes) and skim `docs/INTEGRITY.md`.

## Set-up, in your own terminal

```bash
# 1. A new private repository with the kit in it
mkdir trained-not-prompted && cd trained-not-prompted
unzip /path/to/trained-not-prompted-kit.zip -d . && git init -b main

# 2. Optional but recommended: a signing key for the ledger. Must exist BEFORE step 5.
mkdir -p ~/.config/lab-harness
head -c 32 /dev/urandom | base64 > ~/.config/lab-harness/trained-not-prompted.key
chmod 600 ~/.config/lab-harness/trained-not-prompted.key        # keep a copy somewhere safe

# 3. Plugins, at project scope
claude plugin marketplace add obra/superpowers-marketplace
claude plugin install superpowers@superpowers-marketplace --scope project
claude plugin marketplace add DietrichGebert/ponytail
claude plugin install ponytail@ponytail --scope project

# 4. Third-party skills at the reviewed commits; then compare the lock file with docs/SKILLS.md
bash tools/install_skills.sh
cat .claude/skills/VENDOR.lock

# 5. Prove the harness works here, then start the ledger
make test-harness                 # 26 self-tests and a walk of the whole plan, under a minute
./h init --actor hari

# 6. First commit, private remote, no force-pushes on main
git add -A && git commit -m "lab: bootstrap"
git remote add origin <your private remote> && git push -u origin main
#    then, on the remote: protect main against force-pushes
```

If the plugin commands differ on your version, the same two plugins can be installed from inside
Claude Code with `/plugin marketplace add ...` and `/plugin install ...`.

## Start the work

```bash
claude --agent lead --permission-mode acceptEdits
```

The session opens with the lab brief and the lead starts on T0.1. If you would rather paste a prompt
into a plain session:

> You are the lead of this lab. Read CLAUDE.md, PLAN.md and docs/INTEGRITY.md, then run `./h brief`.
> Work the task list in order of the critical path in PLAN.md section 8, dispatching the agents in
> `.claude/agents/` as subagents, in parallel where tasks are independent. Record every decision with
> `./h decision add`. Nothing is done until its evidence is recorded and its reviewers have passed
> it. When something only I can decide comes up, file it with `./h question add` and carry on with
> other work. If you are blocked, say so; never fill a gap with something made up.

Do not start sessions with flags that skip permissions or disable hooks. The hooks are the guardrails.

## What you do from here

| When | What | How |
|---|---|---|
| Any time | See where things stand | Open `harness/status.html` in a browser, or `./h brief` |
| When "Needs Hari" shows a question | Answer it | `./h question answer Q-003 "your answer" --actor hari` |
| Early | Decisions H1 to H10 | They arrive as questions; `PLAN.md` section 9 lists them with defaults |
| G1, G5, G8 | Read the package, run the ten-minute audit in `docs/INTEGRITY.md`, sign | `./h gate pass G1 --actor hari` |
| To raise a spend cap | | `./h budget set --kind api --cap 900 --actor hari` |
| If you edit a rule, hook, agent or skill | Re-approve the harness | `./h kit approve --actor hari --reason "..."` |
| End of a working day | Ask for a wrap-up | type `/lab-wrapup` in the session |

Commands signed `--actor hari` only work from your own terminal. The guard refuses them from agents.

## To resume after a break

`claude --agent lead` in the repository. The brief shows the phase, what is in flight, the last
handover note with its next action, open review points and anything waiting on you.
`docs/sessions/LATEST.md` has the same in a file.

## What I would check first, in your place

1. After Phase 0: that T0.2's evidence shows the guard refusing a real hand-edit in your session.
2. At G1: the novelty table in `docs/related_work.md` and the data licence memo. These two decide
   whether the project is worth running as planned.
3. At G2: the calibration report's section on price sensitivity, and the red team's exploit audit.
4. Before any large spend: the cost pilot numbers.
