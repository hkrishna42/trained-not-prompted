"""The analyses that read single products: S10 to S14 of protocol 7.5 with 5.6's figures, both of 5.4's lists of what the gap D is made of, and the
bound of one SKU (D-0345, point 4). analysis/confirm.py's main calls add(res, c) in the run that makes the confirmatory tests.

The expected answers are in docs/review_responses/T3.7e-expected.md, and "E n" is a row of its section 13. Which episodes count is
analysis/records.py's. Every score, test and interval is analysis/confirm.py's, on another profit: that of some of the items, or re-scored. 7.3's summaries,
5.4's small gaps, 5.5's price label and which episodes on development worlds count are analysis/describe.py's.

What may be public is decided in one place, Page.put, with the rules above it. The rest goes into blobs/closed.json of the run's own folder.

What this code cannot see, and a person checks before a run of it is cited:
  - that nobody can narrow down an item's fitted values from the open files. Q-042, which Hari has signed (event 4716), promises a trial of that on a constructed
    store before an open file with a figure of a group of fewer than ten items is committed (event 3459);
  - that the run's figures of such groups and those of an earlier run, made before some episodes were repaired, are not both public (event 5073);
  - that the runs named by `pto_cases` and `exact_pricing_share` repeat the frozen work (7.1, X8), and that a decision named there says that the work
    cannot be repeated;
  - that a caller of made_of on runs that are not official says so beside the figures.
"""
import json
import re
from collections import Counter
from copy import copy
from dataclasses import replace
from typing import NamedTuple

import numpy as np

from analysis import confirm as A
from analysis import describe
from analysis import records as R
from experiments.evaluate import CLASSES, TRAJECTORY, shelf_class
from storegym.world import EDGE, LIST, SOURCES, VARIANTS, true_shelf

DAYS = TRAJECTORY  # what a trajectory file has to hold (5.1)
FIVE = ("naive", "heuristic", "oracle", "oracle-list", "hindsight")  # the arms whose runs write by_sku.jsonl (5.1)
SOURCE = {x: "edge" if x in EDGE else x for x in SOURCES}
GROUPS, WHOLE = tuple(dict.fromkeys(SOURCE.values())), "whole store"  # data, weak, edge
KINDS = ("exact", "restricted", "age-blind", "base-stock", "age-aware")  # 4.5's kinds of plan, by the start of the planner's own name for one
BOTH = "age-aware and base-stock"  # the two order-up-to kinds together
SCORES = {"lost_sale_penalty 0.5": {"pi_L": 0.5}, "terminal_value 0.5": {"v_T": 0.5}}  # S12: P44's range end and P46's lower end
TEST, DEV = "test pairs", "development worlds"
NS_H, RAW = A.How("NS_h", scale="NS_h"), A.How("raw", scale="raw")
ORDER = "21345"  # 7.5's table: H2, H1, H3, H4 and H5 (D-0437)

# The protocol's own sentences, 5.4, 5.6, 7.5 and 8.4. A test holds each against the text's file.
SAYS = {
    "5.4 kinds": "A score of 1 means as good as a planner that knows each item's true demand and cost parameters. It does not mean optimal. On {items} of the items "
                 "on the test pairs, which gave {gap} of the naive-to-oracle gap, that planner played an order-up-to rule with expiry-triggered markdowns, the same "
                 "kind of rule as our tuned heuristic, set with the true parameters.",
    "5.4 never": "A score of 1 means as good as a planner that knows each item's true demand and cost parameters. It does not mean optimal. That planner may also "
                 "play an order-up-to rule with expiry-triggered markdowns, the same kind of rule as our tuned heuristic, set with the true parameters. On the test "
                 "pairs it chose no such rule at the start of an episode.",
    "5.4 items": "On the test pairs, {loss} of the naive-to-oracle gap came from items on which the naive rule lost money, and {three} from three of the fifty "
                 "items. The naive rule re-orders every unit it writes off, so on short-lived items it keeps buying stock that spoils. To that extent, a score "
                 "between 0 and 1 is a measure of not doing that.",
    "5.6": "Where oracle plays the age-aware rule, it prices by one static price and markdowns of at most two grid steps. There PS holds what that rule's pricing "
           "earns, not what a full price plan would.",
    "8.4": "Where the shares by kind of plan change along the levels, part of a change in D can be the planner's and not the shift's.",
    "S12": "The anchors are re-scored, not re-planned: the oracle planned for π_L = 0 and v_T = 1, so under these scores it is no longer the reference planner's "
           "best effort.",
    "S13": "A policy that set each SKU at its best static grid price would gain about {gain} of the naive-to-oracle gap over list prices on these test pairs, with "
           "stock not limiting (range {range}), computed from the worlds' true parameters. Class H* cannot learn that gain, by construction (4.10). C2.1's "
           "difference was {difference}.",
    "S14": "We compared pto with the exact optimum on 20 single-product cases that the reviewer set after its code was final, with the true demand parameters given. "
           "It missed the standard fixed beforehand, a mean of at least 0.97 and at least 0.95 of the optimum in every case. The mean over the 19 cases worth "
           "stocking was {mean}, but three fell short, at {case_1}, {case_2} and {case_18}. They are the only three with both very erratic demand (dispersion 0.5 or "
           "less) and a shelf life of five days or less. We noticed this pattern after the run, and we do not know its cause. On such products, part of any lead of "
           "ppo over pto may be the planner's own shortfall and not something that training added. They were {n} of the {N} product-and-world combinations in the "
           "test worlds. Without them, C2.2's difference is {x} (95% interval {interval}) instead of {difference}. This weakness leans towards our claim: it can make "
           "a lead look larger, and it cannot explain a tie or a loss.",
    "S14 lead time": "At a lead time of two days, pto earned {case_18} of the optimum on an erratic product with a four-day life. On the two other cases with longer "
                     "leads, a ten-day life at three days and a non-perishable at four, it earned {case_19} and {case_20}. For erratic short-life products pto's "
                     "curve may therefore lie too low, which leans towards the trained policy.",
    "S14 shorter": "Shorter lives bring more products into the class on which pto missed its standard: {n_J} of the {N} product-and-world combinations at the "
                   "outermost level by their true life, against {n} without shift. For them pto's curve may lie too low, which leans towards the trained policy."}

# prof-stats' words where the text has none (events 3453, 3534, 3644 and 4047, the third as D-0379 has them now).
RULED = {
    "opening": "Split by where the items' price elasticity comes from, this result holds for ",
    "data": "items whose price elasticity comes from the data",  # not theirs: 13.5 has no "calibrated" here without a number (D-0549)
    "weak": "items with an imprecise estimate, used by assumption",
    "edge": "items set at the edge of the assumed margin band, by assumption",
    "all": "each of the {number} groups: {these}.", "some": "{these}, and not for {those}.", "one": "{these} only, and not for {those}.",
    "none": "none of the three groups taken by itself.", "neither": "neither of the two groups taken by itself.",
    "why": "For {group} {why}.", "empty": "No item is in the group {group}.",
    "other side": "the interval lies on the other side of zero", "one interval": "the interval measured {against} lies on the other side of zero",
    "own errors": "it no longer holds once the episodes that {arm} lost to its own errors are scored at its lowest result", "no pair": "no pair was left",
    "last": "A result holds for a group if the group's 95% interval lies on the same side of zero (secondary, unadjusted). Where it does not, {small}",
    "small": "the group may be too small to show it, and the groups are not compared with each other.",
    "not distinguished": "This comparison was not distinguished, {nothing}", "no change": "No change was established, {nothing}",
    "one scale": "No change in the same direction was established on both scales, {nothing}",
    "nothing": "so there is no result to split. The intervals by source are in the table.",
    "not public": "The split by the source of the items' price elasticity is not public, so we make no claim about pricing from this result.",
    "exact share": "These are constructed problems with one product each, a lead time of one day and shelf lives of 1 to 7 days, not the store. The exact method "
                   "solved {problems_solved} of {problems} problems ({cases_solved} of {cases} cases, each problem run with three seeds). On these, setting prices gave "
                   "{mean} of the gap between the naive rule and the optimum on average ({lowest} to {highest} by problem), and {planner_mean} by our planner's own plans.",
    "unsolved": "The unsolved cases have shelf lives of {lives} days, and nothing is known about them from this.",
    "played": "On the solved ones our planner played {kinds}; the share says nothing about the other kinds of plan, about products that do not spoil or about "
              "longer lead times.",
    "S13 held back": "Class H* cannot learn the gain of setting each SKU at its best static grid price, by construction (4.10). How large that gain is on these test "
                     "pairs is not public, because it rests on {items} with a drawn price elasticity; so we cannot say here how it compares with C2.1's difference.",
    "S14 own errors": "With the {episodes} that {arm} lost to its own errors scored at its lowest result, it is {x} (95% interval {interval}).",
    "recorded": "the value recorded in {page}",
    "seeds": "the ten values by training seed are held back, because {why}", "few": "the group has fewer than ten items",
    "theirs": "those of a group with fewer than ten items would follow from them"}
PAGE_OF_THE_CASES = "docs/reviews/task-T3.2__prof-or__r2.md"  # E32: it has the mean and cases 1, 2 and 18, and neither 19 nor 20

# My own words, for prof-stats' review. They stand on the page of expected answers, section 11.
MINE = {
    "one group": "Every item is in the group {group}, so there is nothing to split.",
    "both": "both intervals lie on the other side of zero",
    "last": "A result holds for a group if both of the group's 95% intervals, one on each scale, lie on the same side of zero (secondary, unadjusted). Where they do not, "
            "{small}",
    "held back": "held back: the group has fewer than ten items, or the figure of such a group would follow from it; the figures are in blobs/closed.json",
    "one store": "held back: a figure on the pairs of one store alone is in it or would follow from it; the figures are in blobs/closed.json",
    "class": "held back under this name: these are the SKU-pairs that were planned as {kind}, whose share stands in the table by kind of plan",
    "digits": "rounded as the paper prints it; the full figures are in blobs/closed.json",
    "errors": "with the episodes that an arm lost to its own errors at its lowest result, the interval is given in words alone",
    "six": "the interval is given in words alone, because on six pairs its ends are two pairs' own values",
    "mean": "the mean of the pairs' own shares is given in words alone, because a value on the pairs of one store could follow from it and the share",
    "share": "the share of the gap is in blobs/closed.json alone, because with another share it would give the group's gap on the pairs of one store",
    "list": "The list by pair is held back, because {why}", "follows": "the one of a group with fewer than ten items would follow from it",
    "not given": "What is not given here is held back, because a group behind it has fewer than ten items. The full sentence is in blobs/closed.json.",
    "missing": "The sentence that belongs here ({sentence}) is missing, because no pair was left in {comparison}.",
    "arms": "Each arm's NS on the items of each elasticity source under the two regimes is not public, so we make no claim about pricing from how far an arm's NS falls.",
    "S14": "Without these products, C2.2's 95% interval {where}.",
    "S14 own errors": "With the {episodes} that {arm} lost to its own errors scored at its lowest result, that interval {where}.",
    "waits": "waits until every arm that somebody tunes is frozen (10.1); the count is in blobs/closed.json",
    "levels": "only the numbers without shift and at the outermost level are open; the others are in blobs/closed.json",
    # the integrity-auditor's (event 4569), where S14's class has one to four items at the outermost level; the last is mine again
    "S14 few": "Shorter lives can bring more products into the class on which pto missed its standard. Without shift it has {n} of the {N} product-and-world "
               "combinations. How many it has at the outermost level is not given, because the class then has fewer than five products. For them pto's curve may "
               "lie too low, which leans towards the trained policy.",
    "few there": "held back: at this level the class has fewer than five products, and the number without shift would be a count inside it; the number is in "
                 "blobs/closed.json",
    "level 0": "only the number without shift is open; the others are in blobs/closed.json",
    "no run": "no official run of campaign {campaign}",
    "not closed": "block {block} is not closed, so no profit of it was read (10.3)",
    "at a level": "the pairs left out are those of this curve against the heuristic, in the table pairs_left_out",
    "no gap here": "D over these items is 0 or less", "recorded gap": "D as recorded is 0 or less", "re-scored gap": "D as re-scored is 0 or less",
    "kind": "a plan of its report is none of the planner's kinds of plan (4.5)",
    "no bound": "not reported: hindsight is not a bound for a score that it did not optimise (7.5)",
    "by item": "on at least one item, held against that item's own bound in hindsight's report, ",
    "this part": "S10 to S14, 5.6's figures and both of 5.4's lists",
    "own gap": "each over its own gap, so the three do not add up to the store's",
    "reader": "A reader cannot recompute this gain from the public files (D-0307)."}
