"""Writes the tables of docs/review_responses/T3.1-round1.md from result.json files, between marker lines, so
that no figure in them is typed: section 3's from the second comparison run, section 8's from the third and from the
paired run. Run from the repository root:

    python experiments/tests/tables_t31.py <second run>/result.json <third run>/result.json <paired run>/result.json"""
import json
import re
import sys
from pathlib import Path

DOC = Path("docs/review_responses/T3.1-round1.md")
STARTS, END = [f"<!-- tables{k}: experiments/tests/tables_t31.py -->\n" for k in ("", ", third run", ", paired")], "<!-- end of tables -->\n"
CLASSES = {"short": "Short life", "medium": "Medium life", "non_perishable": "Non-perishable", "all": "All 50 SKUs"}


def comparison(path):
    m = json.loads(path.read_text())["metrics"]
    table, out = m["table"], [f"All from `{path.parent.name}/result.json`. Means over seeds 0 to 9; `se` is the standard error over the 10 paired seeds.\n"]
    for c, title in CLASSES.items():
        out += [f"\n**{title}**\n", "",
                ("| | estimate / true | days below list | days below own base | written off / received | demand lost | orders per SKU-episode "
                "| empty at the end: pays / does not, of | profit an episode | minus (a) (se) | seeds above (a) |"),
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for v in "abcdefg":
            r = table[f"{v}|attempt_0|{c}"]
            d = r["profit_minus_a"]
            out.append(f"| ({v}) | {r['estimate_over_true_at_1_a_day_or_more']:.3f} | {r['below_list']:.1%} | {r['marked_down_below_base']:.1%} | "
                       f"{r['spoiled_over_received']:.1%} | {r['lost_over_demand']:.1%} | {r['orders_per_sku_episode']:.1f} | "
                       f"{r['empty_last_30_pays_at_true_rate']} / {r['empty_last_30_does_not_pay']}, of {r['sku_episodes']} | {r['profit_per_episode']:.0f} | "
                       + ("" if v == "a" else f"{d['mean']:+.0f} ({d['se']:.0f})") + f" | {'' if v == 'a' else str(d['seeds_above_0']) + ' of 10'} |")
    out += ["\n**Rule 1: the short-life estimate over the true mean, SKUs at 1 a day or more**\n", "",
            "| | markdowns on | every `D` = 0 | gap | true demand at list, all days | the same, days not sold out | days sold out | profit with `D` = 0, minus (a) (se) |",
            "|---|---|---|---|---|---|---|---|"]
    for v in "abcdefg":
        on, off = (table[f"{v}|{k}|short"] for k in ("attempt_0", "no_markdowns"))
        q, e, whole = on["true_demand_at_list_over_true_at_1_a_day_or_more"], "estimate_over_true_at_1_a_day_or_more", table[f"{v}|no_markdowns|all"]["profit_minus_a"]
        out.append(f"| ({v}) | {on[e]:.3f} | {off[e]:.3f} | {abs(on[e] - off[e]):.3f} | {q['all_days']:.3f} | {q['days_not_sold_out']:.3f} | "
                   f"{on['share_of_days_sold_out_at_1_a_day_or_more']:.1%} | {whole['mean']:+.0f} ({whole['se']:.0f}) |")
    out += ["\n**Rule 2: SKUs that pay by the case rule at their true rate, and are dropped all the same**\n", "",
            ("| | SKUs | SKU-days dropped | SKU-episodes ever dropped | spells (open at the end) | median closed spell, days | longest, days "
            "| dropped days on an estimate from 7 days or fewer | share of days dropped, by SKU (`x`) |"), "|---|---|---|---|---|---|---|---|---|"]
    for k, r in m["dropped_although_it_pays_at_true_rate"].items():
        v, c = k.split("|")
        by = "; ".join(f"{i} ({s['x']:.2f}): {s['share_of_days_dropped']:.0%}" for i, s in r["by_sku"].items())
        out.append(f"| ({v}) {c} | {r['skus_that_pay_at_true_rate']} | {r['share_of_sku_days_dropped']:.1%} | {r['sku_episodes_ever_dropped']} of {r['sku_episodes']} | "
                   f"{r['spells']} ({r['spells_open_at_the_end']}) | {r['median_days_of_a_closed_spell']:g} | {r['longest_spell_days']} | "
                   f"{r['share_of_dropped_days_on_estimates_from_7_days_or_fewer']:.0%} | {by} |")
    (note, noise), = m["weekday_factor_rms_error_true_value_1"].items()
    out += [f"\n**Weekday factors, whose true value is 1: root mean square error.** {note}.\n", "", "| sales rate | (d) | (e) | (f) | (g) |", "|---|---|---|---|---|"]
    out += [f"| {k} | " + " | ".join(f"{r[v]:.2f}" for v in "defg") + " |" for k, r in noise.items()]
    out += ["\n**SKUs that do not pay at their true rate:** " + "; ".join(
        f"{r['does_not_pay_at_true_rate']} of {r['skus']} {c}" for c, r in m["declined_at_the_true_rate"].items()) + ".\n"]
    return out


def paired(path):
    m = json.loads(path.read_text())["metrics"]
    out = [f"All from `{path.parent.name}/result.json`; shares of the SKU's true mean, mean (lowest to highest SKU-episode).\n", "",
           ("| | class, sales rate | `r` | SKU-episodes | days below list | the correction's error | the arm's estimate, third run minus second "
            "| estimate with markdowns on minus off |"), "|---|---|---|---|---|---|---|---|"]
    for k, r in m["errors"].items():
        v, c, speed, band = k.split("|")
        a, b = (f"{x['mean']:+.1%} ({x['min']:+.1%} to {x['max']:+.1%})" for x in (r["error"], r["estimate"]))
        out.append(f"| ({v}) | {c}, {speed} | {band[2:]} | {r['sku_episodes']} | {r['below_list']:.1%} | {a} | {b} | {r['on_minus_off']:+.1%} |")
    out += ["\n**Gain over (a), profit an episode**\n", "", "| | class | second run | third run | change (se) | seeds with a larger gain |", "|---|---|---|---|---|---|"]
    out += [f"| ({k[0]}) | {CLASSES[k[2:]]} | {r['second']:+.0f} | {r['third']:+.0f} | {r['change']:+.0f} ({r['se']:.0f}) | {r['seeds_with_a_larger_gain']} of 10 |"
            for k, r in m["gains"].items() if k[0] != "a"]
    return [*out, ""]


text = DOC.read_text()
assert text.count(END) == len(STARTS)
for start, write, name in zip(STARTS, (comparison, comparison, paired), sys.argv[1:], strict=True):
    assert text.count(start) == 1
    lines = "\n".join(write(Path(name))).replace("\n\n\n", "\n\n")
    text = re.sub(re.escape(start) + ".*?" + re.escape(END), lambda _, s=start, x=lines: s + x + END, text, flags=re.DOTALL)
DOC.write_text(text)
