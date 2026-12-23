# Data licence memo: M5 and the fallbacks (T1.4)

Author: calibration-analyst. Task T1.4.

- Round 1: decision D-0024 and question for Hari **Q-020** (blocks T2.1).
- Round 2, after review `docs/reviews/task-T1.4__integrity-auditor__r1.md`: decision D-0026 (supersedes
  D-0024) and a ledger note to Hari that corrects the reading behind Q-020 (section 7).
- Answers to every review finding: `docs/review_responses/T1.4-round1.md`.

All reading was done on **2026-12-22**, US Eastern time, with no sign-in:

- **Round 1:** 19:59 to 20:10 (2026-12-23, 00:59 to 01:10 UTC).
- **Round 2:** 20:21 to 20:25 (01:21 to 01:25 UTC). The Kaggle rules were read again (sections 7,
  7.C, 8.A to 8.C, A.1, B.1, B.3 to B.5), along with Kaggle's competition documentation, the S9
  paper, the dunnhumby download form and the Dominick's manual (attempted).

Pages were read in a browser pane or by fetching them. **No data set was downloaded**: no Kaggle
account was used and no competition rules were accepted. One file was saved, the M5 Competitors'
Guide (a PDF document, not data, from the organisers' GitHub repository, SHA-256
`f2650a2d…bf17109`). It was read for the published shape of the data and is not committed. The S9
paper was read in Google Drive's in-browser viewer and was not saved.

This memo is a careful reading, not legal advice. Wherever a statement is my reading rather than the
text of a rule, it says so. Hari decides.

## 1. Summary

- **What governs M5.** The terms are the Kaggle competition rules, which are the same for both M5
  tracks. The data tab says "License: Subject to Competition Rules".
  - Rule 7.A: the data may be used "for non-commercial purposes only", academic research and
    education included.
  - Rule 7.B: the data may not be published or redistributed "to any party not participating in the
    Competition".
  - Rule 8.B: anyone who publicly shares code developed in connection with or based on the data is
    deemed to license it under an open-source licence that "in no event limits commercial use" of
    that code "or model containing or depending on" it (full text in section 3).
  - I found no licence from Walmart. The organisers' own copy of the data, on Google Drive, states no
    terms. The organisers' paper (S9) points to Kaggle for the rules.
- **What we may publish.** Section 5 marks each answer as rule text or as my reading.
  - Our code: yes, and under rule 8.B its licence may not limit commercial use. Apache-2.0 (D-0016)
    meets that.
  - Raw data, or derived files that still hold row-level sales: never (7.B).
  - Aggregate figures in the paper: yes in my reading. The rules do not mention aggregates.
  - Fitted parameters: **unresolved**. The rules do not mention parameters. Rule 8.B mentions
    "model[s] ... depending on" competition code, and its relation to the 7.A limit on the data is
    something I cannot resolve. Parameters stay unpublished until Hari answers (D-0026).
- **The largest open point: commercial use.** Rule 7.A rules out commercial use of the data itself.
  It does not say whether things calibrated on the data may be used commercially. Rule 8.B and the
  winner licence A.1 point the other way for code and models. My round-1 sentence that M5 "does not
  fit anything later used commercially" was my reading, not the rule's text.
  - PLAN.md section 1 calls the paper the first step of a larger idea. CLAUDE.md and D-0016 call it a
    startup.
  - Hari decides: Q-020 part 1, as amended by the ledger note in section 7.
- **The fallbacks.** I read seven.
  - Only two allow commercial use: FreshRetailNet-50K (CC BY 4.0, a good fit, but short series in
    normalised units) and UCI Online Retail II (CC BY 4.0, a poor fit).
  - Dominick's is for academic research only, but it contains randomised price experiments, which M5
    lacks.
  - The rest add nothing M5 does not already give.

## 2. Sources read

