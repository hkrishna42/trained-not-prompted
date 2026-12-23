# D-0052: env spec Lerner rule, edge cases (supersedes D-0045): a per-SKU elasticity source label; band-edge SKUs labelled ASSUMPTION and not drawn; world draws by truncated inverse CDF, which always terminates

- Date: 2026-12-23T02:59:26Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0045

## Context

prof-or T1.6 r2 B4. Under D-0045, SKUs clipped to the margin band kept the DATA label of P11, although the band (an ASSUMPTION) set their elasticity and margin; the world draw r was undefined for near-zero, wrong-signed and test-store estimates; and the protocol's redraw rule could loop forever. M5's seven-day-averaged, non-randomised prices make inelastic and wrong-signed estimates likely, so clipping at the inelastic edge may be common. M-L1 asks for the consequences in writing.

## Options considered

(a) keep D-0045 and report the clip share; (b) give every SKU an elasticity source (data, inelastic edge, elastic edge, wrong sign), label P11 DATA only for 'data' SKUs and a new P27 ASSUMPTION for the rest, fix r = 1 for edge SKUs, and draw r for data SKUs by inverse CDF of a truncated normal on log scale; (c) drop the clip and accept static corners (round 1's B2 problem); (d) replace edge SKUs' estimates by the department-pooled estimate (likely inelastic too, so clipped anyway, and the label question remains)

## Decision

(b). Source rule on the chain-wide raw estimate beta_tilde_i: data if beta_tilde_i < 0 and |beta_tilde_i| is inside [1/g_hi, 1/g_lo] of the class band; inelastic edge if |beta_tilde_i| < 1/g_hi; elastic edge if > 1/g_lo; wrong sign if beta_tilde_i >= 0, set at the inelastic edge (the least price response the band allows). Draws: for data SKUs, ln r = s_i Phi^-1(Phi(-a/s_i) + u (Phi(a/s_i) - Phi(-a/s_i))), with a = ln(3)/3, s_i the standard error of ln|beta_tilde_i| (new P28, DATA) and u one uniform in (0,1) from the world's parameter stream; s_i = 0 gives r = 1. Edge and wrong-sign SKUs: r = 1 in every world. The same rule in train, dev and test worlds: elasticity is chain-wide (protocol 3.5, L2), so a test store's own data never enter it. Demand-level draws use the same truncated inverse CDF with a = ln(2)/3 around each item-store's own point estimate. No redraws; the truncated probability mass per item is recorded instead. If more than 50% of SKUs, overall or in either shelf-life class, are not 'data', the lead files a question for Hari under D-0036 before G2, and the paper uses the fixed sentence for that case (env_spec 5.2). Corners are reported by source. Edge SKUs have none at nominal by construction. Above 10% corners among data SKU-worlds, the lever is the spread limit of protocol 3.5, raised by decision before G2; the margin band is not changed for that reason.

## Why

(a) leaves assumption-set values labelled as data, against D-0036. (c) reinstates a static mispricing gain. (d) does not solve the label and adds a second estimate. (b) labels every SKU's elasticity by where it actually comes from; gives edge SKUs no draw, because the data's uncertainty describes an estimate the simulator does not use; and replaces an unbounded redraw loop with one inverse-CDF draw that always lands strictly inside the limits. Placing wrong-sign SKUs at the inelastic edge keeps the exaggeration of price response (M-L1 i) as small as the band allows.

## How we would know it was wrong

T2.4 finds the standard errors on log scale badly misdescribe its bootstrap (then the draw distribution is wrong for data SKUs); or most SKUs are edge SKUs and Hari decides elasticity cannot be presented as calibrated; or prof-stats judges r = 1 for edge SKUs understates the uncertainty the paper must carry.
