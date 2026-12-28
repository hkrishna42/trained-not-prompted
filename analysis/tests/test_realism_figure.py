"""T2.10a: the figure (analysis/realism/figure.py), drawn from the open file that the report's program wrote on simulated sales."""
import json
import math

import numpy as np
import pytest
from realism_kit import reported

pytest.importorskip("matplotlib", reason="drawing needs `uv run --group figures` (D-0319)")
from analysis.realism import figure

GROUPS = 5


@pytest.fixture(scope="module")
def data():
    return json.loads((reported() / "result.json").read_text())


@pytest.fixture(scope="module")
def closed():
    """A report in which no row by volume group may be printed."""
    return json.loads((reported(False) / "result.json").read_text())


def of(data, name):
    return [r for r in data["rows"] if r["comparison"] == name]


def drawn(ax, label):
    """{x: y} of every line with this label in a panel."""
    return {float(x): float(y) for line in ax.get_lines() if line.get_label() == label for x, y in zip(*line.get_data(), strict=True)}


def test_five_panels_left_to_right_on_one_baseline(data):
    fig = figure.panels(data)
    boxes = [ax.get_position() for ax in fig.axes]
    assert len(boxes) == 5 and [b.x0 for b in boxes] == sorted(b.x0 for b in boxes)
    assert len({(round(b.y0, 9), round(b.height, 9)) for b in boxes}) == 1
    assert fig.get_size_inches()[0] == pytest.approx(figure.WIDTH) and figure.WIDTH <= 7.16


def test_the_curves_are_the_files(data):
    """(a): every count that the open file has, at its share, for five groups and two sides; nothing between them but steps."""
    lines = figure.panels(data).axes[0].get_lines()
    for side, label in (("recorded", "recorded"), ("simulated", "simulated, held out")):
        mine = [line for line in lines if line.get_label() == label]
        assert len(mine) == GROUPS and {line.get_drawstyle() for line in mine} == {"steps-post"}
        for line, r in zip(mine, of(data, "daily_sales"), strict=True):
            assert line.get_ydata().tolist() == r["held_out"]["curve"][side] and line.get_xdata().tolist() == r["held_out"]["curve"]["x"]


def test_the_marks_are_the_files(data):
    """(b) to (e): the held-out side, the in-sample side as a hollow marker, the recorded value, and the interval. For the price
    response only a verdict is open in-sample, so it has no marker there."""
    half = lambda x: (x["high"] - x["low"]) / 2
    fig = figure.panels(data)
    for ax, name, look in ((fig.axes[1], "zero_days", "after_the_rule"), (fig.axes[4], "high_days", None)):
        rows = [{side: r[side][look] if look else r[side] for side in ("held_out", "in_sample")} for r in of(data, name)]
        assert drawn(ax, "simulated, held out") == {float(g): r["held_out"]["simulated"] for g, r in enumerate(rows, 1)}
        assert sorted(drawn(ax, "simulated, in-sample worlds").values()) == sorted(r["in_sample"]["simulated"] for r in rows)
        assert sorted(drawn(ax, "recorded").values()) == sorted(x for r in rows for x in [r["held_out"]["recorded"]] * 2)
        bars = sorted((float(low), float(high)) for seg in ax.collections if seg.get_label() == "held out interval" for (_, low), (_, high) in seg.get_segments())
        assert np.array(bars) == pytest.approx(np.array(sorted((r["held_out"]["simulated"] - half(r["held_out"]), r["held_out"]["simulated"] + half(r["held_out"])) for r in rows)))
    week = drawn(fig.axes[2], "simulated, held out")
    assert list(week.values()) == [x for r in of(data, "weekdays") for x in r["held_out"]["curve"]["simulated"]] and len(week) == 21
    assert list(drawn(fig.axes[2], "simulated, in-sample worlds").values()) == [x for r in of(data, "weekdays") for x in r["in_sample"]["curve"]["simulated"]]
    factors = [r["held_out"]["estimate"] for r in of(data, "prices") if "estimate" in r["held_out"]]
    assert list(drawn(fig.axes[3], "simulated, held out").values()) == factors and len(factors) == 2 and not drawn(fig.axes[3], "simulated, in-sample worlds")


def test_the_price_panel_shows_0_and_1_and_the_limits(data):
    ax = figure.panels(data).axes[3]
    low, high = ax.get_ylim()
    assert low < 0 and high > 3 ** (1 / 3)
    assert sorted(line.get_ydata()[0] for line in ax.get_lines() if line.get_label().startswith("_")) == [0, 1]


def ending_together(data):
    """Three groups whose curves end at the same count, and the slowest alone at 1."""
    data = json.loads(json.dumps(data))
    curves = [r["held_out"]["curve"] for r in of(data, "daily_sales")]
    for c, n in zip(curves, (12, 12, 12, 3, 1), strict=True):
        c |= {k: v[:n] for k, v in c.items()}
    return data


