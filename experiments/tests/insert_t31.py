"""Fills each block of docs/review_responses/T3.1-round2.md between `<!-- from <run>/<file> -->` and `<!-- end -->` with that
file, so that no figure in the block is typed. Run from the repository root:

    python experiments/tests/insert_t31.py <the results folder>"""
import re
import sys
from pathlib import Path

doc = Path("docs/review_responses/T3.1-round2.md")
doc.write_text(re.sub(r"(<!-- from (\S+) -->\n).*?(<!-- end -->\n)", lambda m: m[1] + Path(sys.argv[1], m[2]).read_text() + m[3],
                      doc.read_text(), flags=re.DOTALL))
