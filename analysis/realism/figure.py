"""The realism report's one figure, a panel for each comparison (section 5 of docs/review_responses/T2.10a-definitions.md),
drawn from the open result.json as the report's program wrote it. Nothing is smoothed, and a row that has no result or may not be
printed says so. It needs `uv run --group figures` (D-0319).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("pdf")  # no window, on any machine (D-0319)
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import NullLocator, ScalarFormatter

from analysis.realism.figstyle import (
    BLUE,
    GRID,
    INK,
    MUTED,
    inches,
    panel_titles,
    use_paper_style,
)

WIDTH, HEIGHT = 7.0, 2.1                                 # inches, at the text's width
BOTTOM, TALL = 0.4, 1.32
PANELS = ((0.38, 1.12), (1.92, 0.82), (3.17, 1.47), (5.02, 0.78), (6.24, 0.74))  # left end and width
TITLES = ("(a) Daily sales", "(b) Zero days", "(c) Weekday pattern", "(d) Price response", "(e) High days")
Y_LABELS = ("share of selling days", "share of days", "sales over the week's mean", "price factor", "share of days")
HELD, IN_SAMPLE, RECORDED = "simulated, held out", "simulated, in-sample worlds", "recorded"
SOURCES = {"drawn from the data": "drawn", "set at the low edge": "low", "set at the high edge": "high"}


def missing(x: dict) -> str | None:
    """What stands in the place of one held-out side of a row that has no numbers in the open file."""
    if "not_printed" in x or x["verdict"] and "limit" not in x:  # closed, or open with its verdict alone
        return "not printed"
    return None if x["verdict"] else "no result"


def margin(x: dict) -> float:
    """Half of the interval, which lies evenly about the estimate (1.5). Infinite where it has no bound."""
    return math.inf if x["low"] is None else (x["high"] - x["low"]) / 2


def panels(data: dict) -> Figure:
    use_paper_style()
    fig = Figure(figsize=(WIDTH, HEIGHT))
    axes = [fig.add_axes(inches(fig, x, BOTTOM, w, TALL)) for x, w in PANELS]
    of = lambda name: [r for r in data["rows"] if r["comparison"] == name]
    daily_sales(axes[0], of("daily_sales"))
    for ax, name in ((axes[1], "zero_days"), (axes[4], "high_days")):
        marks(ax, [(g, *(side | side.get("after_the_rule", {}) for side in (r["held_out"], r["in_sample"]))) for g, r in enumerate(of(name), 1)])
        ax.set_xticks(range(1, 1 + len(of(name))))
        ax.set_xlabel("volume group")
    weekdays(axes[2], of("weekdays"))
    prices(axes[3], of("prices"))
    for ax, label in zip(axes, Y_LABELS, strict=True):
        ax.set_ylabel(label, labelpad=2)
        ax.tick_params(length=2, pad=2)
        ax.spines[["top", "right"]].set_visible(False)
    panel_titles(fig, axes, TITLES, BOTTOM + TALL + 0.08)
    keys = [Line2D([], [], color=INK, lw=1.2, label=RECORDED), Line2D([], [], color=BLUE, marker="o", ms=3, lw=0.8, label=f"{HELD}, with its interval"),
            Line2D([], [], color=BLUE, marker="o", ms=3, mfc="white", lw=0, label=IN_SAMPLE), Patch(color=GRID, label="within the limit")]
    fig.legend(handles=keys, loc="upper right", bbox_to_anchor=(1, 1.01), ncols=4, frameon=False, handlelength=1.4, columnspacing=1.2, borderpad=0.2)
    if data["data_origin"] == "simulated":
        fig.text(0.003, 0.945, "Simulated sales, not M5's", style="italic", color=INK, va="center")
    return fig


def daily_sales(ax, rows) -> None:
    """Steps between the printed counts, with each volume group's number where its curves end, or as near to it as there is room."""
    ends, without = {}, {}
    for g, r in enumerate(rows, 1):
        if why := missing(r["held_out"]):
            without.setdefault(why, []).append(str(g))
            continue
        curve = r["held_out"]["curve"]
        for side, label, color, width in (("recorded", RECORDED, INK, 1.6), ("simulated", HELD, BLUE, 0.7)):
            ax.plot(curve["x"], curve[side], drawstyle="steps-post", color=color, lw=width, label=label)
        ends[g] = math.log(curve["x"][-1])
    longest = max(ends.values(), default=0) or 1.0
    at = math.inf
    for g, end in sorted(ends.items(), key=lambda x: -x[1]):
        at = min(end, at - 0.075 * longest)
        ax.text(math.exp(at), 1.01, str(g), ha="center", va="bottom", fontsize=7, color=INK)
    if without:
        ax.text(0.98, 0.03, "\n".join(f"{why}:\ngroup {', '.join(of)}" if len(of) > 2 else f"{why}: group {', '.join(of)}" for why, of in without.items()), transform=ax.transAxes, ha="right", fontsize=7, color=MUTED)
    ax.set_xscale("log")
    ax.set_xlim(math.exp(-0.06 * longest), math.exp(1.06 * longest))
    ax.set_xticks([x for x in (1, 2, 5, 10, 20, 50, 100, 200) if x <= ax.get_xlim()[1]])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_ylim(0, 1.09)
    ax.set_xlabel("at most x units, by group")


