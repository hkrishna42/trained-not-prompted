"""Check a parameter file against env_spec section 15, protocol 13.1 and the citation ledger, and count its labels.

Usage: uv run python scripts/check_param_file.py [configs/params/operating_t25.json]

What it checks (env_spec section 0 and 15; protocol 10.10 and 13.1; D-0036):
- the spec's and the protocol's sha256 are the ones the file declares, so a changed text forces a revision.
  Where the file names a commit, the text is read from git at that commit, not from the working copy
  (the checkout is shared); whether the working copy differs is reported, not counted as a problem;
- the file has exactly the spec's 48 parameter IDs, each with the spec's label (or CITED by decision),
  and, for non-DATA rows, the spec's default and range text verbatim;
- where the file restates a default or range as numbers (the 15.3 rows), the numbers are the spec
  text's numbers in the same order, and every string in them occurs in the spec text (prof-or T2.5 r1
  m1). P27 keeps its formula; its decimals in the spec are checked as 1/g of P30's numbers;
- every 15.3 row's `transfer_study` quotes protocol 13.1's range table for that parameter (B1);
- every default lies inside its range, scalar or class by class (prof-or T2.5 r2 f);
- every ASSUMPTION row has a range; every CITED row names refs, locators and a decision, and a CITED
  row that keeps a range records it as an assumption with the decision that set it (D-0130); every DATA
  row points at its spec row, and at a data file that the ledger of this checkout has registered and that
  has not changed since (D-0145). A row without a file is counted as pending: T2.4 fills it;
- every ref the file names is recorded as verified in the ledger, every evidence item says whether it
  bears on the value (m2), and every decision exists;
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
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w/])")  # skips P30, S9, g_lo and the 1 of 1/g_hi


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


def range_table(text: str) -> dict:
    """Protocol 13.1, 'Where each assumption range is used': parameter ID -> its 'used by' cell."""
    sec = text[text.index("**Where each assumption range is used**"):text.index("### 13.2")]
    used = {}
    for line in sec.splitlines():
        if line.startswith("| P"):
            ids, cell = [c.strip() for c in line.strip().strip("|").split(" | ")]
            for lo, hi in re.findall(r"P(\d\d)(?: to P(\d\d))?", ids):
                for n in range(int(lo), int(hi or lo) + 1):
                    used[f"P{n:02d}"] = cell
    return used


def leaves(x) -> list:
    if isinstance(x, dict):
        return [v for y in x.values() for v in leaves(y)]
    if isinstance(x, list):
        return [v for y in x for v in leaves(y)]
    return [x]


def inside(default, rng) -> list:
    """(value, [lo, hi]) pairs to check: a scalar default against a two-value range, or class by class by key.
    ponytail: band-shaped rows (P30's g_lo/g_hi, P35/P36's ends, P37's shares) are left to T2.3's loader test."""
    if isinstance(default, (int, float)) and not isinstance(default, bool) and isinstance(rng, list) and len(rng) == 2:
        return [(default, rng)]
    if isinstance(default, dict) and isinstance(rng, dict):
        return [pair for k in default if k in rng for pair in inside(default[k], rng[k])]
    return []


def nums(text: str) -> list:
    # Parenthesised text in a default or range cell is an annotation (a class, a section, a source), not a value.
    return [float(m) for m in NUM.findall(re.sub(r"\([^()]*\)", "", text))]


def p27_decimals(p30: dict) -> tuple:
    """The spec's P27 decimals as 1/g of P30, in the order its default and range texts give them."""
    d, r, cl = p30["default"], p30["range"], ("perishable", "non_perishable")
    default = [1 / d[c][1] for c in cl] + [1 / d[c][0] for c in cl]
    rng = [1 / r[c][k][j] for k in ("g_hi", "g_lo") for c in cl for j in (1, 0)]
    return [round(v, 2) for v in default], [round(v, 2) for v in rng]


def git_show(commit: str, rel: str) -> bytes:
    return subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout


def ledger(kind: str) -> list:
    """What the ledger's events of one type say, in their order."""
    out = []
    for f in sorted(glob.glob(str(ROOT / "harness" / "ledger" / "*.jsonl"))):
        with open(f, encoding="utf-8") as fh:
            out += [e["data"] for e in map(json.loads, fh) if e.get("type") == kind]
    return out


def verified_refs() -> dict:
    return {d["key"]: d.get("verified", False) for d in ledger("ref")}  # latest record wins


def registered_files() -> dict:
    return {d["path"]: d["sha"] for d in ledger("data_add")}  # latest record wins


def file_sha256(path: pathlib.Path):
    if not path.is_file():
        return None
    with open(path, "rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def main(path: str) -> int:
    doc = json.loads((ROOT / path).read_text(encoding="utf-8"))
    problems = []
    texts = {}
    default_paths = {"spec": "docs/env_spec.md", "protocol": "docs/RESEARCH_PROTOCOL.md"}
    drift = {}
    names = doc.get("operating_parameters_from", doc)  # the fitted file has the names of its rows' texts there
    for key in ("spec", "protocol"):
        declared = names.get(key) or {}
        rel = declared.get("path", default_paths[key])
        disk = (ROOT / rel).read_bytes()
        # The file is checked against the committed version it names, so another agent's uncommitted edit
        # of the shared checkout cannot change the outcome; a working copy that has moved on is reported.
        raw = git_show(declared["commit"], rel) if declared.get("commit") else disk
        texts[key] = (raw.decode("utf-8"), hashlib.sha256(raw).hexdigest())
        if texts[key][1] != declared.get("sha256"):
            problems.append(f"{key} sha256 differs from the one the file declares: revise the file against the new {key}")
        drift[key] = hashlib.sha256(disk).hexdigest() != texts[key][1]
    rows, used = spec_rows(texts["spec"][0]), range_table(texts["protocol"][0])
    params = {p["id"]: p for p in doc["parameters"]}
    if len(params) != len(doc["parameters"]):
        problems.append("duplicate parameter IDs in the file")
    for pid in sorted(set(rows) ^ set(params)):
        problems.append(f"{pid}: in {'spec only' if pid in rows else 'file only'}")

    refs, registered, data_files = verified_refs(), registered_files(), {}
    decisions = {pathlib.Path(f).name[:6] for f in glob.glob(str(ROOT / "docs" / "decisions" / "D-*.md"))}
    labels, pending = collections.Counter(), []
    for pid, p in sorted(params.items()):
        if pid not in rows:
            continue
        cells, label = rows[pid], p.get("label")
        spec_label = cells[2].split(" (")[0]  # the spec may name the relabelling decision: "CITED (D-0124)"
        labels[label] += 1
        if label not in ("DATA", "CITED", "ASSUMPTION"):
            problems.append(f"{pid}: no valid label")
        cites = p.get("cited") or []
        relabel = label == "CITED" and spec_label == "ASSUMPTION" and cites and all(c.get("decision") for c in cites)
        if label != spec_label and not relabel:
            problems.append(f"{pid}: label {label} but the spec says {cells[2]}")
        for dn in re.findall(r"D-\d{4}", cells[2]):
            if dn not in {c.get("decision") for c in cites}:
                problems.append(f"{pid}: the spec's label names {dn}, which no cited entry of the file gives")
        if label == "DATA":
            if not p.get("source", {}).get("spec_row"):
                problems.append(f"{pid}: DATA without a source")
            file = p["source"].get("registered_data_file")
            if not file:
                pending.append(pid)
            elif file not in registered:
                problems.append(f"{pid}: {file} is not registered in the ledger (D-0145)")
            else:
                if file not in data_files:
                    data_files[file] = file_sha256(ROOT / file)
                if data_files[file] != registered[file]:
                    problems.append(f"{pid}: {file} is gone or has changed since the ledger registered it (D-0145)")
            continue
        if p.get("spec_default") != cells[3] or p.get("spec_range") != cells[4]:
            problems.append(f"{pid}: default or range text differs from the spec")
        if label == "ASSUMPTION" and not p.get("spec_range"):
            problems.append(f"{pid}: ASSUMPTION without a range")
        if label == "CITED" and not all(c.get("ref") and c.get("locator") and c.get("decision") for c in cites):
            problems.append(f"{pid}: CITED without ref, locator and decision")
        for ev in p.get("evidence", []) + cites:
            if not refs.get(ev["ref"]):
                problems.append(f"{pid}: ref {ev['ref']} is not a verified ref in the ledger")
            if not ev.get("locator"):
                problems.append(f"{pid}: ref {ev['ref']} has no locator")
        for ev in p.get("evidence", []):
            if not isinstance(ev.get("bears_on_value"), bool):
                problems.append(f"{pid}: evidence {ev['ref']} does not say whether it bears on the value")
        for d in p.get("decisions", []) + [c["decision"] for c in cites if c.get("decision")]:
            if d not in decisions:
                problems.append(f"{pid}: decision {d} not found")

        if p.get("section") == "15.3":
            if "default" not in p or "range" not in p:
                problems.append(f"{pid}: 15.3 row without numeric default and range")
                continue
            if used.get(pid) is None or used[pid] not in p.get("transfer_study", ""):
                problems.append(f"{pid}: transfer_study does not quote protocol 13.1's range table")
            for field, text in (("default", cells[3]), ("range", cells[4])):
                vals = leaves(p[field])
                got = [float(v) for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
                if pid == "P27":
                    got = p27_decimals(params["P30"])[field == "range"]
                if got != nums(text):
                    problems.append(f"{pid}: numeric {field} {got} differs from the spec text's {nums(text)}")
                for s in (v for v in vals if isinstance(v, str)):
                    if not re.search(rf"(?<!\w){re.escape(s)}(?!\w)", text):
                        problems.append(f"{pid}: {field} string '{s}' does not occur in the spec text")
        if label == "CITED" and p.get("range") is not None:  # env_spec 0, D-0130: a kept range stays an assumption
            basis = p.get("range_basis") or {}
            if basis.get("label") != "ASSUMPTION" or basis.get("decision") not in decisions:
                problems.append(f"{pid}: CITED with a range, but the range is not recorded as an assumption with its decision")
        for v, (lo, hi) in inside(p.get("default"), p.get("range")):
            if not lo <= v <= hi:
                problems.append(f"{pid}: default {v} outside range {[lo, hi]}")

    band, p30 = doc["classification_band"], params.get("P30", {}).get("default", {})
    if [band.get("perishable"), band.get("non_perishable")] != [p30.get("perishable"), p30.get("non_perishable")]:
        problems.append("classification band differs from P30's default")
    if band.get("decision") not in decisions:
        problems.append("classification band decision not found")

    op = [p for p in params.values() if p.get("section") == "15.3"]
    out = {
        "metrics": {
            "parameters": len(params),
            "DATA": labels["DATA"],
            "CITED": labels["CITED"],
            "ASSUMPTION": labels["ASSUMPTION"],
            "data_rows_pending_registered_file": len(pending),
            "operating_rows_with_verified_evidence": sum(1 for p in op if p.get("evidence")),
            "operating_rows_with_evidence_bearing_on_value": sum(
                1 for p in op if any(e.get("bears_on_value") is True for e in p.get("evidence", []))),
            "operating_rows_range_not_run": sum(1 for p in op if used.get(p["id"], "").startswith("not run")),
            "problems": len(problems),
        },
        "file": path,
        "file_sha256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest(),
        "spec_sha256": texts["spec"][1],
        "protocol_sha256": texts["protocol"][1],
        "working_copy_differs_from_declared": drift,
        "cited": {p["id"]: [c["ref"] for c in p["cited"]] for p in op if p.get("cited")},
        "evidence_bearing_on_value": sorted(
            p["id"] for p in op if any(e.get("bears_on_value") is True for e in p.get("evidence", []))),
        "refs_named": sorted({e["ref"] for p in params.values() for e in p.get("evidence", []) + (p.get("cited") or [])}),
        "pending_data_rows": pending,
        "data_files": data_files,
        "problem_list": problems,
    }
    print(json.dumps(out, indent=1))
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if run_dir:
        pathlib.Path(run_dir, "result.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "configs/params/operating_t25.json"))