| # | Source | URL | Access on 2026-12-22 |
|---|---|---|---|
| S1 | M5 Accuracy, Kaggle rules | https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules | Read in full in round 1. Sections 7, 8 and B.1 to B.5 read again in round 2. No sign-in |
| S2 | M5 Accuracy, Kaggle data tab | https://www.kaggle.com/competitions/m5-forecasting-accuracy/data | Description and licence field read. The files themselves need sign-in and acceptance of the rules (not done) |
| S3 | M5 Uncertainty, Kaggle rules | https://www.kaggle.com/competitions/m5-forecasting-uncertainty/rules | Read. Sections 7.A, 7.B, 8.A, 8.B and A.1 are word for word the same as S1 (8.B compared by exact string match in round 2) |
| S4 | Kaggle Terms of Use, effective June 22, 2025 | https://www.kaggle.com/terms | Clauses on content and competitions read |
| S4b | Kaggle competitions documentation | https://www.kaggle.com/docs/competitions | Read in round 2, for review question 3 |
| S5 | Sponsor's M5 page (University of Nicosia) | https://www.unic.ac.cy/iff/research/forecasting/m5-competition/ (redirect from mofc.unic.ac.cy/m5-competition/) | Read. No terms on the page |
| S6 | Organisers' repository, Mcompetitions/M5-methods | https://github.com/Mcompetitions/M5-methods | README read through the GitHub API. Licence field: `null` |
| S7 | Organisers' Google Drive folder, linked from the S6 README | https://drive.google.com/drive/folders/1D6EWdVSaOtrP1LEFh1REjI3vej6iUS_4 | Folder listing only (Dataset, Papers and other folders). No terms text. No data file opened |
| S8 | M5 Competitors' Guide (PDF in S6) | https://github.com/Mcompetitions/M5-methods/blob/master/M5-Competitors-Guide.pdf | Read. No licence text |
| S9 | Makridakis, Spiliotis, Assimakopoulos, "The M5 competition: Background, organization, and implementation", IJF 38(4) 2022, 1325–1336, doi:10.1016/j.ijforecast.2021.07.007 | ScienceDirect (https://www.sciencedirect.com/science/article/pii/S0169207021001187) returns **HTTP 403**. Read instead at the organisers' copy in S7/Papers: https://drive.google.com/file/d/1DVPVmJOSQUQwQPx3MTUlnjwlzaoJdajH/view | **Read in round 2**, 2026-12-22 20:23 EST (01:23 UTC), all 12 pages, in the browser viewer |
| S10 | "Introduction to the M5 forecasting competition Special Issue", IJF 38(4) 2022 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9232271 | Read. No statement about data availability |
| F1–F7 | Fallbacks | see section 6 | see section 6 |

## 3. M5: the governing terms, quoted at the source

**S1, competition-specific terms.**

- The headline line reads "DATA ACCESS AND USE: Competition Use, Academic, Non-Commercial Use". S3
  puts it as "Competition-use, academic and non-commercial use only".
- The sponsor is the University of Nicosia. The rules were last updated on March 24, 2020.
- The Entry Deadline was June 23, 2020, 11:59pm UTC. The End Date was June 30, 2020, 11:59 PM UTC.
- A "Late Submission" button is still on the page.

**S1, rule 7 (definition).** "Competition Data" means the data available from the competition website
for use in the competition, "including any prototype or executable code provided on the Competition
Website".

**S1, rule 7.A (Data Access and Use).** "You may access and use the Competition Data for
non-commercial purposes only, including for participating in the Competition and on Kaggle.com
forums, and for academic research and education." S3 uses the same words.

**S1, rule 7.B (Data Security).** It has two sentences on access and sharing:

1. Participants take reasonable measures to keep the data from "persons who have not formally agreed
   to these Rules".
2. Participants agree "not to transmit, duplicate, publish, redistribute or otherwise provide or make
   available the Competition Data to any party not participating in the Competition".

S3 uses the same words.

**S1, rule 7.C (External Data).** Participants may use other data "to develop and test your models and
Submissions".

**S1, rule 8.A (Private Code Sharing).** This rule defines Competition Code as source or executable
code "developed in connection with or based upon the Competition Data or other source or executable
code relevant to the Competition". It **prohibits** sharing that code privately "during the Competition
Period". (My round-1 text stated this backwards; see the review response.)

**S1, rule 8.B (Public Code Sharing), in full.** S3 has the identical text:

> B. Public Code Sharing. You are permitted to publicly share Competition Code, provided that such
> public sharing does not violate the intellectual property rights of any third party. If you do
> choose to share Competition Code or other such code, you are required to share it on Kaggle.com on
> the discussion forum or kernels associated specifically with the Competition for the benefit of all
> competitors. By so sharing, you are deemed to have licensed the shared code under an Open Source
> Initiative-approved license (see www.opensource.org) that in no event limits commercial use of such
> Competition Code or model containing or depending on such Competition Code.

Unlike 8.A, rule 8.B states no time limit.

**S1, rule 8.C and specific rule A.1.** Both make the same kind of demand. Rule 8.C covers open-source
code used in "the model to generate the Submission". Rule A.1 (Winner License) covers the winning
Submission "and the source code used to generate the Submission". In each case the licence must be one
"that in no event limits commercial use of such code or model containing or depending on such code".

**S1, general rule B.3.** Account holders "have accepted and are subject to the Kaggle Terms of
Service at www.kaggle.com/terms in addition to these Rules" (S4).

**S1, general rules B.1, B.4 and B.5.** These bear on accepting the rules today.

- B.1: "To enter the Competition, you must agree to these Official Competition Rules", which "form a
  binding legal agreement between you and the Competition Sponsor".
- B.4: the Competition Period is defined "For the purposes of Prizes".
- B.5: "To enter the Competition, you must register on the Competition Website prior to the Entry
  Deadline".
- The rules say nothing about accepting them after the deadline.

**S2, data tab.** The licence field reads "Subject to Competition Rules". A visitor who is not signed
in sees "To see this data you need to agree to the competition rules."

**S4b, Kaggle's competition documentation.** It says only: "You must accept the rules before
downloading data or submitting." It says nothing on late acceptance.

**S4, Kaggle Terms of Use.** Content not owned by the user may not be published, distributed or
otherwise exploited without the owner's consent. Competition rules may add further restrictions.

**S5, S6, S8, S9: what the sponsor says about the source.**

- The guide (S8) and the paper (S9) both say the dataset was "generously made available by Walmart".
- No licence for the data appears in the guide (S8), the sponsor's page (S5) or the repository (S6,
  licence `null`). The Drive folder (S7) shows no terms.