IN_ITS_PLACE = {"x": "not given here", "interval": "not given here", "items": "some", "gap": "a part", "loss": "a part", "three": "a part"}  # a field that is held back
IN_A_SENTENCE = {"above zero": "lies above zero", "below zero": "lies below zero", "zero lies inside": "holds zero"}  # where() there


# ------------------------------------------------------------------------------------------- what may be public
# Hari's answers to Q-040 and Q-042 (signed in event 4716; the questions are 3458 as 3503 completes it, and Q-040), with event 3501's rules, D-0419 and D-0437:
#   - over the whole store, by pair too: open, but for S13, which needs ten items with a drawn elasticity;
#   - a group of ten items or more: open by shown(); S11, S13, S10's ten values by training seed and each arm's NS under S8's regimes by all_or_none();
#   - fewer than ten, let out by Q-042: S10's split of the main comparisons and of the curves against the heuristic, with each source's share of the gap (A);
#     the shares by kind of plan, s_loss and s_3 (B); S14's figure without its class (C). Not in the copy for a first closing note, whose difference from the
#     other copy belongs to the episodes between the two notes (event 3514), and not where a figure on the pairs of one store is among them or would follow:
#     openness() for the groups of a list, Page.beside() for the rows of S10 and for a list at the levels of a curve. In words alone: a second estimate with an
#     arm's own errors, an interval on six pairs, and the mean of the pairs' own shares beside a share;
#   - everything else of such a group, one arm's score on a source, values by pair, world or store of a source, how many plans have no markdown and which items a
#     figure rests on: in the closed file alone. So is S14's number at the outermost level of the shelf-life curve where the class has one to four items there.
# What is held back leaves its counts in the open file: its items, its pairs where one store is the reason, the pairs left out and those with a small gap
# (D-0372, D-0380), and on how many training seeds a difference has the sign of its mean (D-0379).
TEN = 10
TO_COUNT = 5  # items that a group made by a label of the fit needs for an open count inside it: D-0497, D-0498, and D-0501 for S14's number under shorter lives
STATES = OPEN, LET_OUT, ALONE, CLOSED, UNSEEN = "open", "let out by Q-042", "held back for its pairs", "held back", "no row in the open file"
WHO = ("on", "analysis", "score", "regime", "comparison", "curve", "level", "figure", "kind", "part", "group", "arm", "pair", "null_value")  # what names a row
FIGURE = f"{describe.NUMBER}(?: (?:to|of) {describe.NUMBER})?"  # one that is printed: a number, an interval or "n of m"
DIGITS = {"mean_J": 1, "mean_J_95": 1, "sum_of_D": 1, "share_of_gap": 3, "lowest_NS": 3}  # after the point, whatever the row's other figures have
IN_WORDS = "estimate_own_errors", "interval_95_own_errors"  # of a small group (D-0419 (1))


def worst(*may):
    return max(may, key=STATES.index)


def shown(groups, stores=None, shut=()):
    """Which of these groups of items, {name: set}, may have an open figure in one table: an empty one, and one of ten items or more. Those that stay
    closed have to have ten different items between them, else the smallest open one is closed too: their sum follows from the others and the total.
    stores: {name: the stores that its pairs are from}, for what Q-042 lets out. There two stores do in the place of ten items (D-0419 (2)).
    shut: groups that are closed already."""
    def enough(names):
        items = set().union(*(groups[g] for g in names))
        return not items or len(items) >= TEN or bool(stores) and len(set().union(*(stores[g] for g in names))) > 1
    may = {g: g not in shut and enough([g]) for g in groups}
    while True:
        closed, left = [g for g in groups if not may[g]], [g for g in groups if may[g] and groups[g]]
        if enough(closed) or not left:
            return may
        may[min(left, key=lambda g: len(groups[g]))] = False


def openness(at, pairs, before=None):
    """How open each group's row is in a list that Q-042 lets out. at: {group: which SKU-pairs are its own, pairs by items}; together they are all of them.
    before: how open some of them are at most."""
    items, most = {g: items_of(mask) for g, mask in at.items()}, {g: (before or {}).get(g, OPEN) for g in at}
    ten = shown(items, shut=[g for g in at if most[g] != OPEN])
    two = shown(items, {g: stores_of(pairs, mask.any(1)) for g, mask in at.items()}, [g for g in at if most[g] == ALONE])
    return {g: OPEN if ten[g] else LET_OUT if two[g] else ALONE for g in at}


def items_of(mask):
    return set(np.flatnonzero(mask.any(0)).tolist())


def stores_of(pairs, there):
    return {describe.store(world) for (world, _), yes in zip(pairs, there, strict=True) if yes}


def one_store_alone(rows):
    """D-0419 (2), D-0437: whether some combination of these rows is a figure on the pairs of one store alone. rows: [{(what, (world ID, evaluation seed)): its
    weight in the row}]. It is so if and only if the rows lose rank without that store's columns."""
    at = {cell: i for i, cell in enumerate(dict.fromkeys(cell for row in rows for cell in row))}
    weight, stores = np.zeros((len(rows), len(at))), np.array([describe.store(world) for _, (world, _) in at])
    for own, row in zip(weight, rows, strict=True):
        own[[at[cell] for cell in row]] = [*row.values()]

    def rank(of):  # of its products and not of the rows: LAPACK's singular values of many rows as alike as these are no numbers
        return np.linalg.matrix_rank(of @ of.T, hermitian=True) if of.size else 0
    whole = rank(weight)
    return any(rank(weight[:, stores != store]) < whole for store in {*stores.tolist()})


def gaps_of(cells, pairs):
    """What a group's share of the gap, times the public sum of D, is a sum of, as two rows for one_store_alone() (E64): one by pairs alone, as if no shift moved
    anything, and one in which a gap is the same cell wherever it is the same. cells: for each pair the gaps of the group that are added up there. pairs: those
    without a shift."""
    return [{("pair", p): 1 for p in pairs}, dict(Counter((cell, p) for p, own in zip(pairs, cells, strict=True) for cell in own))]


def all_or_none(sources):
    """Event 3501, for S11 and S13: (whether every source's row is open, or none is, whether S13 for the store is). S13 is zero by rule on the edge
    items, so these hide nobody."""
    return all(not items or len(items) >= TEN for items in sources.values()), len(sources["data"] | sources["weak"]) >= TEN


def rounded(x, digits=3):
    """A figure of a group of fewer than ten items: never more digits than these, also where A.num() adds some so that it does not look like 0 or delta (E44)."""
    return f"{x:z.{digits}f}"


def printed(x, digits, show=A.num):
    if x is None or isinstance(x, str | int):
        return "" if x is None else x
    if isinstance(x, dict):
        return A.by_arm(x, lambda v: printed(v, digits, show))
    return " to ".join("no bound" if e is None else show(e, digits) for e in x) if isinstance(x, tuple) else show(x, digits)


class Page:
    """The open and the closed files of one result. Every row goes in full into the closed one."""

    def __init__(self, res):
        self.res, self.mine, self.said, self.intervals, self.weights = res, set(), [], Counter(), {}

    def now(self, may):
        """In the copy for a first closing note nothing of a small group is open (event 3514)."""
        return CLOSED if self.res.first and may in (LET_OUT, ALONE) else may

    def stands(self, may):
        return self.now(may) in (OPEN, LET_OUT)

    def beside(self, groups, large=()):
        """How open rows of small groups are beside those of the same groups that were opened before, all of them or none. groups: {name: rows as one_store_alone() has
        them}. large: those among them that stand by the rule for ten items; a small one is held against their rows later. The order in which the rows come is the
        page's, and no figure decides it (D-0437)."""
        may = ALONE if any(one_store_alone([*self.weights.get(g, []), *rows]) for g, rows in groups.items() if g not in large) else LET_OUT
        for g, rows in groups.items():
            if may == LET_OUT or g in large:
                self.weights.setdefault(g, []).extend(rows)
        return may

    def between(self, group, rows):
        """How open a group with enough items is beside its open rows before: as open as the SKU-pairs that only one of the two rows has, or whose gap moved, would be.
        Their difference gives these. rows: what gaps_of() returns, and the second one is asked."""
        found = [OPEN]
        for before in self.weights.get(group, [])[1::2]:
            apart = rows[1].keys() ^ before.keys()
            if 0 < len({item for (item, _), _ in apart}) < TEN:
                found.append(LET_OUT if len({describe.store(world) for _, (world, _) in apart}) > 1 else ALONE)
        return worst(*found)

    def put(self, name, row, may, *, null="none", elsewhere=(), digits=3, hide=(), note="", held=""):
        """may: OPEN, LET_OUT, ALONE (the row's name and its numbers of items and pairs stay), CLOSED (the same without the pairs) or UNSEEN; it has no default, so
        that no row is open by oversight. null: the value that the row's intervals are held against, for 7.5's count. elsewhere: those that another table's count
        has (E52). hide: columns for the closed file alone. note: what the open row says beside its figures. held: what a closed one says, if not the usual."""
        tables, closed = self.res.tables, self.res.closed
        if name not in self.mine and name in {*tables, *closed}:
            raise R.Refused(f"two modules of analysis/ write a table {name}")
        self.mine.add(name)
        closed.setdefault(name, []).append(row)
        may = self.now(may)
        for k, x in row.items():
            if k not in (*WHO, *elsewhere):  # without bounds it is no interval, and describe.py's own rows have one as text
                self.intervals[null, self.stands(may) and k not in hide] += sum(
                    isinstance(v, tuple) and v != (None, None) or bool(v) and isinstance(v, str) and k.endswith("_95") for v in (x.values() if isinstance(x, dict) else [x]))
        if may == UNSEEN:
            return
        if not self.stands(may):
            keep = (*WHO, "items", *(["pairs"] if may == ALONE else []))
            tables.setdefault(name, []).append({k: v for k, v in row.items() if k in keep} | {"note": held or MINE["one store" if may == ALONE else "held back"]})
            return

        def show(column, x):
            return printed(x, DIGITS.get(column, digits), rounded if may == LET_OUT else A.num)
        out = {k: show(k, v) for k, v in row.items() if k not in hide}
        tables.setdefault(name, []).append(out | {"note": note})
        who = [str(row[k]) for k in WHO if k in row]
        for k, v in row.items() if not row.get("not_yet") else ():  # T3.7d's D43
            for arm, x in () if k in (*WHO, *hide) else v.items() if isinstance(v, dict) else [("", v)]:
                text = str(show(k, x))
                if text and "_lies" in k or re.fullmatch(FIGURE, text):
                    key = re.sub(r"[ ,().]+", ".", ".".join(filter(None, (name, *who, k, arm))))
                    assert key not in self.res.claims, f"two figures give the claim {key}"
                    self.res.claims[key] = text

    def say(self, place, text, may, instead="", not_yet="", **fields):
        """text: a sentence, or a template with these fields. may: how open it is, and where it is not, `instead` stands in its place; or for a template {field: how
        open the row is that has it}, and what is held back leaves its words there (E57). The full sentence is then in the closed file. not_yet: confirm.not_yet's
        words, beside a sentence on a model's result (E41)."""
        full, beside, of = text.format(**fields), {"not_yet": not_yet} if not_yet else {}, may if isinstance(may, dict) else {}
        held = {k: IN_ITS_PLACE[k] for k, how in of.items() if not self.stands(how)}
        open_ = f"{text.format(**fields | held)} {MINE['not given']}" if held else full if of or self.stands(may) else instead
        if open_ != full:
            self.close(place, full, **beside)
        self.said.append({"place": place, "where": "results", "text": open_} | beside)

    def close(self, place, text, **beside):
        self.put("sentences", {"place": place, "text": text} | beside, UNSEEN)

    def groups(self, name, items, may):
        """For groups.json (D-0307): how many items stand behind a table's groups, and whether their figures are open."""
        self.res.groups[name] = {g: {"items": len(x), "open": self.stands(may(g))} for g, x in items.items()}

    def finish(self):
        """The sentences, each a claim as a whole (E48) unless it waits. S12's is none: it has no figure of the run, and Greek letters, which TeX would not print.
        And 7.5's count: every printed interval once, and how many of them stand in the closed file alone (E29)."""
        self.res.sentences += self.said
        self.res.claims |= A.sentence_claims(x for x in self.said if "not_yet" not in x and x["place"] != "S12")
        for null in dict.fromkeys(["0", *(n for n, _ in self.intervals)]):
            self.put("intervals_of_products", {
                "null_value": null, "in_the_open_file": self.intervals[null, True], "in_the_closed_file_alone": self.intervals[null, False]}, OPEN)


