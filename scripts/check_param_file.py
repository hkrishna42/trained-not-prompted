"""Check a parameter file against env_spec section 15 and the citation ledger, and count its labels.

Usage: uv run python scripts/check_param_file.py [configs/params/operating_t25.json]

What it checks (env_spec section 0 and 15; D-0036):
- the spec's sha256 is the one the file declares, so a changed spec forces a revision;
- the file has exactly the spec's 48 parameter IDs, each with the spec's label, and, for ASSUMPTION
  rows, the spec's default and range text verbatim;
- every ASSUMPTION row has a range; every CITED row names a ref, a locator and a decision; every DATA
  row points at its spec row (its registered data file is counted as pending until T2.4 fills it);
- every ref the file names is recorded as verified in the ledger, and every decision exists;
- the classification band equals P30's default.

This is not the simulator's loader (T2.3) and does not replace T2.2's loader tests.
Outputs go to $HARNESS_RUN_DIR when the harness sets it; otherwise only to stdout.
"""
import collections
import glob
import hashlib
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def spec_rows(text: str) -> dict:
    sec = text[text.index("\n## 15. "):text.index("\n## 16. ")]
    rows = {}
    for line in sec.splitlines():
        if re.match(r"^\| P\d\d \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
            if len(cells) not in (5, 6):
                raise SystemExit(f"cannot parse spec row: {line[:80]}")
            rows[cells[0]] = cells
    return rows


def verified_refs() -> dict:
    refs = {}
    for f in sorted(glob.glob(str(ROOT / "harness" / "ledger" / "*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            e = json.loads(line)
            if e.get("type") == "ref":
                refs[e["data"]["key"]] = e["data"].get("verified", False)  # latest record wins
    return refs


def main(path: str) -> int:
    doc = json.loads((ROOT / path).read_text(encoding="utf-8"))
    spec_bytes = (ROOT / doc["spec"]["path"]).read_bytes()
    problems = []
    if hashlib.sha256(spec_bytes).hexdigest() != doc["spec"]["sha256"]:
        problems.append("spec sha256 differs from the one the file declares: revise the file against the new spec")
    rows = spec_rows(spec_bytes.decode("utf-8"))
    params = {p["id"]: p for p in doc["parameters"]}
    if len(params) != len(doc["parameters"]):
        problems.append("duplicate parameter IDs in the file")
    for pid in sorted(set(rows) ^ set(params)):
        problems.append(f"{pid}: in {'spec only' if pid in rows else 'file only'}")

    refs = verified_refs()
    decisions = {pathlib.Path(f).name[:6] for f in glob.glob(str(ROOT / "docs" / "decisions" / "D-*.md"))}
    labels, pending = collections.Counter(), []
    for pid, p in sorted(params.items()):
        if pid not in rows:
            continue
        cells, label = rows[pid], p.get("label")
        labels[label] += 1
        if label not in ("DATA", "CITED", "ASSUMPTION"):
            problems.append(f"{pid}: no valid label")
        relabel = label == "CITED" and cells[2] == "ASSUMPTION" and (p.get("cited") or {}).get("decision")
        if label != cells[2] and not relabel:
            problems.append(f"{pid}: label {label} but the spec says {cells[2]}")
        if label == "DATA":
            if not p.get("source", {}).get("spec_row"):
                problems.append(f"{pid}: DATA without a source")
            if not p["source"].get("registered_data_file"):
                pending.append(pid)
            continue
        if p.get("spec_default") != cells[3] or p.get("spec_range") != cells[4]:
            problems.append(f"{pid}: default or range text differs from the spec")
        if label == "ASSUMPTION" and not p.get("spec_range"):
            problems.append(f"{pid}: ASSUMPTION without a range")
        cited = p.get("cited")
        if label == "CITED" and not (cited and cited.get("ref") and cited.get("locator") and cited.get("decision")):
            problems.append(f"{pid}: CITED without ref, locator and decision")
        for ev in p.get("evidence", []) + ([cited] if cited else []):
            if not refs.get(ev["ref"]):
                problems.append(f"{pid}: ref {ev['ref']} is not a verified ref in the ledger")
            if not ev.get("locator"):
                problems.append(f"{pid}: ref {ev['ref']} has no locator")
        for d in p.get("decisions", []):
            if d not in decisions:
                problems.append(f"{pid}: decision {d} not found")
        lo_hi, default = p.get("range"), p.get("default")
        if isinstance(default, (int, float)) and isinstance(lo_hi, list) and len(lo_hi) == 2:
            if not lo_hi[0] <= default <= lo_hi[1]:
                problems.append(f"{pid}: default {default} outside range {lo_hi}")

    band, p30 = doc["classification_band"], params.get("P30", {}).get("default", {})
    if [band.get("perishable"), band.get("non_perishable")] != [p30.get("perishable"), p30.get("non_perishable")]:
        problems.append("classification band differs from P30's default")
    if band.get("decision") not in decisions:
        problems.append("classification band decision not found")

    out = {
        "metrics": {
            "parameters": len(params),
            "DATA": labels["DATA"],
            "CITED": labels["CITED"],
            "ASSUMPTION": labels["ASSUMPTION"],
            "data_rows_pending_registered_file": len(pending),
            "operating_rows_with_verified_evidence": sum(
                1 for p in params.values() if p.get("section") == "15.3" and p.get("evidence")),
            "problems": len(problems),
        },
        "file": path,
        "file_sha256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest(),
        "spec_sha256": hashlib.sha256(spec_bytes).hexdigest(),
        "refs_named": sorted({e["ref"] for p in params.values() for e in p.get("evidence", [])}),
        "pending_data_rows": pending,
        "problem_list": problems,
    }
    print(json.dumps(out, indent=1))
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if run_dir:
        pathlib.Path(run_dir, "result.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "configs/params/operating_t25.json"))
