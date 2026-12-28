"""D-0287's count a second time, with the plain sizes of the fit that keeps suspect days (D-0445, point 7).
FOR THE LEAD AND prof-or, AND NOT FOR THE AUTHOR OF pto BEFORE THAT ARM IS FROZEN.

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run>,<T2.6's run> -- \\
      uv run --locked --no-editable python -m analysis.second_count <the fit's run folder> <world file or folder>...

SKUs, lives, prices and expected demand stay those of the worlds that the arms play. It opens nothing: only D-0287's own count, of the
worlds as they are, can open D-0278 again. If this count alone is above 5% of SKUs or 2% of value, the record has the sentence that S14 then gets.
Counts, answers and the sentence are in blobs/ only: second_count.json without its small groups, and the whole record. result.json says
what was read and who may read the rest.
"""
from __future__ import annotations

import json
import sys
from types import SimpleNamespace

import numpy as np

from analysis.calibration import fit
from analysis.erratic_short_life import MORE_THAN, begin, count
from analysis.fitted_dispersions import FITS, of_fit
from scripts.worlds import parts_of

WHO = "For the lead and prof-or, and not for the author of pto before that arm is frozen (D-0445, point 7). D-0278 stays closed whatever the second count is."
SENTENCE = ("With suspected stockout days kept in the fit, the class would be larger than in our worlds{}, so in such a store the planner could fall short on more products. "
            "Some of those days may be real stockouts, which would make this second count too high.")


def with_sizes(w, plain):
    """The same world, its expected demand too, as plain negative binomials of these sizes."""
    return SimpleNamespace(book=w.book, true=SimpleNamespace(k=plain, pi=np.zeros(len(plain)), log_mean=w.true.log_mean + np.log1p(-w.true.pi)))


def twice(worlds, others) -> dict:
    counts = {"as_the_worlds_are": count(worlds), "suspect_days_kept": count(others)}
    above, sentence = {name: x["trigger_fires"] for name, x in counts.items()}, None
    if above["suspect_days_kept"] and not above["as_the_worlds_are"]:
        shown = [fit.published(counts[name])["erratic_and_short_lived"] for name in ("suspect_days_kept", "as_the_worlds_are")]
        figures = [f"{100 * t[share]:.1f}%" for t in shown for share in MORE_THAN if share in t]
        sentence = SENTENCE.format(" ({} of SKUs and {} of expected sales value, against {} and {})".format(*figures) if len(figures) == 4 else "")
    return {"who_may_read_it": WHO, **{name: x["erratic_and_short_lived"] for name, x in counts.items()}, "more_than": MORE_THAN, "above_a_limit": above, "sentence_for_S14": sentence}


def main(argv) -> None:
    out, folder, head, fitted, worlds = begin(argv, "second_count", "D-0287's count with the sizes of the fit that keeps suspect days.")
    file = folder / "blobs" / "estimates.json"
    sha256, kept = fit.sha256(file), json.loads(file.read_text())[FITS["suspect days kept"]]
    size = {store: of_fit(kept, [(x["item"], store) for x in fitted["skus"]])[1] for store in {x["store"] for x in fitted["item_stores"]}}
    others = [with_sizes(w, size[parts_of(w.raw["world_id"])[0]]) for w in worlds]
    whole = json.loads(json.dumps({**head, "estimates_sha256": sha256, **twice(worlds, others)}, default=fit.plain))
    fit.write(f"{out}/blobs/{fit.WHOLE}", whole)
    fit.write(f"{out}/blobs/second_count.json", fit.published(whole))
    fit.write(f"{out}/result.json", {**head, "estimates_sha256": sha256, "who_may_read_it": WHO})


if __name__ == "__main__":
    main(sys.argv[1:])
