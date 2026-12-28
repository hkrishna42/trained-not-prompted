"""Lead's tool for the merge (README.md here): the decision fields of an amendment draft, taken from its own words. Files nothing.
Usage: am_decisions.py DRAFT COMMIT APPROVAL OUTDIR ITEM[,ITEM...]   APPROVAL is the ledger event of Hari's approval."""
import pathlib
import re
import sys

draft, commit, approval, out, wanted = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], pathlib.Path(sys.argv[4]), sys.argv[5].split(",")
flat = lambda s: " ".join(s.split())
para = r"(.*?)(?=\n\n(?!\s|- |\|)|\n```|\Z)"
items = {t.split(". ", 1)[0]: t for t in re.split(r"^## (?=[A-E]\d+\. )", draft.read_text(), flags=re.MULTILINE)[1:]}
missing = []
for x in wanted:
    text = items[x]
    head = re.split(r"^```", text, flags=re.MULTILINE)[0]
    body = flat(re.search(r"^\*\*Decision to file\.\*\*" + para, text, re.DOTALL | re.MULTILINE).group(1))
    part = {k: v.strip() for k, v in re.findall(r"\*(Title|Options|Choice|Why|Wrong if):\*(.*?)(?=\*(?:Title|Options|Choice|Why|Wrong if):\*|\Z)", body)}
    lead_in = re.split(r"\*(?:Title|Options|Choice|Why|Wrong if):\*", body)[0].strip()
    def section(name, head=head):
        m = re.search(r"^\*\*" + name + r"[^*]*\*\*" + para, head, re.DOTALL | re.MULTILINE)
        return "" if not m else m.group(0).strip() if "\n|" in m.group(0) else flat(m.group(0))
    inline = re.search(r"\*\*Reason:\*\*(.*?)(?=\*\*|\n\n)", head, re.DOTALL)
    f = {"title": part.get("Title") or flat(text.split("\n", 1)[0].split(". ", 1)[1]),
         "context": f"Item {x} of the amendment after G1. {section('Section')} The exact old and new text, the reason, the hypotheses it touches with the expected "
                    f"effect, the reviewers and what was known when it was written are in {'docs/review_responses/' + draft.name} at {commit}, item {x}. No official run "
                    f"existed and no test or shift result was known. Hari's approval of the amendment is ledger event {approval}.",
         "options": part.get("Options") or section("Options") or "Leave the signed text as it is; or the text of the item.",
         "choice": " ".join(p for p in (lead_in, part.get("Choice"), "The text of the item enters the frozen documents word for word.") if p),
         "why": part.get("Why") or section("Reason") or (inline and flat(inline.group(1))) or section("Why") or section("Pick") or section("The "),
         "wrong": part.get("Wrong if", "")}
    (out / x).mkdir(parents=True)
    for k, v in f.items():
        v = v.strip()
        if len(v) < 20:
            missing.append((x, k, v))
        (out / x / f"{k}.txt").write_text(v)
print(len(wanted), "items; fields under 20 characters:", missing or "none")
sys.exit(bool(missing))