# ----------------------------------------------------------------------------------------- one episode, by item
def rebuilt(world, days):
    """An episode by SKU from its recorded days (env_spec 14.3): the profit, the lost units at list price, the end stock at cost, the days on which the
    price changed and on which it was above list, and the number of days. The first day's price is held against list."""
    sku, shift = world["skus"], world["shift"] or {"factor": None}
    cost = {name: world[name] for name in ("holding_rate", "order_fee", "disposal_rate")}
    cost |= {VARIANTS[v["param"]][0]: v["value"] for v in world["variants"]}
    c = np.rint(100 * np.array(sku["unit_cost"])) / 100 * (1 + (shift["value"] if shift["factor"] == "s_c" else 0))
    lost, left = np.rint(100 * np.array(sku["list_price"])) / 100 * days["lost"].sum(0), c * days["on_hand_end"][-1]
    of_days = (days["price"] * days["sales"] - c * days["sales"] - (1 + cost["disposal_rate"]) * c * days["spoiled"]
               - cost["holding_rate"] * c / 365 * days["on_hand_end"] - cost["order_fee"] * (days["order_placed"] > 0))
    index = days["price_index"]
    return {"profit": of_days.sum(0) - world["lost_sale_penalty"] * lost - (1 - world["terminal_value"]) * left, "lost": lost, "left": left,
            "moves": (np.diff(index, axis=0, prepend=LIST) != 0).sum(0), "above": (index > LIST).sum(0), "days": np.full(len(c), len(index))}


def rescore(of, pi_L=0.0, v_T=1.0):
    """S12: the profit by SKU at another price of a lost sale or of the end stock. The recorded one has 0 and 1."""
    return of["profit"] - pi_L * of["lost"] - (1 - v_T) * of["left"]


def fields(of, mask):
    """What an episode's record has for its SKUs together, for some of them: the profit, and the four fields of 5.5's price label."""
    return {"profit": float(of["profit"][mask].sum()), "sku_days": int(of["days"][mask].sum()), "above_list_sku_days": int(of["above"][mask].sum()),
            "price_change_sku_days": int(of["moves"][mask].sum()), "median_sku_price_changes_per_week": float(np.median(of["moves"][mask] / (of["days"][mask] / 7)))}


def close(a, b):
    """The runner's own tolerance (E1)."""
    return bool((np.abs(a - b) <= 1e-8 * np.maximum(1, np.maximum(np.abs(a), np.abs(b)))).all())


def called(c, key):
    """An episode's name in a message and in `above_bound`: on a development world with its run, since a pair can have two versions of an arm there."""
    run = c.log.runs[c.records[key]["run_id"]]
    at = run.arm, *R.place(c.records[key])  # and not the key, which has a name of its own for a second version and for a tuning seed
    return R.show(at) if at in c.log.listed else f"{R.show(at)} of {run.id}"


def by_item(c, used, like=None):
    """Every record by SKU, {key: what rebuilt() has, with the world's file, its line of by_sku.jsonl and, for hindsight, the bounds}. It refuses an
    episode whose days do not earn the recorded profit (E1, E2), and its messages give no amount. Under 5.4's fallback the planner's place has
    hindsight's bounds. like: (a world read before, its items' elasticity sources), which all others have to have."""
    constructed, worlds, out = "constructed" in c.log.config, {}, {}
    for key, r in c.records.items():
        run = c.log.runs[r["run_id"]]
        at = run.arm, *R.place(r)
        own, line, days = run.records[at], run.skus.get(at), R.trajectory(run, at)

        def need(ok, what, key=key):
            if not ok:
                raise R.Refused(f"{called(c, key)}: {what}")
        file = R.ROOT / next(w for w, k in run.episodes if k == at)
        if file not in worlds:
            need(file.is_file(), "there is no world file at the path that its run played")
            worlds[file] = R.sha(file), R.evidence([json.loads(file.read_text())], file, constructed)[0]
        digest, world = worlds[file]
        source = world["skus"]["source"]
        like = like or (key[1], source)
        need(digest == own["world_sha256"], "its world file has another sha256 than its record")
        need({*source} <= {*SOURCES}, "its world has an elasticity source that env_spec does not have")
        need(source == like[1], f"an item of its world has another elasticity source than in {like[0]}")
        need(world["lost_sale_penalty"] == 0, "its world has a lost_sale_penalty other than 0, from which S12 starts")
        need(world["terminal_value"] == 1, "its world has a terminal_value other than 1, from which S12 starts")
        need(days.keys() >= {*DAYS}, "it has no recorded days")
        need(line or run.arm not in FIVE, "it has no line in by_sku.jsonl")
        of = rebuilt(world, days)
        need(close(of["profit"].sum(), own["profit"]), "what its recorded days earn is not the profit of its record")
        need(not line or close(of["profit"], np.array(line["profit_by_sku"])), "its profits by SKU are not those of by_sku.jsonl")
        bound = np.array([x["bound"] for x in line["reference_report"]["skus"]]) if run.arm == "hindsight" else None
        need(bound is None or close(bound.sum(), own["hindsight_bound"]), "the bounds of its SKUs do not add up to its bound")
        used.add(run.id)
        out[key] = of | {"bound": bound, "line": line, "world": world} | ({"profit": bound} if bound is not None and key[0] != run.arm else {})
    return out


def above_a_bound(c, items):
    """D-0345, point 4, for one SKU: (the episodes with a SKU above its bound in hindsight's report, the row of the table). Every arm is compared (E25)."""
    bounds = {k[1:3]: items[k]["bound"] for k in c.records if k[0] == "hindsight"}
    played = {(r["run_id"], r["arm"], *R.place(r)): k for k, r in c.records.items()}.values()  # one version can stand under two names
    there = [k for k in played if k[1:3] in bounds]
    found = {called(c, k) for k in there if any(A.above(p, b) for p, b in zip(items[k]["profit"], bounds[k[1:3]], strict=True))}
    return found, {"compared": len(there), "without_a_bound": len(played) - len(there), "above": len(found)}


def part(c, items, which):
    """The checked records for some of the items alone. which: of an episode of by_item(), a mask over its items. `hindsight` has these items' own bounds (E58)
    and no other record has one, so that no figure of a group reads the store's."""
    def bound(k):
        return float(items[k]["bound"][which(items[k])].sum()) if k[0] == "hindsight" else np.nan
    return replace(c, records={k: r | fields(items[k], which(items[k])) | {"hindsight_bound": bound(k)} for k, r in c.records.items()})


def same(pairs):
    """gather()'s levels where there is no shift."""
    return {0.0: {w: w for w, _ in pairs}}


def gathered(c, parts, a, b, pairs, worlds, used, names):
    """({the store or a source: the two arms on these pairs}, {the same: the pairs' gaps}). A pair on which the store has no gap has none in the arms of a
    source either (E4); the gaps are as they are."""
    data = {g: A.gather(x, a, b, pairs, worlds, used, names) for g, x in {WHOLE: c, **parts}.items()}
    gap, ok = {g: d.oracle - d.naive for g, d in data.items()}, A.defined(data[WHOLE])[:, None]
    return {g: d if g == WHOLE else replace(d, naive=np.where(ok, d.naive, np.nan)) for g, d in data.items()}, gap


# --------------------------------------------------------------------------------------------- figures and words
class Figure(NamedTuple):
    estimate: float | None  # None: no pair was left
    ends: tuple | None
    own: dict               # arm: (estimate, interval) with the episodes that it lost to its own errors at its lowest result


class Held(NamedTuple):
    yes: bool
    why: str = ""


def figures(data, alpha=A.POINTS, how=A.MAIN):
    """The estimates and intervals of one comparison (7.2) or, along a curve, of its slope and its outermost level on both scales (8.4)."""
    scored = {None: A.scored(data, how)} | {arm: s for arm, (s, _) in A.again(data, how).items()}
    names = ("difference",) if len(data.x) == 1 else ("slope_own", "slope_nominal", "outermost_own", "outermost_nominal")
    if not len(scored[None].own):
        return dict.fromkeys(names, Figure(None, None, {}))

    def figure(name, s):
        what, _, scale = name.partition("_")
        d = getattr(s, scale or "own")
        v = A.slopes(d, data.x) if what == "slope" else d[:, -1]
        return float(A.over_pairs(v)), A.ends(v, alpha)
    return {name: Figure(*figure(name, scored[None]), {arm: figure(name, s) for arm, s in scored.items() if arm}) for name in names}


def seeds(x, data, how=A.MAIN):
    """7.2's ten values for the comparison or curve x on other data: {a figure of it: the mean over the pairs of ppo's score less the other arm's, for each
    training seed}, and each seed's interquartile mean of ppo's NS."""
    if how.profit:
        ok = A.scored(data, how).ok
        return {"difference": A.over_pairs(A.by_seed(*(data.profit[arm][ok, 0] for arm in (data.a, data.b))))}
    return {k.removeprefix("T_k ").replace("T_k", "difference"): v for k, v in replace(x, data=data).seed_values().items()}


def same_sign(values, mean):
    """D-0379: on how many training seeds a difference has the sign of its mean, of those that have a value. What is zero is on neither side."""
    return f"{int((values * mean > 0).sum())} of {int((~np.isnan(values)).sum())}"


def over(values, there, pairs):
    """7.3's mean and interquartile mean over the pairs, each with its interval. there: the pairs that a resample draws from, also where values has none
    (T3.7d's D6)."""
    found = describe.summary(np.asarray(values)[there], [p for p, ok in zip(pairs, there, strict=True) if ok])
    return {k: found[k] for k in ("pairs", "mean", "mean_95", "iqm", "iqm_95")}


def over_scored(data, pairs, how=A.MAIN):
    """over() for the first arm's score less the second's, drawn from the pairs on which there is a gap."""
    s, values = A.scored(data, how), np.full(len(pairs), np.nan)
    values[s.ok] = s.own[:, 0]
    return over(values, A.defined(data, how), pairs)


def where(ends, value=0):
    """Where an interval lies against the value tested, in words (events 3644 and 4047). An end within 7.2's 1e-12 of the value is at it, so the value is inside
    then, as it is in an interval without bounds."""
    if not ends:
        return ""
    low, high = ends
    side = "above" if low is not None and low > value + A.TIE else "below" if high is not None and high < value - A.TIE else ""
    return f"{side} {value or 'zero'}" if side else f"{value or 'zero'} lies inside"


def lies(ends, side):
    return where(ends) == ("above zero" if side > 0 else "below zero")


def beside_the_share(mean, share):
    """On which side of a group's share of the summed gap the mean of the pairs' own shares lies (D-0437)."""
    return "at the share" if abs(mean - share) <= A.TIE else f"{'above' if mean > share else 'below'} the share"


