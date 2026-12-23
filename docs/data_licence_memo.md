# Data licence memo: M5 and the fallbacks (T1.4)

Author: calibration-analyst. Task T1.4. Decision D-0024. Question for Hari: **Q-020** (blocks T2.1).

All pages were read on **2026-12-22**, US Eastern time, between 19:59 and 20:10 (2026-12-23, 00:59 to
01:10 UTC). They were read in a browser pane or by fetching the page, with no sign-in. **No data set was
downloaded**: no Kaggle account was used and no competition rules were accepted. The one file saved
was the M5 Competitors' Guide (a PDF document, not data, from the organisers' GitHub repository,
SHA-256 `f2650a2d…bf17109`). It was read for the published shape of the data and is not committed.

This memo is a careful reading, not legal advice. Hari decides.

## 1. Summary

- **What governs M5.** The terms are the Kaggle competition rules, which are the same for both M5
  tracks. The data tab says "License: Subject to Competition Rules". Under rule 7.A the data may be
  used for non-commercial purposes only, academic research included. Under rule 7.B it may not be
  published or redistributed to anyone who has not accepted the rules. I found no licence issued by
  Walmart. The organisers' own copy of the data, on Google Drive, states no terms.
- **What we may publish, as I read it:**
  - our code: yes;
  - aggregate figures and summary statistics in the paper: yes, as academic research, with no
    row-level data;
  - raw data, or derived files that still hold row-level sales: never;
  - fitted parameters: the terms are silent. D-0007 publishes them only if the terms allow it, and
    silence is not allowance, so they stay unpublished until Hari answers Q-020 (D-0024).
- **The largest open point: commercial use.** The terms rule out commercial use. PLAN.md section 1
  calls the paper the first step of a larger idea. CLAUDE.md and D-0016 call it a startup. M5 fits a
  non-commercial academic paper. It does not fit anything later used commercially. Hari decides
  (Q-020 part 1).
- **The fallbacks.** I read seven. Only two allow commercial use: FreshRetailNet-50K (CC BY 4.0, a
  good fit, but short series in normalised units) and UCI Online Retail II (CC BY 4.0, a poor fit).
  Dominick's is for academic research only, but it contains randomised price experiments, which M5
  lacks. The rest add nothing M5 does not already give.

## 2. Sources read

| # | Source | URL | Access on 2026-12-22 |
|---|---|---|---|
| S1 | M5 Accuracy, Kaggle rules | https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules | Read in full, no sign-in |
| S2 | M5 Accuracy, Kaggle data tab | https://www.kaggle.com/competitions/m5-forecasting-accuracy/data | Description and licence field read. The files themselves need sign-in and acceptance of the rules (not done) |
| S3 | M5 Uncertainty, Kaggle rules | https://www.kaggle.com/competitions/m5-forecasting-uncertainty/rules | Read. Sections 7.A and 7.B checked against S1 |
| S4 | Kaggle Terms of Use, effective June 22, 2025 | https://www.kaggle.com/terms | Clauses on content and competitions read |
| S5 | Sponsor's M5 page (University of Nicosia) | https://www.unic.ac.cy/iff/research/forecasting/m5-competition/ (redirect from mofc.unic.ac.cy/m5-competition/) | Read. No terms on the page |
| S6 | Organisers' repository, Mcompetitions/M5-methods | https://github.com/Mcompetitions/M5-methods | README read through the GitHub API. Licence field: `null` |
| S7 | Organisers' Google Drive folder, linked from the S6 README | https://drive.google.com/drive/folders/1D6EWdVSaOtrP1LEFh1REjI3vej6iUS_4 | Folder listing only. It has a "Dataset" folder. No terms text. Nothing opened or downloaded |
| S8 | M5 Competitors' Guide (PDF in S6) | https://github.com/Mcompetitions/M5-methods/blob/master/M5-Competitors-Guide.pdf | Read. No licence text |
| S9 | Makridakis, Spiliotis, Assimakopoulos, "The M5 competition: Background, organization, and implementation", IJF 38(4) 2022, doi:10.1016/j.ijforecast.2021.07.007 | https://www.sciencedirect.com/science/article/pii/S0169207021001187 | **Not read: HTTP 403** |
| S10 | "Introduction to the M5 forecasting competition Special Issue", IJF 38(4) 2022 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9232271 | Read. No statement about data availability |
| F1–F7 | Fallbacks | see section 6 | see section 6 |

## 3. M5: the governing terms, quoted at the source