@pytest.mark.parametrize("made", ["as it is", "ending together", "nothing by volume group", "no result anywhere"])
def test_no_two_texts_lie_on_each_other(data, closed, made):
    """Tick labels, axis labels, titles and the key, as they are printed, also when many rows are not."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    data = {"as it is": lambda: data, "ending together": lambda: ending_together(data), "nothing by volume group": lambda: closed,
            "no result anywhere": lambda: {**data, "rows": [{**r, "held_out": NONE, "in_sample": NONE} for r in data["rows"]]}}[made]()
    fig = figure.panels(data)
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    ticks = [t.label1 for ax in fig.axes for axis in (ax.xaxis, ax.yaxis) for t in axis.get_major_ticks() if min(axis.get_view_interval()) <= t.get_loc() <= max(axis.get_view_interval())]
    texts = ticks + [t for ax in fig.axes for t in (ax.xaxis.label, ax.yaxis.label, *ax.texts)] + fig.texts + fig.legends[0].get_texts()
    boxes = [(t.get_text(), t.get_window_extent(canvas.get_renderer())) for t in texts if t.get_text()]
    page = fig.bbox
    assert not [a for a, b in boxes if not (page.x0 <= b.x0 and b.x1 <= page.x1 and page.y0 <= b.y0 and b.y1 <= page.y1)]
    assert not [(a, b) for n, (a, one) in enumerate(boxes) for b, two in boxes[:n] if one.overlaps(two)]


NONE = {"items": 3, "verdict": None, "why_none": "fewer than five items"}


def test_a_row_that_is_not_drawn_says_why(data, closed):
    """An empty place could pass for an oversight. Whether a row has no result or may not be printed are two things (1.6, 5)."""
    said = lambda d, panel: [text.get_text() for text in figure.panels(d).axes[panel].texts]
    assert said(data, 3).count("not printed") == 1 and "no result" not in said(data, 3) and not {"no result", "not printed"} & set(said(data, 1))
    without = json.loads(json.dumps(data))
    for name, n in (("prices", 2), ("zero_days", 4), ("daily_sales", 1), ("daily_sales", 3)):
        of(without, name)[n] |= {"held_out": NONE, "in_sample": NONE}
    assert said(without, 3).count("no result") == 1 == said(without, 1).count("no result") and "no result: group 2, 4" in said(without, 0)
    assert said(closed, 1).count("not printed") == 5 == said(closed, 4).count("not printed") and "not printed: group 1, 2, 3, 4, 5" in " ".join(said(closed, 0)).replace("\n", " ")
    assert not figure.panels(closed).axes[0].get_lines() and len(drawn(figure.panels(closed).axes[2], "simulated, held out")) == 21


def test_a_row_of_which_the_verdict_alone_is_open_is_not_drawn(data):
    """T2.10a-expected.md, 17: its numbers rest on days of too few items, on both sides."""
    withheld = {"the numbers of this row": "fewer than five items have a high day"}
    rows = [{**r, "held_out": {"items": 10, "verdict": "not settled", "a_difference_is_there": False, "withheld": withheld, "says": []}, "in_sample": {"items": 10, "verdict": "no flag (in-sample)", "withheld": withheld}}
            if r["comparison"] != "prices" and r["row"] in ("volume group 2", "FOODS_3") else r for r in data["rows"]]
    axes = figure.panels({**data, "rows": rows}).axes
    said = [[text.get_text() for text in ax.texts] for ax in axes]
    assert "not printed: group 2" in said[0] and [of.count("not printed") for of in said[1:]] == [1, 1, 1, 1] and not [t for of in said for t in of if "no result" in t]  # one price row is closed
    assert len(drawn(axes[1], "simulated, held out")) == 4 == len(drawn(axes[4], "simulated, held out")) and len(drawn(axes[2], "simulated, held out")) == 14 == len(drawn(axes[2], "simulated, in-sample worlds"))


def test_an_interval_without_a_bound_reaches_the_panels_edges(data):
    changed = json.loads(json.dumps(data))
    of(changed, "prices")[1]["held_out"] |= {"low": None, "high": None}
    ax = figure.panels(changed).axes[3]
    bars = [seg for c in ax.collections if c.get_label() == "held out interval" for seg in c.get_segments()]
    assert any((float(low), float(high)) == tuple(ax.get_ylim()) for (_, low), (_, high) in bars) and all(math.isfinite(v) for v in np.ravel(bars))


def test_the_limits_are_shaded(data):
    ax = figure.panels(data).axes[1]
    shaded = sorted((round(p.get_y(), 9), round(p.get_y() + p.get_height(), 9)) for p in ax.patches)
    rows = [r["held_out"] for r in of(data, "zero_days")]
    assert shaded == sorted((round(r["after_the_rule"]["recorded"] - r["limit"], 9), round(r["after_the_rule"]["recorded"] + r["limit"], 9)) for r in rows)


def test_a_figure_from_simulated_sales_says_so_itself(data):
    """It can be cut out of its report."""
    said = lambda d: " ".join(text.get_text() for text in figure.panels(d).texts)
    assert "Simulated sales" in said(data) and "Simulated sales" not in said({**data, "data_origin": "fitted-M5"})


def test_the_file(data, tmp_path):
    """A PDF with embedded TrueType fonts, the same bytes from the same numbers, made without a window."""
    import matplotlib
    source = tmp_path / "in.json"
    source.write_text(json.dumps(data))
    for name in ("one.pdf", "two.pdf"):
        figure.draw(source, tmp_path / name)
    made = (tmp_path / "one.pdf").read_bytes()
    assert made.startswith(b"%PDF") and made == (tmp_path / "two.pdf").read_bytes() and b"/Type3" not in made and b"CreationDate" not in made
    assert matplotlib.get_backend().lower() == "pdf"
