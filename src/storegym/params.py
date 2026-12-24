"""The parameter-file loader (env_spec section 0, 5.2 step 0, section 16 item 15; D-0036, D-0093, D-0130,
D-0140, D-0145). The world generator (T2.6) calls load() before it builds anything, so a file section 0
forbids never produces a world. The loader checks format only: whether a DATA row's file is registered
with the harness is scripts/check_param_file.py's check (D-0145).

Not yet enforced, waiting for T2.4's per-SKU format and its tests: a SKU without an elasticity source,
and a source that disagrees with section 5.2's rule (elasticity_source below is that rule).
"""
from __future__ import annotations

import json
from pathlib import Path

LABELS = ("DATA", "CITED", "ASSUMPTION")
# Section 15's 48 IDs: P01-P08, P10-P22, P25-P28, P30-P47, P50-P54 (P09, P23, P24, P29 do not exist).
IDS = ([f"P{i:02d}" for i in range(1, 9)] + [f"P{i}" for i in range(10, 23)] + [f"P{i}" for i in range(25, 29)]
       + [f"P{i}" for i in range(30, 48)] + [f"P{i}" for i in range(50, 55)])


def _given(x) -> bool:
    return x not in (None, "", [], {})


def _row_errors(r: dict) -> list[str]:
    pid, label = r["id"], r.get("label")
    if label not in LABELS:
        return [f"{pid}: no label (one of {LABELS} is required; section 0)"]
    if label == "DATA":
        src = r.get("source") or {}
        return [f"{pid}: a DATA parameter needs its {key} (section 0)"
                for key in ("registered_data_file", "field") if not _given(src.get(key))]
    has_range = _given(r.get("range")) or _given(r.get("spec_range"))
    if label == "ASSUMPTION":
        return [] if has_range else [f"{pid}: an ASSUMPTION needs a range (section 0)"]
    errors = []  # CITED
    cited = r.get("cited")
    if not (isinstance(cited, list) and cited and all(
            isinstance(c, dict) and all(_given(c.get(k)) for k in ("ref", "locator", "decision")) for c in cited)):
        errors.append(f"{pid}: a CITED parameter needs refs, each with a locator and a decision (section 0)")
    basis = r.get("range_basis")
    if has_range and not (isinstance(basis, dict) and basis.get("label") == "ASSUMPTION" and _given(basis.get("decision"))):
        errors.append(f"{pid}: a CITED parameter that keeps a range records it as an ASSUMPTION with the "
                      f"decision that set it, in range_basis (section 0, D-0130)")
    return errors


def load(path) -> dict:
    """Read a parameter file and return its rows keyed by parameter ID. Raises ValueError naming every
    parameter that breaks a rule of section 0 or 5.2 step 0."""
    d = json.loads(Path(path).read_text())
    rows = d.get("parameters") if isinstance(d, dict) else None
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows):
        raise ValueError("parameter file: 'parameters' must be a list of rows, each with an 'id'")
    errors, by_id = [], {}
    for r in rows:
        if r["id"] in by_id:
            errors.append(f"{r['id']}: listed twice")
        elif r["id"] not in IDS:
            errors.append(f"{r['id']}: not a parameter of section 15")
        by_id[r["id"]] = r
    errors += [f"{pid}: missing, so it has no label (section 0)" for pid in IDS if pid not in by_id]
    for pid in IDS:
        if pid in by_id:
            errors += _row_errors(by_id[pid])
    # Section 5.2 step 0: P30 equals the classification band recorded before T2.4 read any M5 sales,
    # unless the file cites the deviation decision that changed it.
    band, p30 = d.get("classification_band"), by_id.get("P30", {})
    if not isinstance(band, dict):
        errors.append("P30: the file records no classification_band (5.2 step 0)")
    elif not _given(band.get("deviation_decision")):
        default = p30.get("default") or {}
        if any(default.get(c) != band.get(c) for c in ("perishable", "non_perishable")):
            errors.append("P30: its default differs from the recorded classification band, and the file cites no "
                          "deviation_decision (5.2 step 0)")
    if errors:
        raise ValueError("parameter file refused:\n  " + "\n  ".join(errors))
    return by_id


def assign_params(rows: dict) -> dict:
    """The assignment rules' parameters (storegym.assign.DEFAULTS' shape) from loaded rows: P33, P34,
    P35, P36, P38 and P42's defaults."""
    return {
        "case_pack_grid": rows["P33"]["default"],
        "kappa_pack": rows["P34"]["default"],
        "pack_min": rows["P42"]["default"],
        "shelf_days": {"short": rows["P35"]["default"], "medium": rows["P36"]["default"]},
        "lead_time": rows["P38"]["default"],
    }


def elasticity_source(beta_tilde: float, s: float, band) -> str:
    """Section 5.2 step 2: a SKU's elasticity source from its raw estimate, the standard error of its log
    and its class's classification band (g_lo, g_hi). s_max = 0.5."""
    g_lo, g_hi = band
    if beta_tilde >= 0:
        return "wrong_sign"
    if -beta_tilde < 1 / g_hi:
        return "edge_inelastic"
    if -beta_tilde > 1 / g_lo:
        return "edge_elastic"
    return "data" if s <= 0.5 else "weak"