**S1, competition-specific terms.** The headline line reads "DATA ACCESS AND USE: Competition Use,
Academic, Non-Commercial Use". S3 puts the same thing as "Competition-use, academic and
non-commercial use only". The sponsor is the University of Nicosia. The rules were last updated on
March 24, 2020. The competition ended on June 30, 2020, and late submissions are still open.

**S1, rule 7.A (Data Access and Use).** The data may be used "for non-commercial purposes only,
including" competition use, the Kaggle forums, "and for academic research and education". S3 uses the
same words.

**S1, rule 7.B (Data Security).** Participants agree "not to transmit, duplicate, publish, redistribute
or otherwise provide or make available the Competition Data" to anyone not taking part in the
competition. They also agree to take reasonable steps against access by people who have not accepted
the rules. S3 uses the same words.

**S1, rule 7 (definition).** "Competition Data" means the data available from the competition website
for use in the competition. The rules say nothing about statistics, models or parameters derived from
the data.

**S1, rule 8.B (Public Code Sharing).** Anyone who shares competition code publicly is "deemed to have
licensed the shared code under an Open Source Initiative-approved license". That licence may not limit
commercial use. The same rule says such code must also be shared on Kaggle. Rule 8.A defines
competition code as code developed in connection with, or based on, the competition data. Rule 8.A
limits private sharing to the competition period. Rule 8.B states no time limit.

**S1, rule 3.** Kaggle account holders are also bound by the Kaggle Terms of Use (S4).

**S2, data tab.** The licence field reads "Subject to Competition Rules". A visitor who is not signed
in sees "To see this data you need to agree to the competition rules."

**S4, Kaggle Terms of Use.** Content not owned by the user may not be published, distributed or
otherwise exploited without the owner's consent. Competition rules may add further restrictions.

**S5, S6, S8: what the sponsor says about the source.** The guide (S8) says the dataset was "generously
made available by Walmart". Neither the guide, the sponsor's page (S5) nor the repository (S6) states
any licence. The repository's licence field is `null`. The Drive folder (S7) shows no terms. **I found
no licence from Walmart and no post-competition licence from the sponsor.** The only grant on record
is the Kaggle rules. A copy with no stated terms gives no wider right (D-0024).

### Published shape of the data (for T2.1 to check what arrives against)

From the guide (S8, "The dataset"):

- 3,049 products, in 3 categories (Hobbies, Foods, Household) and 7 departments;
- 10 stores in 3 states (CA, TX, WI);
- 30,490 product-store series at the bottom level and 42,840 series at all levels;
- dates from 2011-01-29 to 2016-06-19, a history of 1,941 days in the final training file (in the PDF
  text the footnote marker is fused into the number, which reads "1,9412");
- prices are weekly, and a missing price means the item was not sold that week. That matters for
  separating delisting from stockout.

From S2, the Kaggle file list:

- five CSV files, 450.47 MB in all: `calendar.csv`, `sell_prices.csv`, `sales_train_validation.csv`
  (d_1 to d_1913), `sales_train_evaluation.csv` (d_1 to d_1941) and `sample_submission.csv`;
- the guide names a single `sales_train.csv` instead. T2.1 should check against the Kaggle file list.

The sponsor's page (S5) also gives 42,840 series. Nothing here was checked against data, because none
was downloaded.

## 4. What I could not read

- **S9** (the organisers' IJF paper on M5's background and data): HTTP 403 from ScienceDirect. I have
  not paraphrased it from memory. It is a description of the data, not the terms, so it does not
  change section 3.
- **Walmart's own terms**: none found. If Walmart set terms for the release, I have not seen them.
- **Post-competition terms for the Drive copy (S7)**: none stated. I did not open the folder's files.
- **Dominick's data manual** (F3): not read. The terms in section 6 are from the landing page only.
- **IRI / Circana Academic Data Set** (F7): one search found no public terms page.
- Kaggle pages behind sign-in: none of the terms pages needed it. Only the data files do, and
  accepting the rules is Hari's to do (Q-020 part 3).

## 5. What we may publish under the M5 terms

This is my reading of section 3. Where the terms are silent, I say so and do not fill the gap.

