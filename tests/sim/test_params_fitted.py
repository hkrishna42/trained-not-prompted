"""storegym.params.load on what T2.4 adds to the parameter file (env_spec 0 and 16 item 15; T2.6c-gaps.md, 2.10 point 4;
V19): each SKU has an elasticity source, the source is the one that 5.2's rule gives, and every k lies in 0.01 to
1,000,000. The rules for the 48 rows are in test_params.py, whose file has nothing fitted in it and goes on loading.

The files are the simulated ones of the world generator's kit (tests/worlds/worldkit.py): TINY has one SKU of each source.
A message names no value: the lab prints refusals, and the store's items stay out of the repository (D-0307)."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest
import simkit as K

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parents[1] / "worlds")]
import worldkit

SOURCES = ["data", "weak", "edge_inelastic", "edge_elastic", "wrong_sign"]


@pytest.fixture(params=["TINY", "FULL"])
def t(request):
    return worldkit.tables(getattr(worldkit, request.param))


@pytest.fixture
def doc(t):
    """The parameter file, for a test to change."""
    return t.params


@pytest.fixture
def load(tmp_path, doc):
    def go():
        (tmp_path / "params.json").write_text(json.dumps(doc))
        return K.sg().params.load(tmp_path / "params.json")
    return go


@pytest.fixture
def refused(load, t):
    def go(field):
        with pytest.raises(ValueError) as e:
            load()
        text = str(e.value)
        rows = [*t.params["fitted"]["skus"], *t.params["fitted"]["item_stores"]]
        short = {repr(abs(v)) for row in rows for v in row.values() if isinstance(v, float)} - {"0.01", "0.5", "5.1", "5.2"}  # limits and sections
        assert re.search(rf"\b{field}\b", text) and not worldkit.fitted_shown(t, text) and not short & worldkit.decimals_in(text), text
        return text
    return go


def test_the_simulated_file_loads_and_has_every_source(doc, load):
    assert len(load()) == 48
    assert {x["source"] for x in doc["fitted"]["skus"]} == set(SOURCES)


@pytest.mark.parametrize("nothing", ["missing", None, ""], ids=["missing", "null", "empty"])
def test_a_sku_without_a_source_is_refused(doc, load, refused, nothing):
    for x in (doc["fitted"]["skus"][0], doc["fitted"]["skus"][-1]):
        was = x.pop("source")
        if nothing != "missing":
            x["source"] = nothing
        refused("source")
        x["source"] = was
    assert load()


def test_a_source_that_the_rule_does_not_give_is_refused(doc, load, refused):
    """5.2's rule on the SKU's own beta_tilde and s, with the band of its class. Every other source is wrong, for each SKU."""
    for x in doc["fitted"]["skus"]:
        was = x["source"]
        for other in SOURCES:
            if other != was:
                x["source"] = other
                refused("source")
        x["source"] = was
    assert load()


def test_the_rule_reads_the_estimate_and_the_band_and_not_only_the_word(doc, load, refused):
    """The source stays and what it follows from changes: s past s_max, the estimate past the band's end, or the band."""
    x = next(x for x in doc["fitted"]["skus"] if x["source"] == "data")
    for key, value in (("s", 0.5001), ("beta_tilde", -99.0), ("beta_tilde", 0.25)):
        was, x[key] = x[key], value
        refused("source")
        x[key] = was
    band = doc["classification_band"]
    band["deviation_decision"] = "D-0000"  # so that P30 may differ from the band (5.2 step 0)
    assert load()
    for c in ("perishable", "non_perishable"):
        was, band[c] = band[c], [0.0001, 0.0002]
        refused("source")
        band[c] = was


@pytest.mark.parametrize("k", [float(np.nextafter(0.01, 0)), 0.001, 0.0, -1.0, float(np.nextafter(1e6, 2e6)), 1e9])
def test_a_k_outside_its_range_is_refused(doc, load, refused, k):
    for row in (doc["fitted"]["item_stores"][0], doc["fitted"]["item_stores"][-1]):
        was, row["k"] = row["k"], k
        refused("k")
        row["k"] = was
    assert load()


@pytest.mark.parametrize("k", [0.01, 1_000_000, 1e6])
def test_both_ends_of_ks_range_are_accepted(doc, load, refused, k):
    for value in (0.001, k):  # the first shows that these are the values the rule reads
        for row in doc["fitted"]["item_stores"]:
            row["k"] = value
        assert refused("k") if value != k else load()


def test_every_fault_is_named_at_once(doc, refused):
    """As for the rows: one refusal lists all that is wrong."""
    del doc["fitted"]["skus"][0]["source"]
    doc["fitted"]["item_stores"][-1]["k"] = 0.001
    del worldkit.row_of(doc, "P31")["label"]
    text = refused("source")
    assert re.search(r"\bk\b", text) and "P31" in text
