# D-0141: env_spec 1.3.2 (plan D6): the static check's 'simulator internals' are a fixed list of names, matched as whole words anywhere in an arm's source, strings and comments included

- Date: 2026-12-24T02:02:12Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

14.5 says a static check rejects arm code that names episode_record or the simulator's internals, with no exception, but does not say what the internals are, so the check cannot be tested (T2.3 plan D6(a)). The arm view hides the simulator from attribute access only: view.step.__closure__[0].cell_contents reaches it (plan D6(d)), which is why naming the paths matters.

## Options considered

(a) leave 'internals' to the implementer; (b) the plan's list of 11 names; (c) the plan's list plus the other standard routes to an object behind a closure or frame (gc.get_objects, inspect.currentframe, inspect.getclosurevars, frame.f_globals, ctypes); (d) an allow-list of imports, which is stricter but would also need rules for libraries such as torch and Stable-Baselines3.

## Decision

(c). The internals are StoreEnv, load_world and unwrapped (simulator objects), and __closure__, cell_contents, __globals__, __self__, f_locals, f_globals, f_back, _getframe, currentframe, get_referrers, get_objects, getclosurevars and ctypes (routes to objects behind the view). A name is matched as a whole word, so getattr(x, 'name') is caught and a longer identifier that contains it is not. The list applies to every arm, the three reference arms included. It changes only by decision with a test, and T2.9's red team proposes additions. A name added later applies to every arm not yet frozen and is re-checked at each arm freeze.

## Why

A closed list is testable name by name, and two implementers build the same check. The added names are the standard-library routes to the same objects the plan's names reach. An import allow-list (d) is the stronger control, but it needs a rule for every library an arm may use, which no arm's design has fixed yet. 14.5 already says Python cannot make this airtight, and the red team covers the rest.

## How we would know it was wrong

T2.9 or T3.9 reaches the simulator from arm code that passes the check. Or a protocol-sanctioned arm needs one of these names for a purpose that gives it no path to the simulator.