| Item | May we publish it? | Basis |
|---|---|---|
| Calibration code, simulator code, analysis code (no data inside) | **Yes** | Rules 7.A and 7.B restrict the data, not code we write. Rule 8.B requires publicly shared code to carry an OSI licence that does not limit commercial use, and Apache-2.0 (D-0016) is one. Rule 8.B's "also share on Kaggle" clause may or may not still bind after 2020-06-30 (Q-020 part 4). |
| Aggregate figures and summary statistics in the paper: share of zero days, weekday profiles, dispersion, fit diagnostics, coverage, department-level price variation | **Yes**, as academic research (7.A) | These are results of research on the data, not the data. The organisers themselves ran an IJF special issue on M5 results (S10). The conditions follow in the next row. |
| Figures or tables that reproduce rows of the data: one item-store's full daily series, a table of SKU-day sales | **No**, unless Hari decides otherwise | Rule 7.B. An excerpt that reproduces rows is the Competition Data. Figures should show aggregates, distributions and fitted-against-held-out summaries. |
| Fitted parameters: elasticities, weekday and event multipliers, dispersion, item levels, at item or department level | **The terms are silent. Not published until Hari answers Q-020** | They are not the Competition Data, and a small set of parameters cannot rebuild the series. But they are derived from data we hold for non-commercial use only. Publishing them in an Apache-2.0 repository would invite commercial reuse that our own grant does not cover. D-0007's test ("only if the terms allow it") is not met by silence (D-0024). |
| Parameter ranges pooled to department level, reported as figures in the paper for the transfer study | **Yes, in my reading** (same basis as aggregate figures) | It counts as an aggregate figure. It is listed apart from the row above so that Hari can choose it alone (Q-020 option b). |
| Raw M5 files | **Never** | Rule 7.B; D-0007. `data/raw/*` is git-ignored. |
| Derived files that keep row-level M5 sales: filtered panels, cleaned subsets, SKU-day tables, or simulator worlds that replay real series | **Never** | They are the Competition Data in another form (7.B). **`data/derived/` is not git-ignored**, the repository is public (D-0020) and every commit publishes. Noted to the lead in the ledger for T2.1 and T2.4. |
| Simulated demand drawn from fitted parameters | Labelled simulated. Whether it may be published depends on the fitted-parameter answer | It is not the Competition Data. But a simulator that ships M5-fitted parameters ships those parameters. |
| Any commercial use of the data, or of anything calibrated on it: a product, client work, paid demonstrations | **No** | Rule 7.A, "non-commercial purposes only". Q-020 part 1. |

What this means for reproduction: if fitted parameters are not published, a reader rebuilds the
simulator's worlds by downloading M5 under the Kaggle rules and running our calibration code. PLAN.md
already plans for that: its acceptance condition is "`./h check --strict --deep` clean on a fresh clone
with the data fetched".

## 6. Fallback data sets, read the same way

