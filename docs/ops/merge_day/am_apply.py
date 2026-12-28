"""Lead's tool for the merge (README.md here): apply the blocks of one amendment draft to a pair of documents.
Usage: am_apply.py DRAFT PROTOCOL ENV_SPEC [OUTDIR]   Each old text must stand exactly once."""
import pathlib, re, sys

draft, docs = pathlib.Path(sys.argv[1]).read_text(), dict(zip(("protocol", "env_spec"), sys.argv[2:4]))
text = {k: pathlib.Path(p).read_text() for k, p in docs.items()}
frozen = dict(text)
pairs = re.findall(r"^```old (\w+) (\S+)\n(.*?)\n```\n```new (\S+)\n(.*?)\n```$", draft, re.S | re.M)
assert len(pairs) == len(re.findall(r"^```old ", draft, re.M)) == len(re.findall(r"^```new ", draft, re.M))
for doc, a, old, b, new in pairs:
    assert a == b and frozen[doc].count(old) == 1 and text[doc].count(old) == 1, (a, b, frozen[doc].count(old), text[doc].count(old))
    text[doc] = text[doc].replace(old, new)
print(len(pairs), "blocks, each old text found once")
if len(sys.argv) > 4:
    for k, t in text.items():
        (pathlib.Path(sys.argv[4]) / f"{k}.md").write_text(t)