def holds(side, found, favours):
    """Whether a confirmatory result holds for a source (E5, E7): every interval lies on its side of zero, with the own errors of an arm that it favours at
    that arm's lowest result too. side: 1 or -1. found: one figure, or a slope on its two scales. favours: {arm: its name in a sentence}."""
    if any(f.estimate is None for f in found):
        return Held(False, RULED["no pair"])
    if all(lies(f.ends, side) for f in found):
        lost = [name for arm, name in favours.items() if any(arm in f.own and not lies(f.own[arm][1], side) for f in found)]
        return Held(False, RULED["own errors"].format(arm=lost[0])) if lost else Held(True)
    other = [lies(f.ends, -side) for f in found]
    if all(other):
        return Held(False, RULED["other side"] if len(found) == 1 else MINE["both"])
    return Held(False, RULED["one interval"].format(against=A.SAME_PAIRS[other.index(True)]) if any(other) else "")


def split_sentence(sizes, held, slope=False):
    """For which sources a result holds, in prof-stats' words (E8, E37). sizes: {source: its number of items}. held: {source with items: Held}."""
    names = {g: f"{RULED[g]} ({sizes[g]})" for g in GROUPS if sizes[g]}
    if len(names) == 1:
        return MINE["one group"].format(group=A.join(names.values()))
    yes, no = ([name for g, name in names.items() if held[g].yes == way] for way in (True, False))
    if yes and no:
        says = RULED["some" if len(yes) > 1 else "one"].format(these=A.join(yes), those=A.join(no))
    else:
        says = RULED["all"].format(number="three" if len(names) == 3 else "two", these=A.join(yes)) if yes else RULED["none" if len(names) == 3 else "neither"]
    why = [RULED["why"].format(group=name, why=held[g].why) for g, name in names.items() if held[g].why]
    empty = [RULED["empty"].format(group=RULED[g]) for g in GROUPS if not sizes[g]]
    return RULED["opening"] + " ".join([says, *why, *empty, (MINE if slope else RULED)["last"].format(small=RULED["small"])])


# -------------------------------------------------------------------------------------- S10: comparisons by source
CURVE = (("slope_own", "slope_own", "0"), ("slope_nominal", "slope_nominal", "0"), ("outermost_own", "outermost_own", "0"),  # a row, its figure, the value tested
         ("H4b outermost_own", "outermost_own", "0.05"), ("H4b outermost_nominal", "outermost_nominal", "0.05"))
COUNTED = {"difference": ("interval_95", "interval_95_own_errors"), "outermost_own": ("interval_95",)}  # of the whole store's rows, by confirm.py or describe.py (E52)


def results_of(x):
    """The results of a comparison that a source can hold or not (E6, E7): [(place, its figures, the side of zero or 0, the arms that it favours, what stands in
    the verdict's place without a side)]."""
    m, (a, b) = x.main, (x.data.a, x.data.b)
    if isinstance(x, A.Study):
        side = {"ahead": 1, "behind": -1}.get(m.lead, 0)
        return [("", ("difference",), side, (a if side > 0 else b,), RULED["not distinguished"])]
    side = {"above": 1, "below": -1}.get(m.last, 0)
    return [(" slope", ("slope_own", "slope_nominal"), {"rose": 1, "declined": -1}.get(m.joint, 0), (a, b), RULED["no change" if m.joint == "none" else "one scale"]),
            (" outermost level", ("outermost_own",), side, (a if side > 0 else b,), RULED["not distinguished"])]


def left_out(page, name, data, may, how=A.MAIN):
    """5.4: the pairs that a figure leaves out, each with its reason, and for a source those that the store has and the source has not. may: {the store or a source:
    how open its list is}. how: for NS_h, what it leaves out beyond that. Returns {the store or a source: how many pairs}."""
    whole, count = data[WHOLE], {}
    there = {p for p, ok in zip(whole.pairs, A.scored(whole).ok, strict=True) if ok}
    for g, open_ in may.items():
        rows = dict.fromkeys((r["pair"], r["level"], r["reason"]) for r in A.left_out(data[g], how) if g == WHOLE or r["pair"] in there)
        count[g] = len({pair for pair, _, _ in rows})
        for pair, level, reason in rows:
            page.put("pairs_left_out_by_source", {"comparison": name, "group": g, "pair": "/".join(map(str, pair)), "level": level, "reason": reason}, open_)
    return count


def small_gaps(page, c, name, data, gap, may):
    """5.4: the pairs with a small gap that a figure keeps, with each arm's NS there. may, and what it returns: as left_out()."""
    count = {}
    for g, how in may.items():
        d = data[g]
        low = describe.small(gap[g], d.pairs) & A.scored(d).ok[:, None]
        count[g] = int(low.any(1).sum())
        for i, j in np.argwhere(low):
            for arm, profit in d.profit.items():
                page.put("small_gaps_by_source", {"comparison": name, "group": g, "pair": "/".join(map(str, d.pairs[i])), "level": int(j), "arm": arm,
                                                  "NS": float((np.nanmean(profit[i, j]) - d.naive[i, j]) / gap[g][i, j]), "not_yet": A.not_yet(c, arm)}, how)
    return count


def weights(data, gap, worlds, of, ok, levels, whole):
    """What the figure `of` of one source's row is a sum of, for one_store_alone(), and then the two rows of its share of the gap. gap: the source's, as it is
    (E4). ok: the figure's pairs. levels, whole: the levels and the pairs that the share is taken over. An arm's score is one cell at each level on its own scale,
    and another on the nominal one. Where nothing that it is made of moved, it is the comparison's without a shift (E66)."""
    (what, _, scale), at = of.partition("_"), [*worlds.values()]
    by_level, row = A.slopes(np.eye(len(at)), data.x) if what == "slope" else np.eye(len(at))[-1], Counter()

    def still(x):
        return np.isclose(x, x[:, :1], rtol=0, atol=0, equal_nan=True)
    for arm, sign in (data.a, 1), (data.b, -1):
        same_score = still(data.profit[arm] - data.naive[..., None]).all(2) & (still(gap) | (scale == "nominal"))
        for i, j in np.argwhere(np.asarray(ok)[:, None] & (by_level != 0)):
            w, s = data.pairs[i]
            row[(arm, "", w) if same_score[i, j] else (arm, scale, at[j][w]), (w, s)] += sign * by_level[j]
    kept = np.flatnonzero(whole)
    return [{cell: v for cell, v in row.items() if abs(v) > A.TIE}, *gaps_of([gap[i, levels].tolist() for i in kept], [data.pairs[i] for i in kept])]


def split(page, c, name, x, worlds, parts, sources, judged, may):
    """S10 for one comparison: every figure worked out again on each source's items, on the pairs of the main comparison less those without a gap on the
    source (E4). judged: whether its results are confirmatory. may: {source: how open its figures are}; a row that Q-042 lets out is asked for by itself. The
    lists by pair are open by the rule on subtraction (E36), the ten seed values for every source or for none (E42)."""
    main, rows = x.data, CURVE if isinstance(x, A.Curve) else (("difference", "difference", "0"),)
    data, gap = gathered(c, parts, main.a, main.b, main.pairs, worlds, page.res.used, main.names)
    found, scored = {g: figures(d) for g, d in data.items()}, {g: A.scored(d) for g, d in data.items()}
    says, by_seed, seeds_open, not_yet = {}, {}, all_or_none(sources)[0], A.not_yet(c, main.a, main.b)
    share, how, no_share = {}, {}, set()
    for of in dict.fromkeys(of for _, of, _ in rows):
        level = [0] if of in ("difference", "slope_nominal", "outermost_nominal") else [len(main.x) - 1] if of == "outermost_own" else [*range(len(main.x))]
        share[of] = level, ((gap[WHOLE][:, :1] if level == [0] else gap[WHOLE]) > 0).all(1)  # E38: level 0's shares need level 0 alone
        how |= {(of, WHOLE): OPEN} | {(of, g): may[g] for g in parts}
        for g in (g for g in parts if may[g] == LET_OUT):
            figure, *of_share = weights(data[g], gap[g], worlds, of, scored[g].ok, *share[of])
            how[of, g] = page.beside({g: [figure]})
            if how[of, g] == LET_OUT and page.beside({g: of_share}) == ALONE:
                no_share.add((of, g))
    for place, of, side, favours, nothing in results_of(x) if judged and x.main.n else ():
        if side:
            held = {g: holds(side, [found[g][f] for f in of], {arm: A.trained(arm, x.name) for arm in favours}) for g in parts}
            says |= {(f, g): "holds" if h.yes else ": ".join(filter(None, ("does not hold", h.why))) for f in of for g, h in held.items()}
            text = split_sentence({g: len(i) for g, i in sources.items()}, held, len(of) > 1)
        else:
            text = nothing.format(nothing=RULED["nothing"])
        page.say(f"S10 {name}{place}", text, worst(*(how[f, g] for f in of for g in parts)), instead=RULED["not public"], not_yet=not_yet)
    by_pair = {g: OPEN if yes else UNSEEN for g, yes in shown(sources).items() if g in parts}
    out, low = left_out(page, name, data, by_pair), small_gaps(page, c, name, data, gap, by_pair)
    out[WHOLE], low[WHOLE] = len({r["pair"] for r in A.left_out(main)}), int((describe.small(gap[WHOLE], main.pairs).any(1) & scored[WHOLE].ok).sum())
    for g in parts:
        d, ok = data[g], scored[g].ok
        for arm, profit in d.profit.items() if ok.any() else ():
            mean = np.nanmean(profit[ok], 2)
            page.put("arms_by_source", {"comparison": name, "group": g, "arm": arm, "mean_J": float(mean.mean()),
                                        "mean_NS": float(((mean - d.naive[ok]) / gap[g][ok]).mean()), "not_yet": A.not_yet(c, arm)}, UNSEEN)
        if main.a == "ppo" and ok.any():
            by_seed[g] = seeds(x, d)
            seed_rows(page, {"analysis": "S10", "comparison": name, "not_yet": not_yet}, g, by_seed[g], OPEN if seeds_open else UNSEEN)
    for figure, of, value in rows:
        level, own = share[of]
        for g in (WHOLE, *GROUPS):
            n, may_be = len(sources[g]) if g != WHOLE else sum(map(len, sources.values())), how.get((of, g), OPEN)
            row = {"comparison": name, "figure": figure, "group": g, "items": n, "pairs": 0, "pairs_left_out": 0, "small_gaps": 0,
                   "value_tested": float(value) if value != "0" else 0, "share_of_gap": 0.0, "estimate": None, "interval_95": None, "interval_lies": "",
                   "estimate_own_errors": {}, "interval_95_own_errors": {}, "interval_lies_own_errors": {}, "result": says.get((figure, g), ""),
                   "seeds_with_its_sign": "", "not_yet": not_yet}
            note, hide = [], ()
            if n:
                f = found[g][of]
                row |= {"pairs": int(scored[g].ok.sum()), "small_gaps": low[g], "pairs_left_out": out[g],
                        "share_of_gap": float(gap[g][own][:, level].sum() / gap[WHOLE][own][:, level].sum()) if own.any() else None, "estimate": f.estimate,
                        "interval_95": f.ends, "interval_lies": where(f.ends, float(value)), "estimate_own_errors": {arm: v[0] for arm, v in f.own.items()},
                        "interval_95_own_errors": {arm: v[1] for arm, v in f.own.items()},
                        "interval_lies_own_errors": {arm: where(v[1], float(value)) for arm, v in f.own.items()}}
                if may_be == LET_OUT:
                    note, hide = [f"{MINE['digits']}. {MINE['list'].format(why=RULED['few'] if n < TEN else MINE['follows'])}"], IN_WORDS
                    note += [MINE["errors"]] if f.own else []
                    if row["pairs"] == 6:  # 7.2's 95% interval ends there at the smallest and at the largest pair's own value (D-0437)
                        note, hide = [*note, MINE["six"]], (*hide, "interval_95")
                    if (of, g) in no_share:
                        note, hide = [*note, MINE["share"]], (*hide, "share_of_gap")
                if g in by_seed and not seeds_open:
                    row["seeds_with_its_sign"] = same_sign(by_seed[g][of], f.estimate)
                    note.append(RULED["seeds"].format(why=RULED["few" if n < TEN else "theirs"]))
            fourth = figure.startswith("slope") and (may_be == OPEN or x.family == "d_L")  # E44
            page.put("by_source", row, may_be, null=value, elsewhere=COUNTED.get(figure, ()) if g == WHOLE else (), digits=4 if fourth else 3, hide=hide,
                     note="; ".join(note))


