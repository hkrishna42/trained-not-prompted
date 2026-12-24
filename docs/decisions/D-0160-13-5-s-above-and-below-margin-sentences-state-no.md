# D-0160: 13.5's 'above' and 'below' margin sentences state no direction: through the Lerner tie the store's margins also set its elasticities, so how a margin outside the US range moves the pricing results is not signed. P30 stays (D-0107). 'Above' remains the likely sentence, nearer R-20261224-034930-1bd26a's g_hi row the more SKUs T2.4 sets at the band edges. Supersedes D-0158, whose reason gave a sign (prof-advisor B1, prof-or B2, G1 r6)

- Date: 2026-12-24T04:05:50Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0158

## Context

G1 r6, prof-advisor B1 and prof-or B2. 13.5's 'above' sentence ends 'Markdowns and clearance are worth more at higher margins, so the pricing results may overstate what they would earn at a US grocer's margins', and 'below' is its mirror. D-0158's Why argued that lowering P30 'makes active pricing worth more', the opposite sign. In this store each SKU's margin is 1/b_hat (env_spec 5.2), so a higher-margin store is a less price-elastic one. prof-or's hand arithmetic on assumed values, which I checked by hand and do not quote: a markdown moves fewer units and a move off list costs less at a higher margin, so clearance is worth less there, while upward rationing on a short day is worth slightly more. So no argument signs the net. The sentence dates from v1.5.5 (D-0117) and passed rounds 3 to 5 unchecked. R-20261224-034930-1bd26a gives the at-list store margin, weighted by P37's SKU shares, of 0.21 with every SKU at g_lo, 0.31 at the midpoint and 0.41 at g_hi, and 0.365 to 0.41 on the g_hi row across its write-off rates. Edge-inelastic and wrong-sign SKUs sit at g_hi by rule (env_spec 5.2); elastic-edge SKUs sit at g_lo. No M5 value has been read.

## Options considered

(a) both sentences state no sign: they say that through the Lerner tie the store's margins also set its elasticities, so the direction in which a margin outside the range moves the pricing results is not known; (b) an argument from env_spec 5.2 and section 6, labelled arithmetic on assumed values, that signs the effect; (c) keep the signed sentences

## Decision

(a). In 13.5 the 'above' and 'below' tails become unsigned. They say: through the Lerner tie (env_spec 5.2) the simulated store's margins also set its price responses, so its pricing results describe a store whose margins, and with them its elasticities, differ from a US grocer's, and the direction in which that moves them is not known. The 'inside' sentence is unchanged. P30 stays at perishable 0.25 to 0.45 and non-perishable 0.15 to 0.35; D-0107 stands, and the T2.5 parameter file and 13.1 are unchanged. The likely outcome, restated without a sign: 'above', and nearer the run's g_hi row the more SKUs T2.4 sets at the inelastic edge or with the wrong sign. That is not a forecast of how many will be.

## Why

(b) needs an argument that covers clearance, static deviations and rationing together. They pull opposite ways in this store, so any sign would rest on how much of each the arms do, which only runs can show. (c) keeps a sentence that the team's own record contradicts. D-0158's reasons for keeping P30 stand without its sign: P30 is an item-level margin at list, while the comparison is a store-wide realised margin over departments this store does not stock; D-0107's sources support the band; moving it would tune an assumption to the check meant to test it, and it would move every edge SKU's elasticity with an effect on the pricing results that no argument signs; and changing the comparison set now would be a forking path. On the likely sentence: a SKU sits at g_hi exactly when its estimate is inelastic or of the wrong sign (env_spec 5.2), so the share of such SKUs moves the store towards the g_hi row. Whether such estimates dominate is a property of M5's prices, which no one may read before T1.9.

## How we would know it was wrong

The paper states a direction for the effect of the store's margin on the pricing results without a registered analysis that signs it; or a registered analysis of the arms' runs signs it, in which case the sentence still stands and the analysis is reported beside it as exploratory; or a verified source gives US grocery item-level margins at list outside P30's class bands (D-0107's test).
