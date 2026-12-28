# D-0342: The trained arms' checkpoints lie in checkpoints/ by arm and training seed, and the runner checks each before it plays

- Date: 2026-12-28T04:25:37Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.5a gives experiments/evaluate.py the training seed of ppo and ppo-ref as an argument (D-0267, D-0269), and the arm plays the checkpoint of that seed. git holds no checkpoint, and no document says where the ten final ones of ppo lie or how the runner finds one. The harness freezes and hashes files on disk inside the main checkout. It asks for an arm's freeze on test worlds only, and cannot tell that a freeze forgot the checkpoints. Protocol 8.8 retrains ppo-ref at nine shift levels with the same three seeds, so one seed names nine files. Protocol 10.8 copies frozen files into the clone for the reruns and has the auditor compare each checkpoint's sha256 with what its training run recorded. A checkpoint is a pickle, and reading one can run code.

## Options considered

(1) The place: (a) checkpoints/<arm>/<seed>.pt at the top of the repository, found by the seed alone; (b) a path as a further argument; (c) no place of its own: the runner searches the paths of the freeze for the file that stores the seed; (d) a folder under experiments/. (2) ppo-ref: (a) a folder for each shift level, taken from the world that plays; (b) a folder for each family-direction; (c) a further argument. (3) Reading the stored seed: (a) in the runner's process with torch's restricted reader, which builds values, tensors and numpy arrays and refuses anything else; (b) in a process of its own with the full reader; (c) from what the arm reports. (4) An official run: (a) the runner itself asks ./h whether the freeze arm:<arm> is intact and names the file or a folder above it; (b) it relies on the harness's check at the start. (5) No file at the place: (a) every run that the ledger has is refused, and only a test plays on; (b) every run is refused.

## Decision

1a, 2a, 3a, 4a, 5a. ppo's checkpoint is checkpoints/ppo/<seed>.pt. ppo-ref's is checkpoints/ppo-ref/<factor>=<level>/<seed>.pt with the level at six significant digits, such as s_b=0.333333. The freeze names the folder: ./h freeze add arm:ppo --paths experiments/arms/ppo.py experiments/ppo/train.py experiments/evaluate.py checkpoints/ppo, and the same for ppo-ref with its own two. A registered run copies each final checkpoint there from its training run's folder, byte for byte. The runner reads each file once, before the first episode, stops if the stored seed is another one, and hands over the bytes it checked. The arm finds them as checkpoint.pt in its temporary folder, and their sha256 stands in arm_process.jsonl. A training run plays its own checkpoints, which never go to checkpoints/, with the same two functions, read_checkpoint() and episode().

## Why

1: with one place for each seed the command says all that is needed, the freeze covers a folder, and in 10.8's clone the files go to the same place. With (b) the path could be that of another checkpoint that stores the same seed, such as one from the middle of training. (c) works for official runs only. (d) puts data among code, and every test that copies experiments/ would copy the checkpoints too (D-0333 decided alike for the worlds). 2: 8.8 plays ppo-ref only at the level it was retrained at. With (a) any other level finds no file, with (b) it would play. 3: the runner's process writes the scores, so nothing that a training run wrote may run there; and a file that passes holds no code for the arm's process either. With (c) the first episode has begun before anybody knows. 4: a freeze that forgot the checkpoints, or an official run on shift worlds without a freeze, passes the harness. 5: test-engineer's tests of the runner play a stand-in for ppo that needs no checkpoint, and a test's episodes are filed nowhere.

## How we would know it was wrong

An official episode's arm_process.jsonl has a checkpoint sha256 that is not that of a file which the training run recorded; a second checkpoint of one arm, seed and level has to be played from the command line; torch's restricted reader refuses an honest checkpoint of T3.5 or T3.6; or ppo-ref has to play at a level it was not retrained at.