def seed_rows(page, who, group, values, may, digits=3):
    """7.2 and 7.6: for each figure the ten values, one for each training seed, and beside a comparison's own the number of them above zero."""
    for figure, v in values.items():
        page.put("seed_values", {**who, "figure": figure, "group": group, **{str(k): None if np.isnan(x) else float(x) for k, x in zip(R.PPO_SEEDS, v, strict=True)},
                                 "above_zero": int((v > 0).sum()) if "comparison" in who and "IQM" not in figure else None},
                 may, digits=4 if figure.startswith("slope") else DIGITS.get(figure, digits))


def beside_pricing_claims(page, c, parts, sources, may):
    """The two other things that 7.5 counts as claims about pricing, worked out again on each source's items (E10): S8's comparisons, those that stand in
    describe.py's second list, and 5.5's price label. may: the rule for ten items, since Q-042 names neither (E34)."""
    tables, used, pairs = page.res.tables, page.res.used, [*describe.twins(c)]
    there = [(r["first"], r["second"]) for r in tables.get("second_list", []) if r["list"] == "S8"]
    if pairs and not there and not any(r["what"] == "S8" for r in tables.get("waits", [])):
        raise R.Refused("S8 is on a list, and the tables have neither its comparisons nor why it waits; describe.py's part has to come before this one")
    for a, b in there:
        split(page, c, f"S8 {a} against {b}", A.compare(A.gather(c, a, b, pairs, same(pairs), used, {}), A.POINTS), same(pairs), parts, sources, False, may)
    labels = [(on, g, r) for on, arms, of in describe.sets(c) for g, x in parts.items() for r in describe.price_labels(x, arms, of, used)]
    for on, g, r in labels:
        page.put("price_labels_by_source", {"on": on, "group": g, "arm": r["arm"], "items": len(sources[g])} | r, OPEN if "mark" in r else may[g])
    for table, place, some in ("by_source, S8", "S10 S8", there), ("price_labels_by_source", "S10 price label", labels):
        if some:
            page.groups(table, sources, may.get)
            if CLOSED in may.values():
                page.say(place, RULED["not public"], OPEN)


def regimes_by_source(page, c, parts, sources):
    """What S8 reports first, each arm's NS under the constrained regime and on the same pairs in the free one, on each source's items (D-0419 (5), E46, E58): the
    arms of describe.py's table, and open for every source or for none, as S11 and S13."""
    twins, used, may = describe.twins(c), page.res.used, OPEN if all_or_none(sources)[0] else CLOSED
    arms = [(r["arm"], r.get("mark")) for r in page.res.tables.get("regimes", [])]
    for (arm, gone), g in ((of, g) for of in arms for g in parts):
        row = {"arm": arm, "group": g, "items": len(sources[g])}
        if gone:
            page.put("regimes_by_source", row | {"mark": gone}, OPEN)
            continue
        for regime, pairs in ("constrained", [*twins]), ("free", [*twins.values()]):
            there = (describe.gaps(c, pairs, used) > 0) & (describe.gaps(parts[g], pairs, used) > 0)
            ns = describe.ns(parts[g], arm, pairs, used)
            row |= {f"{regime}_{k}": v for k, v in over(ns, there, pairs).items()}
            scores = ns[there & ~np.isnan(ns).all(1)]
            if arm == "ppo" and len(scores):
                seed_rows(page, {"analysis": "S8", "regime": regime, "arm": arm}, g, {"mean_NS": A.over_pairs(scores), "iqm_NS": A.seeds_iqm(scores)},
                          OPEN if may == OPEN else UNSEEN)
        page.put("regimes_by_source", row | {"warning": describe.warning([*twins]), "not_yet": A.not_yet(c, arm)}, may)
    if arms:
        page.groups("regimes_by_source", sources, lambda g: may)
        if may == CLOSED:
            page.say("S10 S8 arms", MINE["arms"], OPEN)


# ------------------------------------------------------------------------------ S11 and S13: the pricing share, the static gain
def pricing(page, c, parts, sources, on, pairs):
    """S11 and 5.6 on one set of pairs: the pricing share over the store and on each source, over its own gap (E4, E12), with 5.4's two lists by pair, and
    beside it the planner's NS_h (E13) and each pair's D over the planner's profit."""
    used, few = page.res.used, describe.warning(pairs, on == DEV)
    if gone := A.not_available(c, "oracle-list"):
        page.put("pricing_share", {"on": on, "group": WHOLE, "mean": gone}, OPEN)
        page.put("beside_the_pricing_share", {"on": on, "oracle_NS_h": gone}, OPEN)
        return
    data, gap = gathered(c, parts, "oracle", "oracle-list", pairs, same(pairs), used, {})
    rows_open = all_or_none(sources)[0]
    by_pair = {WHOLE: OPEN} | dict.fromkeys(parts, OPEN if rows_open else UNSEEN)  # oracle-list's NS on a pair is that pair's pricing share
    left_out(page, f"S11, {on}", data, by_pair)
    small_gaps(page, c, f"S11, {on}", data, gap, by_pair)
    for g in (WHOLE, *GROUPS):
        row = {"on": on, "group": g, "items": len(sources[g]) if g != WHOLE else sum(map(len, sources.values()))}
        if row["items"]:
            row |= over_scored(data[g], pairs) | {"warning": few}
        page.put("pricing_share", row, OPEN if g == WHOLE or not row["items"] or rows_open else CLOSED, null="0", note="" if g == WHOLE else MINE["own gap"])
    page.groups("pricing_share", sources, lambda g: OPEN if rows_open else CLOSED)
    if gone := A.no_bound(c):
        page.put("beside_the_pricing_share", {"on": on, "oracle_NS_h": gone}, OPEN)
    else:
        to_bound = A.gather(c, "oracle", "naive", pairs, same(pairs), used, {})
        left_out(page, f"NS_h of oracle, {on}", {WHOLE: to_bound}, {WHOLE: OPEN}, NS_H)
        h = over_scored(to_bound, pairs, NS_H)
        page.put("beside_the_pricing_share", {"on": on, "oracle_NS_h": h["mean"], "oracle_NS_h_95": h["mean_95"], "pairs_with_the_bound": h["pairs"], "warning": few}, OPEN)
    for (world, seed), d, planner in zip(pairs, gap[WHOLE][:, 0], data[WHOLE].oracle[:, 0], strict=True):
        if d > 0:
            page.put("gap_over_profit", {"on": on, "pair": f"{world}/{seed}", "D_over_J_oracle": float(d / planner) if planner > 0 else None}, OPEN)


def static_gain(page, c, items, parts, sources, x):
    """S13: for each test pair the best static price's expected gain over list, summed over the items, over the pair's gap (E12, E17), and its sentence beside
    C2.1. x: C2.1's Study."""
    pairs, gain, before = x.data.pairs, {}, {}
    for world, seed in pairs:
        key = "naive", world, seed, None
        if key not in items:
            continue
        profit = items[key]["line"]["static_profit"]
        if profit is None:
            raise R.Refused(f"{called(c, key)}: its line of by_sku.jsonl has no static_profit")
        if before.setdefault(world, profit) != profit:
            raise R.Refused(f"{called(c, key)}: its static_profit differs from that of another seed of the same world, and it depends on the world alone")
        if any(own[LIST] is None for own in profit):
            raise R.Refused(f"{called(c, key)}: its static_profit has no value at the list price of some item")
        gain[world] = np.array([max(v for v in own if v is not None) - own[LIST] for own in profit])
    data, gap = gathered(c, parts, "oracle", "naive", pairs, same(pairs), page.res.used, {})
    (rows_open, store_open), drawn, everything = all_or_none(sources), len(sources["data"] | sources["weak"]), set().union(*sources.values())
    left_out(page, "S13", data, {WHOLE: OPEN} | dict.fromkeys(parts, OPEN if rows_open else UNSEEN))
    found = {}
    for g, of in {WHOLE: everything, **sources}.items():
        row = {"on": TEST, "group": g, "items": len(of)}
        if of:
            there = A.defined(data[g])
            own = [gain[w][sorted(of)].sum() / d if yes else np.nan for (w, _), d, yes in zip(pairs, gap[g][:, 0], there, strict=True)]
            row |= {k: v for k, v in over(own, there, pairs).items() if not k.startswith("iqm")}
            lowest, highest = (float(np.nanmin(own)), float(np.nanmax(own))) if row["pairs"] else (None, None)
            row |= {"lowest": lowest, "highest": highest, "warning": describe.warning(pairs)}
        yes = store_open if g == WHOLE else rows_open or not of
        page.put("static_gain", row, OPEN if yes else CLOSED, note="" if g == WHOLE else MINE["own gap"])
        found[g] = row
    page.groups("static_gain", {WHOLE: everything, **sources}, lambda g: OPEN if (store_open if g == WHOLE else rows_open) else CLOSED)
    if not (found[WHOLE]["pairs"] and x.main.n):
        page.say("S13", MINE["missing"], OPEN, sentence="S13", comparison="C2.1")
        return
    fields = {"gain": A.num(found[WHOLE]["mean"]), "range": A.span((found[WHOLE]["lowest"], found[WHOLE]["highest"])), "difference": A.num(x.main.estimate)}
    if store_open:
        page.say("S13", SAYS["S13"], OPEN, **fields)
        page.say("S13", MINE["reader"], OPEN)
    else:
        page.close("S13", SAYS["S13"].format(**fields))
        page.say("S13", RULED["S13 held back"], OPEN, items="1 item" if drawn == 1 else f"{drawn} items")


