# D-0123: T2.5: the M5 retailer's own consolidated gross profit rate for fiscal years ended January 2012 to January 2017 (24.3 to 24.9 percent) joins protocol 13.5's margin set before T2.4's first M5 read; the bounds stay 0.214 and 0.277

- Date: 2026-12-24T01:14:45Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T2.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 13.5 (D-0117) and 10.10: if calibration-analyst records a verified ref giving the M5 retailer's own reported gross profit rate for fiscal years in 2011 to 2016, a decision before T2.4's first run that reads M5 sales adds those values to the margin set, whose bounds are then its lowest and highest values; nothing is added later. The M5 retailer is Walmart (m5guide2020; docs/data_licence_memo.md). T2.1 and T2.4 are todo: no M5 data acquired or read. Verified today (refs walmart2013ars, walmart2016ars, walmart2017ars, the Exhibit 13 annual reports of three 10-K filings on SEC EDGAR): Walmart's fiscal year ends 31 January; the Five-Year Financial Summary row 'Gross profit margin' and the MD&A row 'Gross profit rate' (gross profit as a percentage of net sales) give, as last presented, FY2012 24.5 (walmart2016ars), FY2013 24.3, FY2014 24.3, FY2015 24.3, FY2016 24.6, FY2017 24.9 (walmart2017ars); FY2011 24.8, and FY2013 as first reported 24.4 (walmart2013ars). These are consolidated (Walmart U.S., International, Sam's Club, all departments). The Walmart U.S. segment's level is not published in any of the three: only changes in basis points. Note 1 (the definition of cost of sales) was not read. Current set: Census ARTS rows 16 and 34, 2011-2016, bounds 0.214 and 0.277.

## Options considered

(a) add nothing: the consolidated rate includes International and Sam's Club and all departments; (b) add the fiscal years ended January 2012 to January 2017, each of which has 11 of its 12 months in calendar 2011 to 2016, as last presented (FY2012 from walmart2016ars, FY2013 to FY2017 from walmart2017ars); (c) add the fiscal years labelled 2011 to 2016 (ended January 2011 to January 2016); (d) add each year as first reported in its own annual report

## Decision

(b). The margin set becomes Census rows 16 and 34 plus 0.245, 0.243, 0.243, 0.243, 0.246, 0.249 (Walmart consolidated, FY2012 to FY2017). Its lowest and highest values stay 0.214 and 0.277 (arithmetic: every added value lies between them), so RGM's bounds and 13.5's three sentences are unchanged. No parameter value changes. The paper may say, beside the margin sentence, that the M5 retailer's own consolidated gross profit rate was 24.3 to 24.9 percent in those years, with the caveats that it is consolidated and store-wide.

## Why

The protocol allows exactly this addition, and only now. Consolidated is the only level the retailer publishes, so (a) would leave out the one source on the store's own retailer for want of a better one that does not exist. (b) matches the Census calendar years 2011 to 2016 one for one, and the latest presentation puts every year on one basis (FY2013 was restated from 24.4 to 24.3). Under (c) or (d) the bounds would also be 0.214 and 0.277 (24.8 and 24.4 lie inside), so the choice among (b), (c) and (d) cannot move any outcome, and it is made before any M5 sales or simulated margin exist.

## How we would know it was wrong

A reviewer reads 'fiscal years in 2011 to 2016' as the years labelled FY2011 to FY2016 (the bounds are unchanged, but the recorded set should then show FY2011 24.8 instead of FY2017 24.9); or Walmart's Note 1 shows that its cost of sales includes costs the simulator's cogs does not (transport, warehousing), so its rate is not comparable to RGM, in which case the paper says so beside the sentence; or a Walmart U.S. segment gross profit rate level for these years is found.