- The paper (S9) is itself open access under CC BY 4.0. That licence covers the article, not the
  data.
  - It states no licence for the data.
  - It says the competition's rules "were all made available on Kaggle and the M5 competition's
    website".
  - It says the training data became available to download on the Kaggle platform.
- **I found no licence from Walmart and no post-competition licence from the sponsor.** The only grant
  on record is the Kaggle rules. A copy with no stated terms gives no wider right (D-0024, D-0026).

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

The sponsor's page (S5) and the paper (S9) also give 42,840 series. Nothing here was checked against
data, because none was downloaded.

## 4. What I could not read

- **Walmart's own terms**: none found. If Walmart set terms for the release, I have not seen them.
- **Post-competition terms for the Drive copy (S7)**: none stated. I did not open the data files.
- **Dominick's data manual** (F3):
  - It is a 524-page PDF linked from the landing page. I opened it in the browser pane in round 2, but
    the viewer would not render page text, and the pane could not be scrolled.
  - Reading it would have meant downloading the file, which I did not do.
  - The terms in section 6 are from the landing page only. The auditor reports that the manual's
    introduction repeats the same two terms. I have not checked that myself.
- **IRI / Circana Academic Data Set** (F7): two attempts, both unsuccessful.
  - One search found no public terms page.
  - The INFORMS Marketing Science database page (https://pubsonline.informs.org/page/mksc/online-databases)
    is behind a bot check (HTTP 403, "Just a moment..."). I did not try to get past it.
- Kaggle pages behind sign-in: none of the terms pages needed it. Only the data files do, and
  accepting the rules is Hari's to do (Q-020 part 3).

S9 was listed here in round 1. It has now been read (section 2).

## 5. What we may publish under the M5 terms

Two rules for reading this section:

- The "Source" column says whether an answer is the **rule text** or **my reading**.
- The rules say nothing about aggregates, statistics or parameters, and say the same nothing about
  each. Where this table treats aggregate figures, pooled ranges and item-level parameters
  differently, the line is **my risk judgement**: how close each comes to reproducing the data, and
  how far it could carry M5-derived content into commercial use. No rule draws that line.

| Item | May we publish it? | Source | Basis |
|---|---|---|---|
| Calibration, simulator and analysis code (no data inside) | **Yes** | Rule text (8.B), plus my reading that our code is Competition Code | Rule 8.B permits public sharing of Competition Code. Whoever shares it is "deemed to have licensed" it under an OSI-approved licence that does not limit commercial use of the code "or model containing or depending on" it. Apache-2.0 (D-0016) is such a licence. A corollary, in my reading: if Hari accepts the rules, we could not release the calibration code under a non-commercial licence. Whether 8.B's "also share on Kaggle" clause still binds after 2020-06-30 is open (Q-020 part 4). |
| Aggregate figures and summary statistics in the paper: share of zero days, weekday profiles, dispersion, fit diagnostics, coverage, department-level price variation | **Yes** | My reading. The rules are silent on aggregates | These are results of research on the data, not the data, and academic research is a permitted use (7.A). The organisers themselves ran an IJF special issue on M5 results (S10). |
| Figures or tables that reproduce rows of the data: one item-store's full daily series, a table of SKU-day sales | **No**, unless Hari decides otherwise | Rule text (7.B, "publish ... the Competition Data"), plus my reading that an excerpt reproducing rows is the data | Figures should show aggregates, distributions and fitted-against-held-out summaries. |
| Parameter ranges pooled to department level, reported as figures in the paper for the transfer study | **Yes** | My reading (risk judgement). The rules are equally silent here | It is treated as an aggregate figure: few numbers, no reproduction of the series, and it stays inside the paper. It is listed apart so that Hari can choose it alone (Q-020 option b). |
| Fitted parameters as a file: elasticities, weekday and event multipliers, dispersion, item levels, at item or department level, shipped with the simulator | **Unresolved. Not published until Hari answers** (D-0026) | The rules do not mention parameters. Rule 8.B mentions "model containing or depending on such Competition Code". How 8.B and 7.A interact here, I cannot resolve | See "Rule 8.B, models and the 7.A limit" below this table. |
| Raw M5 files | **Never** | Rule text (7.B); D-0007 | `data/raw/*` is git-ignored. |
| Derived files that keep row-level M5 sales: filtered panels, cleaned subsets, SKU-day tables, or simulator worlds that replay real series | **Never** | Rule text (7.B), plus my reading that these are the Competition Data in another form | **`data/derived/` is not git-ignored**, the repository is public (D-0020) and every commit publishes. Noted to the lead in the ledger for T2.1 and T2.4. |
| Simulated demand drawn from fitted parameters | Labelled simulated. Follows the fitted-parameter answer | My reading | It is not the Competition Data. But a simulator that ships M5-fitted parameters ships those parameters. |
| Commercial use of the **data itself**: re-fitting on M5 for a product, client work or paid demonstrations | **No** | Rule text (7.A, "non-commercial purposes only") | Q-020 part 1. |
| Commercial use of **things calibrated on the data**: the simulator, its parameters, trained policies | **Unresolved** | My reading only. Rule 7.A restricts use of the Competition Data and says nothing about things built from it. Rules 8.B and A.1 point the other way for code and models | Round 1 marked this "No, rule 7.A". That went beyond the text. See below and Q-020 part 1 as amended. |

### Rule 8.B, models and the 7.A limit

This section is my reading. I cannot resolve the point.

**What the text does.** Rule 8.B is a licence that the person sharing code is deemed to grant on that
code. The licence must not limit commercial use of the code "or model containing or depending on" it.
Rule A.1 asks the same of winners: their winning models were built on the Competition Data, yet must be
licensed without commercial limits. Rule 8.C asks the same of open-source code used in a submission's
model.

**What the text does not do.**

- Rule 8.B grants no right in the Competition Data, and 7.A and 7.B still govern the data.
- It does not say whether a file of fitted parameters is a "model".
- It does not say whether a model fitted on the data is still "use" of the data under 7.A when someone
  else uses it later.

**Two readings the text allows:**

- **Reading 1.** Rule 8.B governs only the licence on our code. A fitted-parameter file is derived from
  the data, not code. It is a product of use that 7.A limits to non-commercial purposes, so at most it
  could be published for non-commercial reuse.
- **Reading 2.** The rules expect models built on the data to be licensed for commercial use: A.1
  requires it of winners, and 8.B deems it for shared code and models depending on it. On that reading
  the sponsor did not mean 7.A to reach such models. A parameter file published with our calibration
  code would be a "model ... depending on such Competition Code", and would be deemed licensed for
  commercial use whatever note we attach.

**What follows under either reading:**

- Our public code must carry an OSI licence with no commercial limit. It already will (Apache-2.0).
- Q-020 option (c) assumed a fitted-parameter file could carry "a note that it derives from
  non-commercial data". Under reading 2 that note may have no force. Option (c) is therefore less safe
  than round 1 presented it.
- Options (a) and (b) do not depend on which reading is right. That, not the claim that the rules are
  silent, is now the reason the memo still recommends (a) plus (b).
- The commercial question (Q-020 part 1) is no longer one-sided:
  - commercial use of the data itself is outside 7.A;
  - whether an M5-calibrated simulator may later be used commercially is not settled by the text.
- Hari, perhaps with counsel or with an answer from the sponsor, decides. Writing to the sponsor would
  be a message sent on Hari's behalf, so only he can do it.

### Accepting the rules in 2026 (review question 3)

- **Rule 7.B** speaks of "any party not participating in the Competition".
- **Rule B.5** says that "to enter the Competition" one must register "prior to the Entry Deadline",
  June 23, 2020.
- **Rule B.4** defines the Competition Period "for the purposes of Prizes".
- **No text in S1, S3, S4 or S4b** addresses accepting the rules after the deadline through Late
  Submission. Nothing says whether someone who does so is "participating", or whether the 7.A grant
  attaches to them.
- **In practice,** Kaggle still offers acceptance and the download (S2), and S4b says acceptance comes
  before download. That is the only route to a grant on record.

Whether Hari's acceptance in 2026 gives him the 7.A rights is supported by the fact that Kaggle offers
it and undercut by B.5's deadline. The text does not settle it. It is added to Q-020 part 3 by the
ledger note in section 7.

**What this means for reproduction.** If fitted parameters are not published, a reader rebuilds the
simulator's worlds by downloading M5 under the Kaggle rules and running our calibration code. PLAN.md
already plans for that: its acceptance condition is "`./h check --strict --deep` clean on a fresh clone
with the data fetched".

## 6. Fallback data sets, read the same way

| # | Data set and source | Terms at the source (read 2026-12-22) | Commercial use | Redistribution | Fit for our calibration |
|---|---|---|---|---|---|
| F1 | **FreshRetailNet-50K** (Dingdong-Inc), https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K, arXiv:2505.16319 | The card's licence tag is `cc-by-4.0`, and its "License/Terms of Use" section names CC BY 4.0. The card also says it "is ready for commercial/non-commercial use". It adds that "the user is responsible for checking if the dataset license is fit for the intended purpose". It is not gated (Hugging Face API). It is version 1.0 of 05/08/2025, and the card was modified on 2026-10-09. | Yes, with attribution | Yes, with attribution | **Good fit for censoring, weak for levels and price.** It has 50,000 store-product series of 90 days, from 898 stores in 18 cities, covering 865 perishable SKUs, with hourly sales. The hourly stock status records stockouts directly (the card puts organic stockouts at about 20%). But sales are "after global normalization (Multiplied by a specific coefficient)", so absolute unit levels are unknown. Price comes only as a discount rate, not a price. 90 days is shorter than our 180-day episode. |
| F2 | **Corporación Favorita Grocery Sales Forecasting** (Kaggle), https://www.kaggle.com/competitions/favorita-grocery-sales-forecasting/rules and /data | Rule 7.A: competition use, Kaggle forums, "academic research and education, and other non-commercial purposes". Rule 7.B forbids redistribution, and adds that taking part grants no licence or ownership in the data. The data tab reads "License: Subject to Competition Rules". The sponsor is Corporación Favorita C.A. | No | No | **Weaker than M5.** The data are daily item-store unit sales in Ecuador, with a promotion flag but **no price field**. Zero-sales rows are omitted, and the data tab says there is no information on whether items were in stock. |
| F3 | **Dominick's Finer Foods** (Kilts Center, Chicago Booth), https://www.chicagobooth.edu/research/kilts/research-data/dominicks | "These data are for academic research purposes only." Users must acknowledge the Kilts Center at Chicago Booth in their working papers and publications. The page says nothing on redistribution or commercial use beyond that sentence. I did not read the data manual (section 4). | No (academic only) | Not stated | **Good complement for price response.** The page describes randomised experiments in more than 25 categories across the 100-store chain. Its weekly UPC-store movement files hold price, units sold, profit margin and deal code. The data are weekly, not daily, from the 1990s. The page states the span inconsistently ("more than seven years", "approximately nine years", "over five years"). |
| F4 | **dunnhumby Source Files**, mainly "Breakfast at the Frat", https://www.dunnhumby.com/source-files/ | The page's "Source Files terms of use" link goes to the general site terms, https://www.dunnhumby.com/terms-and-conditions/. Those allow a single copy of material "used solely for research, personal or non-commercial purposes", provided the material "is not modified or altered in anyway". All other rights are reserved. **Each download form carries a checkbox labelled "I have read and agree to the" terms of use** (32 checkboxes on the page, read in round 2). Downloading is therefore an acceptance, as on Kaggle, and it is Hari's to give. | No | No | **Weak.** The page describes 156 weeks of sales and promotion data in four categories, with base and shelf price, so the data are weekly. The "not modified" condition sits awkwardly with any analysis that transforms the data. Hari would need to accept that reading. |
| F5 | **Store Sales – Time Series Forecasting** (Kaggle, built on Favorita data), https://www.kaggle.com/competitions/store-sales-time-series-forecasting/rules and /data | "DATA ACCESS AND USE: Competition Use and Academic, Non-Commercial Use Only". Rules 7.A and 7.B match M5. The data tab reads "License: Subject to Competition Rules". | No | No | **Poor.** Sales are per product family per store, not per SKU, with no prices. |
| F6 | **UCI Online Retail II**, https://archive.ics.uci.edu/dataset/502/online+retail+ii, doi:10.24432/C5CG6D | "This dataset is licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) license." | Yes, with attribution | Yes, with attribution | **Poor.** These are transactions of a UK non-store online retailer of gift-ware, many of its customers wholesalers, from 01/12/2009 to 09/12/2011. There is a unit price, but it is not grocery and has no perishables. |
| F7 | **IRI / Circana Academic Data Set** | **Not read.** Two attempts (section 4). It appears to be licensed by agreement through IRI, and I have not verified that. | Unknown | Unknown | Not assessed. |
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

### Q-020 as filed in round 1 (blocks T2.1)

Its text cannot be edited. In short:

1. Is this project non-commercial academic research under the M5 rules (7.A), given that PLAN.md calls
   the paper the first step of a startup idea?
2. Fitted parameters: which option?
   - (a) publish none; users fetch M5 under the rules and rerun our calibration code;
   - (b) publish pooled department-level ranges as aggregate figures in the paper;
   - (c) also publish a fitted-parameter file, with a note that it derives from non-commercial data.

   Recommendation: (a) plus (b).
3. Will Hari accept the Kaggle rules himself, on his own account, for T2.1?
4. Rule 8.B: post a link to the released code in the M5 Kaggle forum, or not?

### Correction recorded in round 2

A ledger note (`./h note --task T1.4`, actor calibration-analyst, event 254, 2026-12-23T01:27:29Z)
amends Q-020. Hari should read it
before answering. What it changes:

- **Part 2.** Q-020 rested on the rules being "silent" on derived parameters. They are not silent on
  models. Rule 8.B (quoted in full in section 3) deems publicly shared competition code licensed with
  no limit on commercial use of the code "or model containing or depending on" it. Rule A.1 says the
  same for winners' models. A fitted-parameter file published with our code may count as such a model.
  If it does, option (c)'s non-commercial note may have no force.
  - The recommendation is still (a) plus (b), because neither depends on how 8.B and 7.A interact.
- **Part 1.** Rule 7.A bars commercial use of the data itself. Whether the simulator and parameters
  calibrated on it may later be used commercially is not settled by the text, and 8.B and A.1 point
  towards yes for models. The round-1 framing ("M5 is the wrong source" for any commercial use) was my
  reading, not the rule's text.
- **Part 3.** Rule B.5 required entry before June 23, 2020. No text says whether accepting the rules
  in 2026 through Late Submission makes Hari "participating" under 7.B, or gives him the 7.A rights.
  Kaggle still offers it, and it is the only route to a grant on record.
- **Part 4.** Unchanged, but now quoted in full: 8.B says the sharer is "required to share it on
  Kaggle.com on the discussion forum or kernels associated specifically with the Competition". It
  states no end date, unlike 8.A.