# ------------------------------------------------------------------------------------------- S12: at other prices
def rescoring(page, c, items, studies):
    """S12 (E14 to E16, E43): H2's comparisons, and each arm of tier1-v1, with a lost sale or the end stock at another price. The anchors are re-scored too, and
    nothing here reads the hindsight bound. A pair without a D above 0 as recorded is out of every NS' too (E49). Under 5.4's fallback no re-scored gap is left to
    divide by, so everything is in currency (E31)."""
    used, gone = page.res.used, A.not_available(c, "oracle")
    how, unit, digits = (RAW, "currency", 1) if gone else (A.MAIN, "NS", 3)
    first = {k: r for k, r in c.records.items() if r["campaign"] == "tier1-v1"}

    def gathered_again(view, a, b, pairs, names):
        """The two arms with the re-scored anchors, and why A.left_out leaves a pair out. In currency the gap stays the recorded one: by it S15's way puts in an
        episode that an arm lost to its own errors, `naive`'s J' plus r times D (E50)."""
        data, gap = A.gather(view, a, b, pairs, same(pairs), used, names), describe.gaps(c, pairs, used)[:, None]
        data = replace(data, oracle=np.where(gap <= 0, data.naive, data.naive + gap if gone else data.oracle))
        why = {p: MINE["recorded gap" if d <= 0 else "re-scored gap"] for p, d in zip(pairs, gap[:, 0], strict=True)}
        return data, [(r["pair"], why[r["pair"]] if r["reason"] == "D is 0 or less" else r["reason"]) for r in A.left_out(data)]

    def list_left_out(who, found):
        """5.4: the pairs that figures leave out, each reason once."""
        for pair, reason in dict.fromkeys(found):
            page.put("rescored_pairs_left_out", who | {"pair": "/".join(map(str, pair)), "reason": reason}, OPEN)
    for score, at in SCORES.items():
        view = replace(c, records={k: r | {"profit": float(rescore(items[k], **at).sum()), "hindsight_bound": np.nan} for k, r in c.records.items()})
        for name, x in studies.items():
            data, out = gathered_again(view, x.data.a, x.data.b, x.data.pairs, x.data.names)
            wide, narrow = (figures(data, alpha, how)["difference"] for alpha in (A.POINTS, A.ALPHA["H2"]))
            lost, s = {arm: n for arm, (_, n) in A.again(data, how).items()}, A.scored(data, how)
            page.put("rescored", {
                "score": score, "comparison": name, "unit": unit, "pairs": len(s.own), "estimate": wide.estimate, "interval_95": wide.ends, "interval_97.5": narrow.ends,
                "estimate_own_errors": {arm: v[0] for arm, v in wide.own.items()}, "interval_95_own_errors": {arm: v[1] for arm, v in wide.own.items()},
                "interval_97.5_own_errors": {arm: v[1] for arm, v in narrow.own.items()}, "lowest_NS": {arm: float(A.lowest(data)[arm][0]) for arm in lost},
                "episodes_lost_to_own_errors": lost}, OPEN, null="0", digits=digits)
            list_left_out({"score": score, "comparison": name}, out)
            if len(s.own):
                seed_rows(page, {"analysis": "S12", "score": score, "comparison": name}, WHOLE, seeds(x, data, how), OPEN, digits)
        for regime in dict.fromkeys(r["pricing_regime"] for r in first.values()):
            keys = [k for k, r in first.items() if r["pricing_regime"] == regime]
            pairs, out = sorted({k[1:3] for k in keys}), []
            for arm in dict.fromkeys(k[0] for k in keys):
                row = {"score": score, "regime": regime, "arm": arm}
                if words := MINE["no bound"] if arm == "hindsight" else A.not_available(c, arm):
                    page.put("rescored_arms", row | dict.fromkeys(("mean_J", "mean_NS", "iqm_NS"), words), OPEN)
                    continue
                data, lacks = gathered_again(view, arm, "naive", pairs, {})
                out += lacks if not gone else [(p, f"no episode of {name}") for name, v in data.profit.items() for p, own in zip(pairs, v, strict=True) if np.isnan(own).all()]
                profit, gap = data.profit[arm][:, 0], data.oracle - data.naive
                with np.errstate(invalid="ignore"):
                    ns = np.where(gap > 0, (profit - data.naive) / np.where(gap > 0, gap, 1), np.nan)
                j, n = over(profit, np.ones(len(pairs), bool), pairs), dict.fromkeys(("mean", "iqm"), gone) if gone else over(ns, A.defined(data), pairs)
                page.put("rescored_arms", row | {
                    "episodes": int((~np.isnan(profit)).sum()), "pairs": (j if gone else n)["pairs"], "mean_J": j["mean"], "mean_J_95": j["mean_95"], "mean_NS": n["mean"],
                    "mean_NS_95": n.get("mean_95"), "iqm_NS": n["iqm"], "iqm_NS_95": n.get("iqm_95"), "warning": describe.warning(pairs)}, OPEN)
                if arm == "ppo":
                    scores, by_seed = ns[~np.isnan(ns).all(1)], {"mean_J": A.over_pairs(profit)}
                    if len(scores) and not gone:
                        by_seed |= {"mean_NS": A.over_pairs(scores), "iqm_NS": A.seeds_iqm(scores)}
                    seed_rows(page, {"analysis": "S12"} | row, WHOLE, by_seed, OPEN)
            list_left_out({"score": score, "regime": regime}, out)
    if not gone:
        page.say("S12", SAYS["S12"], OPEN)


# ------------------------------------------------------------------------------------ S14: without erratic short-life products
def in_class(world, true_life=False):
    """The class on which pto missed its standard: a true dispersion of 0.5 or less, and a shelf life of 1 to 5 days, the book's or the true one."""
    sku, shift = world["skus"], world["shift"] or {"factor": None}
    size, zero, life = (np.array(sku[k], float) for k in ("dispersion", "zero_share", "shelf_life"))
    if true_life and shift["factor"] == "f_S":
        life = true_shelf(life, shift["value"])
    return ((1 - zero) / (1 / size + zero) <= 0.5) & (life >= 1) & (life <= 5)


def without_class(page, c, items, x, twenty):
    """S14's figure: C2.2 on the profit outside the class, over the pair's whole gap, also with the episodes that an arm lost to its own errors at its lowest
    result there (E18, E39). What the class adds follows from it and C2.2, so it is as open as the class and the rest, and on six pairs it is held back, since
    its interval would give two pairs' own values (D-0437). x: C2.2's Study. twenty: what cases() read. Returns (n, N)."""
    worlds, main = {k[1]: of["world"] for k, of in items.items()}, x.data
    classes = {w: in_class(worlds[w]) for w, _ in main.pairs}
    n, of_all = int(sum(v.sum() for v in classes.values())), sum(map(len, classes.values()))
    if not x.main.n:
        page.say("S14 C2.2", MINE["missing"], OPEN, sentence="S14", comparison="C2.2")
        return n, of_all
    outside = part(c, items, lambda of: ~in_class(of["world"]))
    data = A.gather(outside, main.a, main.b, main.pairs, same(main.pairs), page.res.used, main.names)
    data = replace(data, oracle=data.naive + (main.oracle - main.naive))
    f, s, second = figures(data)["difference"], A.scored(data), A.again(data, A.MAIN)
    pairs = [p for p, ok in zip(main.pairs, s.ok, strict=True) if ok]
    at = np.array([classes[w] for w, _ in pairs])
    may, by_seed = worst(*openness({"the class": at, "the rest": ~at}, pairs).values()), seeds(x, data)
    may = ALONE if may == LET_OUT and len(pairs) == 6 else may
    why = [MINE["digits"], *([MINE["errors"]] if f.own else []), RULED["seeds"].format(why=RULED["few" if len(items_of(~at)) < TEN else "theirs"])]
    page.put("without_class", {
        "comparison": "C2.2", "combinations": n, "of": of_all, "pairs": len(pairs), "all_products": x.main.estimate, "estimate": f.estimate,
        "interval_95": f.ends, "interval_lies": where(f.ends), "estimate_own_errors": {arm: v[0] for arm, v in f.own.items()},
        "interval_95_own_errors": {arm: v[1] for arm, v in f.own.items()}, "interval_lies_own_errors": {arm: where(v[1]) for arm, v in f.own.items()},
        "pairs_own_errors": {arm: len(own.own) for arm, (own, _) in second.items()}, "lowest_NS": {arm: float(A.lowest(data)[arm][0]) for arm in second},
        "seeds_with_its_sign": "" if may == OPEN else same_sign(by_seed["difference"], f.estimate)},
        may, null="0", hide=("lowest_NS", *(IN_WORDS if may == LET_OUT else ())), note="" if may == OPEN else "; ".join(why))
    page.put("without_class_by_pair", {"comparison": "C2.2", "by_pair": s.own[:, 0].tolist()}, UNSEEN)
    seed_rows(page, {"analysis": "S14", "comparison": "C2.2"}, "without the class", by_seed, OPEN if may == OPEN else UNSEEN)

    def show(v):
        return printed(v, 3, A.num if may == OPEN else rounded)
    page.say("S14 C2.2", SAYS["S14"], {"x": may, "interval": may}, **{f"case_{k}": printed(twenty[k], 3) for k in (1, 2, 18)}, mean=printed(twenty["mean"], 3), n=n, N=of_all,
             x=show(f.estimate), interval=show(f.ends), difference=A.num(x.main.estimate))
    if may == LET_OUT and page.stands(may):  # its interval is cut to three digits, and the second one stands in words alone
        page.say("S14 C2.2", MINE["S14"], may, where=IN_A_SENTENCE[where(f.ends)])
    for arm, (estimate, ends) in f.own.items() if page.stands(may) else ():
        page.say("S14 C2.2", (RULED if may == OPEN else MINE)["S14 own errors"], may, episodes=A.episodes(second[arm][1]), arm=A.trained(arm, x.name), x=show(estimate),
                 interval=show(ends), where=IN_A_SENTENCE[where(ends)])
    return n, of_all


# --------------------------------------------------------------------------- the two official runs of X8, or a decision
def repeated(c, key, name, used):
    """(the file, the run) of the official run that the configuration names under key, or (None, the decision) if that says that the work cannot be repeated
    (E30, E32). Never a number typed into the configuration. That it ended ok, R.other_runs holds of every run in used."""
    named = c.log.config.get(key)
    if not named:
        raise R.Refused(f"the configuration has no `{key}`, the official run that has {name}, or the decision that it cannot be made (7.1)")
    if named.startswith("D-"):
        c.log.decision(named)
        return None, named
    run = c.log.runs.get(named)
    what = "is no official run" if run is None else R.files_differ(run, []) or ("" if (run.folder / name).is_file() else f"has no {name}")
    if what:
        raise R.Refused(f"`{key}` names {named}: {what} (7.1)")
    used.add(named)
    return run.folder / name, named


def cases(c, used):
    """pto on its 20 cases (S14): the mean over the 19 that are worth stocking and the shares of the optimum that the sentences name, from the official
    repeat. Refused if the sentences' own words do not hold there."""
    file, named = repeated(c, "pto_cases", "rows.jsonl", used)
    if not file:
        return dict.fromkeys(("mean", 1, 2, 18), RULED["recorded"].format(page=PAGE_OF_THE_CASES)) | dict.fromkeys((19, 20), f"not available ({named})")
    rows = [(r["case"], r["ratio"]) for r in R.lines(file, "constructed" in c.log.config) if r["section"] == "new" and "ratio" in r]
    ratio = {n: v for n, v in rows if v is not None}
    low = sorted(n for n, v in ratio.items() if v < 0.95)
    if sorted(n for n, _ in rows) != [*range(1, 21)]:
        raise R.Refused(f"{named}: its rows.jsonl has not one row for each of the 20 cases")
    if len(ratio) != 19:
        raise R.Refused(f"{named}: {len(ratio)} of the 20 cases are worth stocking, and S14's sentence says 19 cases")
    if low != [1, 2, 18]:
        raise R.Refused(f"{named}: under 0.95 are the cases {', '.join(map(str, low))}, and S14's sentence says 1, 2 and 18")
    return {"mean": float(np.mean([*ratio.values()]))} | {n: ratio[n] for n in (1, 2, 18, 19, 20)}


def exact_share(c, used):
    """T3.3's exact pricing share (E30): (the row, its sentence, the sentence's fields). A problem counts once, with the mean over its solved rows that have a gap."""
    file, named = repeated(c, "exact_pricing_share", "quality.json", used)
    if not file:
        return {"mean": (gone := f"not available ({named})")}, gone, {}
    rows, problems = R.evidence(json.loads(file.read_text()), file, "constructed" in c.log.config), {}
    for r in rows:
        problems.setdefault(r["instance"], []).append(r)
    lives = {r["S"] for r in rows}
    solved = [r for r in rows if r["exact_free"] is not None and r["exact_list"] is not None]
    alone = [r["instance"] for r in solved if (r.get("ps_exact") is None) != (r.get("ps_planner") is None)]
    what = ("no row" if not rows else "a problem without its three seeds" if any(len(own) != 3 or len({r["seed"] for r in own}) != 3 for own in problems.values()) else
            "shelf lives that do not run from 1 to 7 days" if (min(lives), max(lives)) != (1, 7) else
            f"the exact share or the planner's own alone on {alone[0]}" if alone else
            "no solved row with a gap" if all(r.get("ps_exact") is None for r in solved) else "")
    if what:
        raise R.Refused(f"{named}: its quality.json has {what}")
    own = [[np.mean([r[k] for r in some if r.get(k) is not None]) for some in problems.values() if any(r.get(k) is not None for r in some)] for k in ("ps_exact", "ps_planner")]
    row = {f"{who}{k}": float(of(v)) for who, v in zip(("", "planner_"), own, strict=True) for k, of in (("mean", np.mean), ("lowest", min), ("highest", max))}
    row |= {"problems_solved": len({r["instance"] for r in solved}), "problems": len(problems), "cases_solved": len(solved), "cases": len(rows),
            "without_a_gap": "; ".join(f"{r['instance']} seed {r['seed']}" for r in solved if r.get("ps_exact") is None)}
    unsolved, played = sorted({r["S"] for r in rows if r not in solved}), {kind_of(r["method_free"]) for r in solved}
    text = " ".join(RULED[x] for x in ("exact share", *(["unsolved"] if unsolved else []), "played"))
    return row, text, {k: percent(v) if isinstance(v, float) else v for k, v in row.items()} | {
        "lives": A.join(map(str, unsolved)), "kinds": f"{A.join(k for k in KINDS if k in played)} plans"}