| # | Data set and source | Terms at the source (read 2026-12-22) | Commercial use | Redistribution | Fit for our calibration |
|---|---|---|---|---|---|
| F1 | **FreshRetailNet-50K** (Dingdong-Inc), https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K, arXiv:2505.16319 | The card's licence tag is `cc-by-4.0`, and its "License/Terms of Use" section names CC BY 4.0. The card also says it "is ready for commercial/non-commercial use". It is not gated (Hugging Face API). It is version 1.0 of 05/08/2025, and the card was modified on 2026-10-09. | Yes, with attribution | Yes, with attribution | **Good fit for censoring, weak for levels and price.** It has 50,000 store-product series of 90 days, from 898 stores in 18 cities, covering 865 perishable SKUs, with hourly sales. The hourly stock status records stockouts directly (the card puts organic stockouts at about 20%). But sales are "after global normalization (Multiplied by a specific coefficient)", so absolute unit levels are unknown. Price comes only as a discount rate, not a price. 90 days is shorter than our 180-day episode. |
| F2 | **Corporación Favorita Grocery Sales Forecasting** (Kaggle), https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/rules and /data | Rule 7.A: competition use, Kaggle forums, "academic research and education, and other non-commercial purposes". Rule 7.B forbids redistribution, and adds that taking part grants no licence or ownership in the data. The data tab reads "License: Subject to Competition Rules". The sponsor is Corporación Favorita C.A. | No | No | **Weaker than M5.** The data are daily item-store unit sales in Ecuador, with a promotion flag but **no price field**. Zero-sales rows are omitted, and the data tab says there is no information on whether items were in stock. |
| F3 | **Dominick's Finer Foods** (Kilts Center, Chicago Booth), https://www.chicagobooth.edu/research/kilts/research-data/dominicks | "These data are for academic research purposes only." Users must acknowledge the Kilts Center at Chicago Booth in their working papers and publications. The page says nothing on redistribution or commercial use beyond that sentence. The data manual was not read. | No (academic only) | Not stated | **Good complement for price response.** The page describes randomised experiments in more than 25 categories across the 100-store chain. Its weekly UPC-store movement files hold price, units sold, profit margin and deal code. The data are weekly, not daily, from the 1990s. The page states the span inconsistently ("more than seven years", "approximately nine years", "over five years"). |
| F4 | **dunnhumby Source Files**, mainly "Breakfast at the Frat", https://www.dunnhumby.com/source-files/ | The page's "Source Files terms of use" link goes to the general site terms, https://www.dunnhumby.com/terms-and-conditions/. Those allow a single copy of material "used solely for research, personal or non-commercial purposes", provided the material "is not modified or altered in anyway". All other rights are reserved. | No | No | **Weak.** The page describes 156 weeks of sales and promotion data in four categories, with base and shelf price, so the data are weekly. The "not modified" condition sits awkwardly with any analysis that transforms the data. Hari would need to accept that reading. |
| F5 | **Store Sales – Time Series Forecasting** (Kaggle, built on Favorita data), https://www.kaggle.com/competitions/store-sales-time-series-forecasting/rules and /data | "DATA ACCESS AND USE: Competition Use and Academic, Non-Commercial Use Only". Rules 7.A and 7.B match M5. The data tab reads "License: Subject to Competition Rules". | No | No | **Poor.** Sales are per product family per store, not per SKU, with no prices. |
| F6 | **UCI Online Retail II**, https://archive.ics.uci.edu/dataset/502/online+retail+ii, doi:10.24432/C5CG6D | "This dataset is licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) license." | Yes, with attribution | Yes, with attribution | **Poor.** These are transactions of a UK non-store online retailer of gift-ware, many of its customers wholesalers, from 01/12/2009 to 09/12/2011. There is a unit price, but it is not grocery and has no perishables. |
| F7 | **IRI / Circana Academic Data Set** | **Not read.** One search found no public terms page. It appears to be licensed by agreement, and I have not verified that. | Unknown | Unknown | Not assessed. |
| — | **Rossmann Store Sales** (Kaggle), https://www.kaggle.com/competitions/rossmann-store-sales/rules | The data may be used "solely for the purpose and duration of the Competition". Redistribution is forbidden. | No | No | **Not usable.** The competition is over, and the data are store-level, not SKU-level. |

What the fallbacks say about the choice:

- **If the work is non-commercial academic research,** M5 remains the best single source. It has
  daily SKU-store sales with weekly prices, events and benefit days.
- **FreshRetailNet-50K could be added for censoring.** Its stockout records could bound how much a
  run of zeros is lost demand. That bound would be carried as a range, not presented as an M5
  calibration.
- **Dominick's could be added for the elasticity range.** Its randomised price experiments could
  inform the range handed to the transfer study, which M5's weak price variation cannot. That use is
  academic only and must be acknowledged.
- **If any commercial use is intended,** only F1 and F6 allow it. F6 is a poor fit. F1 alone would
  calibrate shape and censoring but not absolute levels or price elasticity. Levels and elasticity
  would then be assumptions with ranges. A switch of that kind is Hari's decision, recorded with a
  superseding decision, not something calibration does quietly.

None of this replaces real data with generated data. If no source fits what Hari decides, T2.1 is
blocked.

## 7. The question for Hari

Filed as **Q-020**, which blocks T2.1. Its text, in short:

1. Is this project non-commercial academic research under the M5 rules (7.A), given that PLAN.md calls
   the paper the first step of a startup idea? If the M5-calibrated simulator or its parameters are to
   be used commercially at any point, M5 is the wrong source, and F1 is the only fallback read that
   fits.
2. Fitted parameters: the rules are silent, so D-0007 keeps them unpublished until you choose:
   - (a) publish none; users fetch M5 under the rules and rerun our calibration code;
   - (b) publish pooled department-level ranges as aggregate figures in the paper;
   - (c) also publish a fitted-parameter file, with a note that it derives from non-commercial data.

   I recommend (a) plus (b).
3. Downloading M5 needs a signed-in Kaggle account that accepts the rules, which is a binding
   agreement, and agents may not accept terms. Will you accept them yourself, on your own account, for
   T2.1?
4. Rule 8.B: should we post a link to the released code in the M5 Kaggle forum, or do you read that
   clause as having lapsed when the competition closed?