def weekdays(ax, rows) -> None:
    """Seven days for each department, Monday first. The margin belongs to the largest of the seven gaps."""
    at, spots, days = 0, [], []
    for r in rows:
        held, worlds = r["held_out"], r["in_sample"]
        day = lambda x, d: {**x, **{side: x["curve"][side][d] for side in x["curve"]}}
        spots += [(at + 3, held, worlds)] if missing(held) else [(at + d, day(held, d), day(worlds, d)) for d in range(7)]
        days += [(at + d, "M" if d == 0 else "S" if d == 6 else "") for d in range(7)]
        ax.text(at + 3, -0.2, r["row"].replace("_", " "), transform=ax.get_xaxis_transform(), ha="center", fontsize=7, color=MUTED)
        at += 8
    marks(ax, spots, half=0.45)
    ax.set_xticks(*zip(*days, strict=True))


def prices(ax, rows) -> None:
    """The factor itself. 1: sales moved with the price as the simulator says; 0: not at all."""
    for y in (0, 1):
        ax.axhline(y, color=MUTED, lw=0.5, zorder=1)
    limit = next((r["held_out"]["limit"] for r in rows if not missing(r["held_out"])), None)
    if limit:
        ax.axhspan(*limit, color=GRID, lw=0, zorder=0)
    marks(ax, [(n, x if missing(x) else {**x, "simulated": x["estimate"]}, r["in_sample"]) for n, r in enumerate(rows) for x in [r["held_out"]]], also=(0, 1, *(limit or ())))
    ax.set_xticks(range(len(rows)), [SOURCES[r["row"]] for r in rows])
    ax.set_xlabel("source of the elasticity")


def marks(ax, spots, half: float = 0.4, also=()) -> None:
    """At each place: the recorded value with its limit shaded, the held-out side with its interval, and the in-sample side as
    a hollow marker. An interval without a bound reaches the panel's edges. `also`: values that have to be in view."""
    held = [(x, a) for x, a, _ in spots if a.get("simulated") is not None]
    worlds = [(x + half / 2, b) for x, _, b in spots if b.get("simulated") is not None]
    ends = [*also, *(b["simulated"] for _, b in worlds), *(v for _, a in held for m in [0.0 if a["low"] is None else margin(a)] for v in (a["simulated"] - m, a["simulated"] + m))]
    for x, a in held:
        if "recorded" in a:
            ends += [a["recorded"] - a["limit"], a["recorded"] + a["limit"]]
            ax.add_patch(Rectangle((x - half, a["recorded"] - a["limit"]), 2 * half, 2 * a["limit"], color=GRID, lw=0, zorder=0))
            ax.plot([x - half, x + half], [a["recorded"]] * 2, color=INK, lw=1.2, solid_capstyle="butt", label=RECORDED, zorder=2)
    ends = ends or [0.0, 1.0]  # no row to be drawn
    room = 0.06 * (max(ends) - min(ends) or 1.0)
    ax.set_ylim(min(ends) - room, max(ends) + room)
    low, high = ax.get_ylim()
    for x, a in held:
        ax.vlines(x, max(low, a["simulated"] - margin(a)), min(high, a["simulated"] + margin(a)), color=BLUE, lw=0.8, label="held out interval", zorder=3)
    for places, label, face in ((held, HELD, BLUE), (worlds, IN_SAMPLE, "white")):
        ax.plot([x for x, _ in places], [a["simulated"] for _, a in places], ls="", marker="o", ms=2.6, mfc=face, mec=BLUE, mew=0.7, label=label, zorder=4)
    for x, a, _ in spots:
        if why := missing(a):
            ax.text(x, (low + high) / 2, why, rotation=90, ha="center", va="center", fontsize=7, color=MUTED)
    ax.set_xlim(min(x for x, *_ in spots) - 0.6, max(x for x, *_ in spots) + 0.6)


def draw(source, target) -> None:
    fig = panels(json.loads(Path(source).read_text()))
    fig.savefig(target, metadata={"CreationDate": None})  # so that the same numbers give the same file
