"""Lead's tool for the merge (README.md here): put the decision numbers into the amended pair and prove that nothing else changed.
Usage: am_place.py REVIEWED_DIR OUTDIR A1=D-0303 A2=D-0304 ...   Both folders hold protocol.md and env_spec.md."""
import pathlib
import re
import sys

src, out, num = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), dict(a.split("=") for a in sys.argv[3:])
assert len(set(num.values())) == len(num) and all(re.fullmatch(r"D-\d{4}", v) for v in num.values()), num
used = set()
for name in ("protocol.md", "env_spec.md"):
    reviewed = (src / name).read_text()
    parts = re.split(r"D-\[([A-Z]\d+)\]", reviewed)
    used |= set(parts[1::2])
    placed = "".join(p if i % 2 == 0 else num[p] for i, p in enumerate(parts))
    assert "D-[" not in placed, name
    assert reviewed.split("\n").__len__() == placed.split("\n").__len__()
    changed = [(a, b) for a, b in zip(reviewed.split("\n"), placed.split("\n")) if a != b]  # noqa: B905  python3 on this Mac is 3.9, without strict; the line above checks the length
    assert all(re.sub(r"D-\[([A-Z]\d+)\]", lambda m: num[m.group(1)], a) == b for a, b in changed)
    (out / name).write_text(placed)
    print(name, len(parts) // 2, "numbers placed in", len(changed), "lines")
assert used == set(num), ("named but not used, or used but not named", used ^ set(num))
