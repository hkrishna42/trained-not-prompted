# D-0027: T1.2 inclusion rule for the closest-work table, and how sources seen only as abstracts are handled

- Date: 2026-12-23T01:31:15Z
- Actor: literature-scout
- Session: S-0001
- Task: T1.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The novelty search turned up three kinds of near miss: store or business simulators that evaluate only prompted LLMs; RL or LLM-designed policies in ordering-only inventory; RL-trained LLMs in bargaining or sales. It also turned up hackathon spaces and GitHub repositories with no paper. OpenReview single-note and forum pages started returning a browser-verification challenge partway through, so OpenReview-only items (e.g. ReStock, tqhxBIc3hK) could be read only as search-API abstracts.

## Options considered

(a) Table only works that simulate a store with joint pricing and ordering and also train agents; (b) table every 2024+ work that simulates recurring retail or inventory operating decisions and either trains agents or evaluates LLM agents against a rule or oracle, plus artefacts with code that do the same, with each row saying how much was read; adjacent work in a separate list; (c) include abstract-only items in the table as if read.

## Decision

(b). Bargaining, sales-call, pricing-game and customer-service works go to the adjacent list. Artefacts without a paper (Q-Store Gym, llm-business-shocks-sim, SupplyChainBench) are tabled with 'README only' or 'code read, not run'. Abstract-only items are recorded with ./h ref add --verified no and kept out of the table's verdict evidence; the OpenReview challenge was not bypassed.

## Why

Option (a) would have produced an almost empty table and hidden the evidence that settles RQ1 and RQ2 as partly done: prompted-LLM-vs-rule results in store simulators, and live-vs-program comparisons in vending and inventory. Option (c) would let unread tables support a verdict. Under (b) a reviewer can see exactly what each row rests on.

## How we would know it was wrong

A reviewer finds a 2024+ source that trains RL agents and compares them with prompted frontier LLMs in a store simulator with joint pricing and ordering that this rule or these searches missed, or ReStock's full text shows it runs exactly that comparison.
