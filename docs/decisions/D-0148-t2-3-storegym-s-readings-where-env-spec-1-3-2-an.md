# D-0148: T2.3: storegym's readings where env_spec 1.3.2 and the T2.2 contract leave the implementer a choice (plan section 9, updated for 1.3.2)

- Date: 2026-12-24T03:08:27Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The T2.3 plan (docs/plans/T2.3-storegym-plan.md, section 9, readings R1 to R9) was written against env_spec 1.3.1. 1.3.2 (D-0134 to D-0139, D-0141 to D-0143) turned R3 (rounding), R4 (final observation) and R5 (the inverse CDF) into spec text, and the T2.2 tests (D-0144) pin ArmView(env, *, train=False) with reset(options=...). The points below are still the implementer's, and a reviewer needs them in one place.

## Options considered

For each point: the reading below, or another the spec also allows. Leaving them unrecorded hides choices a learner or a reference arm depends on.

## Decision

(1) Seedless reset() draws the episode seed from gymnasium's self.np_random; a seeded reset draws nothing from it; the seed used is recorded. (2) Shocks: SeedSequence([world_key, seed, int.from_bytes(b'demand', 'big')]); U = (k + 0.5) / 2^52 with k = rng.integers(0, 2^52) drawn row-major over (W+T, N). Each U is the midpoint of one of 2^52 equal cells, exact in float64 and strictly inside (0, 1); the plan's random() + 2^-54 was dropped because for draws at or above 0.5 the sum is a half-ulp tie that rounds to even, so the top draw becomes exactly 1.0. Row-major filling keeps U[d, i] independent of T. (3) The inverse CDF is scipy.stats.nbinom.ppf at (u - pi)/(1 - pi), and 0 when u <= pi (D-0137's map). (4) The loader refuses, with ValueError naming the field: non-JSON-native input; H > W; W below the longest true lead time or the largest J_i of section 8 step 4; list prices or unit costs not whole cents (it then holds them as integer cents); a price range without index 5; an edge or wrong-sign SKU with r != 1; S_true > A - 1; L_true > P - 1; a grid other than P06's; a shift factor outside its domain (s_b, f_S > 0; s_D, s_c > -1; d_L an integer); and a family that contradicts the world: family test with a shift or variant, family shift without a shift, family variant without its one variant (sections 12, 12.1, 14.7: a shifted test world is a shift world, so the seal's family always says what the world is). (5) Spaces are float64 Boxes with finite bounds (1e9 for counts and money; day_of_year 1 to 366); reset's info is {}; an action needs integer dtype, and step outside an episode raises RuntimeError. (6) ArmView.reset takes seed and options. With train=True it checks the family of the world it would load before the simulator switches to it (load_world on options['world'], else the current world), and step checks again, so a train view never steps a dev or sealed world even after a refused reset. (7) The static check NFKC-normalises the source before matching, as Python normalises identifiers, so a full-width spelling of episode_record is caught. (8) The text wrapper prints each calendar day as 'events <names or none>; SNAP <0|1>', listing only the columns that are 1, so a name appears only on a day it marks; a name list must have E_cat distinct, non-empty names without ', ', ';' or a line break, and not 'none'. (9) The parameter loader reports every broken rule in one ValueError; an ASSUMPTION's range may be range or spec_range; a CITED row needs refs each with ref, locator and decision; the per-SKU rules wait for T2.4's format.

## Why

Each is the narrowest reading that the spec's words and the T2.2 tests allow, chosen so the seal, the arm view and the shocks fail closed. (2) keeps every shock exactly representable and never 0 or 1, which the generalised inverse needs. (4)'s family rule closes a seal hole that the table alone leaves open: a test-family world with a shift factor would otherwise be served to a test-declared run. (6) and (7) close two routes a learner or an arm author could use without any test noticing.

## How we would know it was wrong

A reviewer or T2.9's red team shows one of these readings contradicts env_spec or lets an arm reach the reward, the simulator or a sealed world; or T2.6 needs to emit a world these rules refuse.