def percent(x):
    """A share in a sentence. One that is not nothing, or not all, never reads as if it were (event 4047)."""
    text = rounded(100 * x, 1)
    return "less than 0.1%" if text == "0.0" and abs(x) > A.TIE else "more than 99.9%" if text == "100.0" and x < 1 - A.TIE else f"{text}%"


# ------------------------------------------------------------------------------------------- 5.4: what the gap D is made of
def kind_of(plan):
    """4.5's kind of a plan, from the planner's own name for it, or None."""
    return next((k for k in KINDS if plan == k or plan.startswith(f"{k}-")), None)


def plans_of(arm, lines):
    """The planner's own names for its plans at the start of these episodes of one arm, pairs by items. lines: {(world ID, evaluation seed): the episode's
    line of by_sku.jsonl}. It refuses a name that 4.5 does not have, whose share would else be missing without a word, and does not say the name, which is a part
    of the planner's solution for one item (event 4054)."""
    plans = [[x["method"] for x in line["reference_report"]["skus"]] for line in lines.values()]
    if bad := [p for p, row in zip(lines, plans, strict=True) if any(kind_of(name) is None for name in row)]:
        raise R.Refused(f"{R.show((arm, *bad[0], None))}: {MINE['kind']}")
    return np.array(plans)


def shares(at, gap, money=None):
    """Of some SKU-pairs, a mask of pairs by items: the items on it, its share of the SKU-pairs and of the summed gap, and the mean over the pairs of the
    pair's own share. money: what is divided by the gap in the place of the gap itself."""
    own = np.where(at, gap if money is None else money, 0).sum(1)
    return {"at": at, "items": items_of(at), "share_of_items": float(at.mean()), "share_of_gap": float(own.sum() / gap.sum()),
            "mean_of_pairs": float((own / gap.sum(1)).mean())}


def kinds(gap, plans, together=False):
    """5.4's first list. gap, plans: pairs by items, on the pairs with a gap. together: with the two order-up-to kinds as one (E21)."""
    kind = np.array([[kind_of(p) for p in row] for row in plans], object)
    return {k: shares(kind == k, gap) for k in KINDS} | ({BOTH: shares((kind == "age-aware") | (kind == "base-stock"), gap)} if together else {})


def markdown_zero(plans):
    """(how many age-aware plans have a markdown step of zero, how many there are)."""
    aware = np.char.startswith(plans, "age-aware")
    return int((aware & np.char.endswith(plans, "-g0")).sum()), int(aware.sum())


def second_list(gap, naive, life):
    """5.4's second list. life: each item's shelf-life class. The three items are the same on every pair (E20)."""
    three = np.isin(np.arange(gap.shape[1]), np.argsort(-gap.sum(0), kind="stable")[:3])
    return {"s_loss": shares(naive < 0, gap), "naive's losses alone": shares(naive < 0, gap, -naive), "s_3": shares(np.broadcast_to(three, gap.shape), gap),
            **{k: shares(life == k, gap) for k in CLASSES}}


def without_losses(naive, money, gap):
    """Beside 13.5's triggers: each pair's money over its gap, both over the items on which `naive` did not lose money. NaN: no gap there."""
    top, over = (np.where(naive >= 0, x, 0).sum(1) for x in (money, gap))
    return np.where(over > 0, top / np.where(over > 0, over, 1), np.nan)


def made_of(naive, oracle, worlds):
    """Both lists of 5.4, over the pairs of these episodes that have a gap above zero. naive, oracle: {(world ID, evaluation seed): the episode's line of
    by_sku.jsonl}; without a report in oracle's lines there is no first list. worlds: {world ID: its file}. The lines may be those of runs that are not
    official, as in T3.3a's report on the pilot. Then the caller says beside the figures "on development worlds" and that no official run made them."""
    pairs = sorted(naive.keys() & oracle.keys())
    own, best = (np.array([lines[p]["profit_by_sku"] for p in pairs], float) for lines in (naive, oracle))
    kept = [i for i in range(len(pairs)) if best[i].sum() > own[i].sum()]
    out = {"pairs": [pairs[i] for i in kept], "left_out": [(p, "D is 0 or less") for i, p in enumerate(pairs) if i not in kept] + [
        (p, f"no episode of {'oracle' if p in naive else 'naive'}") for p in sorted(naive.keys() ^ oracle.keys())]}
    out |= {"kinds": None, "parts": None, "gap": None, "sum_of_D": 0.0, "planned_again": None, "markdown_zero": None}
    if not kept:
        return out
    gap, of = (best - own)[kept], [worlds[w] for w, _ in out["pairs"]]
    out |= {"parts": second_list(gap, own[kept], np.array([shelf_class(w["skus"]["shelf_life"]) for w in of])), "gap": gap, "sum_of_D": float(gap.sum())}
    reports = [oracle[p]["reference_report"] for p in out["pairs"]]
    if all(reports):
        plans = plans_of("oracle", {p: oracle[p] for p in out["pairs"]})
        slow = all(min(w["skus"]["lead_time"]) + (w["shift"]["value"] if (w["shift"] or {}).get("factor") == "d_L" else 0) > 1 for w in of)
        out |= {"kinds": kinds(gap, plans, slow), "planned_again": sum(r["replans"] for r in reports), "markdown_zero": markdown_zero(plans)}
    return out


def losing(naive):
    """The items on which `naive` lost money on some pair, and those on which it did not on some pair."""
    return {"losses": set(np.flatnonzero((naive < 0).any(0)).tolist()), "the rest": set(np.flatnonzero((naive >= 0).any(0)).tolist())}


def every_arm_is_frozen(log):
    """10.1, E22: whether each arm that somebody tunes, of the lists and of `models`, has a freeze that was not lifted since."""
    tuned = ({x["arm"] for rows in log.lines.values() for x in rows} | log.config["models"].keys()) - {"naive", "oracle", "oracle-list", "hindsight"}
    last = {e["data"]["name"]: e["type"] for e in log.events if e["type"] in ("freeze", "freeze_lift")}
    return all(last.get(f"arm:{arm}") == "freeze" for arm in tuned)


def lists(page, c, items, on, pairs, planned, closed=False, base=None):
    """5.4's lists on one set of pairs, [(world ID, evaluation seed)], of which `planned` were planned (E19, E23). closed: for the closed file alone, but for the
    sum of D. base: at a level of a curve these pairs without the shift, in the same order. Returns what made_of() found, with how open the row of each kind and of
    each part is as `may`."""
    def lines(arm, plans=False):
        found = {p: items[arm, *p, None] for p in pairs if (arm, *p, None) in items}
        return {p: {"profit_by_sku": of["profit"], "reference_report": of["line"]["reference_report"] if plans else None} for p, of in found.items()}
    gone = A.not_available(c, "oracle")
    naive, oracle = lines("naive"), lines("oracle", plans=not gone)
    made = made_of(naive, oracle, {k[1]: of["world"] for k, of in items.items()}) | {"may": {}}
    page.put("gap", {"on": on, "sum_of_D": made["sum_of_D"], "pairs": len(made["pairs"]), "pairs_left_out": planned - len(made["pairs"]), "planned_again": made["planned_again"]},
             OPEN, note="" if on in (TEST, DEV) else MINE["at a level"])
    neither = [(p, f"no episode of {arm}") for p in pairs if p not in naive and p not in oracle for arm in ("naive", "oracle")]
    for p, reason in sorted(made["left_out"] + neither):
        page.put("gap_pairs_left_out", {"on": on, "pair": "/".join(map(str, p)), "reason": reason.replace("oracle", "hindsight") if gone else reason}, OPEN)
    if not made["pairs"]:
        return made

    def write(name, column, of, may, figures, held=None):
        """A row for each group. Where Q-042 lets it out, the mean of the pairs' own shares is in words alone (D-0437). held: {group: what its closed row says}."""
        means = "mean_of_pairs" in figures
        for k, v in of.items():
            row = {"on": on, column: k, "items": len(v["items"]), "pairs": int(v["at"].any(1).sum())} | {f: v[f] for f in figures}
            row |= {"mean_of_pairs_lies": beside_the_share(v["mean_of_pairs"], v["share_of_gap"])} if means else {}
            small = may[k] == LET_OUT
            page.put(name, row, may[k], hide=("mean_of_pairs",) if small else (), note="; ".join([MINE["digits"], *([MINE["mean"]] if means else [])]) if small else "",
                     held=(held or {}).get(k, ""))
        page.groups(f"{name}, {on}", {k: v["items"] for k, v in of.items()}, may.get)

    parts, few, aware = made["parts"], shown({k: made["parts"][k]["items"] for k in CLASSES}), "age-aware"
    without_shift = [dict(zip(pairs, base or pairs, strict=True))[p] for p in made["pairs"]]

    def against_the_open(name, at, may):
        """E64: how open the groups that divide these SKU-pairs are beside the rows that are open already on the test pairs and at other levels."""
        there = {(name, g): gaps_of([[(i, row[i]) for i in np.flatnonzero(own).tolist()] for row, own in zip(made["gap"].tolist(), mask, strict=True)], without_shift)
                 for g, mask in at.items() if mask.any() and may[g] in (OPEN, LET_OUT)}
        large = {g: page.between((name, g), rows) for (_, g), rows in there.items() if may[g] == OPEN and g != "the rest"}  # nobody prints the rest
        if ALONE in large.values():
            return {g: worst(how, ALONE) if at[g].any() else how for g, how in may.items()}
        found = page.beside(there, [(name, g) for g in at if may[g] == OPEN])
        return {g: worst(how, found) if how == LET_OUT else large.get(g, how) for g, how in may.items()}

    def by_kind(of, there):
        """How open the kinds are by their items and stores, and which SKU-pairs a reader can tell to be behind each. E65: what the planner's public code says of the
        items that never spoil enters where their row is open: at a lead time of one day each is planned exactly, and the age-aware rule is for perishables."""
        at, never = {k: of[k]["at"] for k in KINDS}, parts["non_perishable"]["at"][[made["pairs"].index(p) for p in there]]
        may = openness(at, there)
        if few["non_perishable"] and never.any():
            if not (never & ~at["exact"]).any():
                at = {k: v & ~never for k, v in at.items()}
                may = openness(at, there, may)
            else:
                beside_it = openness({aware: at[aware], "the rest": ~(at[aware] | never)}, there, may)
                may = openness(at, there, may | {aware: beside_it[aware]})
        return at, may

    def with_both(may, of):
        return {k: UNSEEN if closed else worst(may[aware], may["base-stock"]) if k == BOTH else may[k] for k in of}
    if gone:
        page.put("gap_by_kind", {"on": on, "share_of_gap": gone}, OPEN)
    else:
        at, may = by_kind(made["kinds"], made["pairs"])
        may = made["may"] = with_both(may if closed else against_the_open("kinds", at, may), made["kinds"])
        write("gap_by_kind", "kind", made["kinds"], may, ("share_of_items", "share_of_gap", "mean_of_pairs"))
        listed = {p: line for p, line in lines("oracle-list", plans=True).items() if p in made["pairs"]}
        if on in (TEST, DEV) and listed:  # not beside a curve, whose level 0 has nearly the same pairs (event 3514)
            plans = plans_of("oracle-list", listed)
            own = kinds(np.ones(plans.shape), plans, BOTH in made["kinds"])
            write("plans_of_oracle_list", "kind", own, with_both(by_kind(own, [*listed])[1], own), ("share_of_items",))  # as open as its own items are (D-0419 (4))
        waits = on == DEV and not every_arm_is_frozen(c.log)
        page.put("markdown_zero", {"on": on, "items": len(made["kinds"][aware]["items"]), "plans": made["markdown_zero"][0], "of": made["markdown_zero"][1]},
                 CLOSED if may[aware] in (LET_OUT, ALONE) else may[aware], hide=("plans",) if waits else (), note=MINE["waits"] if waits else "")

    def of_two(k):
        its, never = parts[k]["at"], parts["non_perishable"]["at"]
        apart = k == "s_loss" and few["non_perishable"] and not (its & never).any()  # E65: `naive` loses money by what it writes off
        at = {"it": its, "the rest": ~its & ~never if apart else ~its}
        may = openness(at, made["pairs"])
        may["it"] = worst(may["it"], LET_OUT) if k == "s_3" else may["it"]
        return (may if closed else against_the_open(k, at, may))["it"]
    loss, three = of_two("s_loss"), of_two("s_3")
    may = {"s_loss": loss, "naive's losses alone": OPEN if loss == OPEN else CLOSED, "s_3": three, **{k: OPEN if yes else CLOSED for k, yes in few.items()}}
    may = dict.fromkeys(may, UNSEEN) if closed else may
    held = {k: MINE["class"].format(kind=kind) for k in CLASSES for kind, v in (made["kinds"] or {}).items()  # D-0419 (6)
            if v["items"] and page.stands(made["may"][kind]) and np.array_equal(v["at"], parts[k]["at"])}
    write("gap_by_item", "part", parts, may, ("share_of_gap", "mean_of_pairs"), held)
    made["may"] |= may
    return made


