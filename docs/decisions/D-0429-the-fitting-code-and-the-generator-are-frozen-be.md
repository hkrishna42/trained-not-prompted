# D-0429: The fitting code and the generator are frozen before T2.4 reads a sale; the realism report's definitions follow when their count is confirmed

- Date: 2026-12-28T13:11:47Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4 is the first run that reads the recorded M5 sales. After it nobody can say that a rule of the fit, of the generator or of the realism report was chosen without having seen them. So everything that decides what the read produces is fixed first (integrity-auditor, event 2888 point 7; events 3533, 3568, 3576 and 3606). The gate's freeze of the simulator comes later, at T2.12, because T2.6 and T2.9 still have to be done.

## Options considered

(a) Freeze the paths scripts/worlds.py and analysis/calibration only. (b) Freeze the paths and name in this decision, by sha256, every other file that the fit or the generator reads, with a rule for a later change. (c) Freeze all of src/storegym now. It would have to be lifted for any repair that T2.9 asks for, even one that leaves every output alone.

## Decision

(b). Two freezes, and no run of T2.4 starts before both stand. `fit` comes right after this decision: analysis/calibration, configs/calibration, configs/params/operating_t25.json, scripts/check_param_file.py, scripts/worlds.py, scripts/draw_secret.py, analysis/__init__.py, scripts/__init__.py. `realism` comes under this decision too, once T2.10a's count is confirmed and the task is closed: analysis/realism, analysis/__init__.py, docs/review_responses/T2.10a-definitions.md. The two __init__.py files (D-0406) have the sha256 dc333475c2b9ce1a27d1c73bb22b59c440f974e552d257a5bffe44c7fef37751 and 6239dd897732eaf8694868f91fb6de549eafa7557a4ab769b414289189a259cb. The other files are named by sha256: src/storegym/world.py 22305bf8c8117c043a314265ada25e178814157894256dd4fd43aaf7e44e9309; src/storegym/env.py b6c40f7046bea52a0f45f28605686c2abeb781cf5caf7dc768bd83cf85f5e0a3; src/storegym/params.py 8b781efe6b0aebb97eb436a846c1f405edc96af9b5fc51ecacc1c6bd8eaee4df; src/storegym/assign.py c26c934378970fa0c47fab36d633d090a9658c605c4b7655c893904ef94db7ee; configs/params/operating_t25.json 363318d27377fa3e77a7040625887f80531ff7b3035b90d536152ffaab41e917; uv.lock 1af0c463089a8cff816301f3d899b9dc115fce2de8a7a5b71bafc99a7df2f7ff; scripts/check_param_file.py 018fc5446db9636accfcb97654e1a9625432e25eb317c72abd7368d9b77a8d6e; scripts/worlds.py ff9abcc6a7bd9c37d96d050c02e2b3f043bb96edf30426c057d8114d098905f6; scripts/draw_secret.py 4baa4f1b15141067d6c86654fbc5144ff36ddee25659ad4011d355339998117c. All of src/storegym is git tree efdd946d7b5cdeb130e2aef3377b78bc2d59be3a. analysis/calibration is e34f6164fee4523e5ab3db45a8ef9c9c29642f728b39403330080cae62a267f5 by the runs' own count (code.tree) and 6061e2ed2471a557a65afaf1754232aae9684660 by git. Runs made at these hashes: T2.4a, fourteen runs, all with exit 0: R-20261228-121829-6c8162, R-20261228-121930-0868f9, R-20261228-122040-1b68bc, R-20261228-122224-b03d12, R-20261228-122345-c76fe4, R-20261228-122516-547622, R-20261228-122536-557ff5, R-20261228-123219-5463fd, R-20261228-124045-00b610, R-20261228-124619-500c8e, R-20261228-125042-cdf80d, R-20261228-125048-613e07, R-20261228-125053-f80c71, R-20261228-125058-f30a0d; the generator's own tests: R-20261228-130249-8f0432, 462 passed as written down before it (event 4100). All these files are the same at the commits of these runs. THE RULE FOR A LATER CHANGE (event 2888): any later change to one of these files before T2.12 needs a decision first, which says whether a fit on M5 had been seen. After the change, the fit's tests and the generator are run again on the same constructed inputs. If the parameter files and all world files come back with the same bytes, that is recorded and the change stands. If not, the decision names the fields that differ and why, prof-stats and prof-or review it, and it is reported as a deviation if M5 had been read. The secret part of the world key is drawn after this decision and before the read.

## Why

(a) misses that the fit and the generator import env.py, params.py and assign.py as well as world.py. (c) buys nothing that the rule on equal bytes does not give, and it would be lifted at the first repair. With (b) a repair that changes no output costs one decision and one repeated run, and a repair that does change one is seen and reported. On s_i, the standard error of an elasticity: it stays as the approved text has it, although it is more likely too small than too large (event 3349, env_spec 5.3 item 7 and L25).

## How we would know it was wrong

G2 finds that a run of T2.4 read data/raw/m5 with a file whose sha256 is not one of these, or that a rule of the fit, the generator or the realism report changed after the read without a decision that says so.