def what_ns_means(page, made, markdowns):
    """5.4's two sentences, on the test pairs (E23, E24), each figure as open as its row (E57)."""
    aware, may = (made["kinds"] or {}).get("age-aware"), made["may"]
    if aware:
        text = SAYS["5.4 kinds" if aware["items"] else "5.4 never"]
        page.say("5.4 kinds", text if markdowns else text.replace(" with expiry-triggered markdowns", ""), dict.fromkeys(("items", "gap"), may["age-aware"]),
                 items=percent(aware["share_of_items"]), gap=percent(aware["share_of_gap"]))
    page.say("5.4 items", SAYS["5.4 items"], {"loss": may["s_loss"], "three": may["s_3"]}, loss=percent(made["parts"]["s_loss"]["share_of_gap"]),
             three=percent(made["parts"]["s_3"]["share_of_gap"]))


def beside_the_triggers(page, c, items, pairs):
    """Beside 13.5's two pilot triggers: NS_dev(heuristic) and PS_dev over the items on which `naive` did not lose money, for each pair both sums (5.4). No arm
    lacks an episode here, since describe.pilot refuses such a pilot."""
    def profit(arm):
        return np.array([items[arm, *p, None]["profit"] for p in pairs])
    naive, oracle, gone = profit("naive"), profit("oracle"), A.not_available(c, "oracle-list")
    gap = oracle - naive
    ok, here = gap.sum(1) > 0, np.where(naive >= 0, gap, 0).sum(1) > 0
    rest = losing(naive[ok])
    may = OPEN if shown(rest)["the rest"] else CLOSED
    for figure, arm, null in ("NS_dev(heuristic)", "heuristic", "none"), ("PS_dev", "oracle-list", "0"):
        row = {"figure": figure, "items": len(rest["the rest"])}
        if arm == "oracle-list" and gone:
            page.put("without_naives_losses", row | {"mean": gone}, OPEN)
            continue
        own = np.where(ok, without_losses(naive, profit(arm) - naive if arm == "heuristic" else oracle - profit(arm), gap), np.nan)
        s = over(own, ok & here, pairs)
        page.put("without_naives_losses", row | {"mean": s["mean"], "mean_95": s["mean_95"], "pairs": s["pairs"], "pairs_left_out": len(pairs) - s["pairs"],
                                                 "warning": describe.warning(pairs, True)}, may, null=null)
        for i in np.flatnonzero(~(ok & here)):
            page.put("without_naives_losses_left_out", {"figure": figure, "pair": "/".join(map(str, pairs[i])), "reason": MINE["no gap here"] if ok[i] else "D is 0 or less"},
                     OPEN if may == OPEN else UNSEEN)


# ---------------------------------------------------------------------------------------------------- all of it
def add(res, c):
    """What this module puts into the result of the run that makes the confirmatory tests: tables, claims, sentences, the closed file and the numbers of items.
    It reads c and res alone and keeps nothing, since confirm.py calls it a second time for the state at a first closing note (10.3). There a refusal takes this
    part away and no outcome of a test. c: the checked records of closed blocks alone, under 5.4's fallback if there is one, as confirm.main hands them over.
    describe.add comes first, since S8's comparisons are read from its table."""
    before = {name: copy(value) for name, value in vars(res).items()}
    try:
        everything(Page(res), c)
    except R.Refused as e:
        if not res.first:
            raise
        vars(res).update(before)
        res.tables["waits"] = [*res.tables.get("waits", []), {"what": MINE["this part"], "why": str(e)}]


def everything(page, c):
    """Without C2.1 among the comparisons: S10 and the stop at a SKU's bound alone."""
    res, used = page.res, page.res.used
    items = by_item(c, used)
    like = next(k[1] for k in items), next(iter(items.values()))["world"]["skus"]["source"]
    held = {"the blocks read": (c, items, "; ".join(MINE["not closed"].format(block=b) for b, why in c.closed.items() if why))}
    for name, found in ("pilot-v1", describe.official(c, "pilot-v1")), ("dev-v1", describe.on_development_worlds(c)):  # E45
        x = A.fallback(found)
        held[name] = x, by_item(x, used, like), "" if x.records else MINE["no run"].format(campaign=name)
    over = set()
    for on, (x, of, note) in held.items():
        found, row = above_a_bound(x, of)
        over |= found
        page.put("products_held_to_the_bound", {"on": on} | row, OPEN, note=note)
    try:
        A.hold_to_bound(res, c, over)
    except R.Refused as e:
        raise R.Refused(MINE["by item"] + str(e)) from None
    dev = describe.pilot(c)
    of_dev = {k: held["pilot-v1"][1][k] for k in dev.records}

    masks = {g: np.array([SOURCE[s] == g for s in like[1]]) for g in GROUPS}
    sources = {g: set(np.flatnonzero(m).tolist()) for g, m in masks.items()}
    parts, parts_dev = ({g: part(x, of, lambda _, m=m: m) for g, m in masks.items() if m.any()} for x, of in ((c, items), (dev, of_dev)))
    let_out, ten = ({g: OPEN if yes else other for g, yes in shown(sources).items()} for other in (LET_OUT, CLOSED))
    curves = {(other, key): (x, A.shift_worlds(c, x.family, x.direction)[1]) for other, found in res.curves.items() for key, x in found.items()}
    of_table = [(name, x, same(x.data.pairs), A.home(res, name)) for name, x in res.studies.items()]
    of_table += [(f"H4 {other} {key}", x, worlds, "H4") for (other, key), (x, worlds) in curves.items() if other == "heuristic"]
    for name, x, worlds, family in sorted(of_table, key=lambda of: ORDER.index(of[0][1])):  # the order in which a small source's rows are opened (D-0437)
        split(page, c, name, x, worlds, parts, sources, A.is_judged(res.verdicts[family]), let_out)
    for (other, key), (x, worlds) in curves.items():
        if other != "heuristic" and x.family == "s_b":  # E10: the elasticity family's other curves are results about pricing too, and Q-042 does not name them (E34)
            split(page, c, f"H4 {other} {key}", x, worlds, parts, sources, False, ten)
            if CLOSED in ten.values():
                page.say(f"S10 H4 {other} {key}", RULED["not public"], OPEN)
            page.groups(f"by_source, H4 {other} {key}", sources, ten.get)
    page.groups("by_source", sources, lambda g: ALONE if let_out[g] == LET_OUT and not page.weights.get(g) else let_out[g])
    beside_pricing_claims(page, c, parts, sources, ten)
    regimes_by_source(page, c, parts, sources)
    if "C2.1" not in res.studies:
        page.finish()
        return

    main = res.studies["C2.1"]
    if not (gone := A.not_available(c, "oracle-list")):
        A.as_designed("oracle-list", A.base_pairs(c, 1, ("oracle-list",)), A.TEST_WORLDS * A.TEST_SEEDS)
    on_test, on_dev = main.data.pairs, sorted({k[1:3] for k in of_dev})
    pricing(page, c, parts, sources, TEST, on_test)
    made = lists(page, c, items, TEST, on_test, len(on_test))
    if made["pairs"]:
        what_ns_means(page, made, c.log.config.get("markdowns", True))
    aware = [made]
    if on_dev:
        pricing(page, dev, parts_dev, sources, DEV, on_dev)
        aware.append(lists(page, dev, of_dev, DEV, on_dev, len(on_dev)))
        beside_the_triggers(page, dev, of_dev, on_dev)
    else:
        page.put("gap", {"on": DEV, "pairs": 0}, OPEN, note=MINE["no run"].format(campaign="pilot-v1"))
    if not gone:
        if any(m["kinds"] and m["kinds"]["age-aware"]["items"] for m in aware):
            page.say("5.6", SAYS["5.6"], OPEN)
        if not all_or_none(sources)[0]:
            page.say("S11", RULED["not public"], OPEN)
    row, text, fields = exact_share(c, used)
    page.put("exact_pricing_share", row, OPEN)
    page.say("S11 exact pricing share", text, OPEN, **fields)
    rescoring(page, c, items, {n: res.studies[n] for n in ("C2.1", "C2.2")})
    static_gain(page, c, items, parts, sources, main)

    twenty = cases(c, used)
    n, of_all = without_class(page, c, items, res.studies["C2.2"], twenty)
    for (other, key), (x, worlds) in curves.items():
        if other == "heuristic":
            pairs = [p for p, ok in zip(x.data.pairs, A.scored(x.data).ok, strict=True) if ok]
            found = [lists(page, c, items, f"{key}, level {j}", [(at[w], s) for w, s in pairs], len(x.data.pairs), closed=j == 0, base=pairs)
                     for j, at in enumerate(worlds.values())]
            by_level = [[m["kinds"][k]["at"] for k in KINDS] for m in found if m["kinds"]]  # SKU-pair by SKU-pair: a shifted world's ID only adds to the end of its base's
            if any(not np.array_equal(level, by_level[0]) for level in by_level):
                page.say(f"8.4 {key}", SAYS["8.4"], OPEN)
        elif key == "d_L up":
            page.say(f"S14 H4 {other} {key}", twenty[19] if isinstance(twenty[19], str) else SAYS["S14 lead time"], OPEN,
                     **{f"case_{k}": printed(twenty[k], 3) for k in (18, 19, 20)})
        elif key == "f_S up":
            world = {k[1]: of["world"] for k, of in items.items()}
            level = [np.array([in_class(world[w], true_life=True) for w in at.values()]) for at in worlds.values()]
            may = CLOSED if 0 < len(items_of(level[-1])) < TO_COUNT else OPEN  # whether the number rose decides nothing, or the closing would tell it
            for j, there in enumerate(level):
                page.put("class_by_level", {"curve": key, "level": j, "combinations": int(there.sum())}, OPEN if j == 0 else may if j == len(level) - 1 else UNSEEN,
                         note=MINE["levels" if may == OPEN else "level 0"], held=MINE["few there"])
            page.say(f"S14 H4 {other} {key}", SAYS["S14 shorter"], may, MINE["S14 few"].format(n=n, N=of_all), n_J=int(level[-1].sum()), N=of_all, n=n)
    page.finish()
