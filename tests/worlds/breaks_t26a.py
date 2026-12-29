"""Planted faults in the world generator's draw of r for an edge SKU (T2.6a; env_spec 16 item 19, D-0186, D-0188). Not a
test module: pytest does not collect it. From a checkout whose code and tests are committed:

    ./h run exec ... -- uv run --locked --no-editable python tests/worlds/breaks_t26a.py

The kit is tests/calibration/breaks_t24a.py, with this list in place of its own: clones of the last commit, one exact text
replacement each, the named tests first on an unchanged clone. PYTHONPATH=src makes each clone's own storegym the one that its
tests import, not the installed copy. Exit status 1 unless every fault is caught.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "calibration"))
import breaks_t24a as kit

GEN, WORLD = "worlds.py", "../src/storegym/world.py"  # relative to scripts/
DRAWN = 'np.array([x["source"] not in EDGE for x in skus])'
LOG_R = 'np.where(drawn, rules.log_ratio(s, loading, z_dept[dept], e_sku, limit["elasticity"]), 0.0)'
EXP = "r = np.exp(log_r)\n"
DRAW_R = '"draw_r": r.tolist()'
ELASTICITY = "(-b_hat * r).tolist()"
SOURCES = 'EDGE = ("edge_inelastic", "edge_elastic", "wrong_sign")'
# the tests that hold the draw, both in tests/worlds/test_gen_worlds.py
R = "test_the_elasticities_are_the_estimates_times_the_worlds_own_draw"  # expects r from the key and the kit's own sources
ITSELF = "test_the_draw_itself_leaves_an_edge_sku_at_r_1_and_draws_the_others"  # base_worlds alone, past no refusal


def fault(name, file, old, new, tests=(R, ITSELF)):
    return ("T2.6a", name, file, old, new, list(tests))


def drawn_but_for(*sources):
    """The generator draws the SKUs of these sources' complement: what it takes for an edge SKU is `sources`."""
    return f'np.array([x["source"] not in {sources!r} for x in skus])'


FAULTS = [
    # r of an edge SKU outside its allowed range, which is {1}
    fault("r of an edge SKU beyond the draws' limit", GEN, LOG_R, LOG_R.replace(", 0.0)", ", 1.0)")),
    fault("r of an edge SKU inside the draws' limit but not 1", GEN, LOG_R, LOG_R.replace(", 0.0)", ", 0.1)")),
    fault("only the elasticity of an edge SKU carries an r, beyond the limit; draw_r says 1", GEN, ELASTICITY, "(-b_hat * np.where(drawn, r, 2.0)).tolist()"),
    fault("only draw_r of an edge SKU is not 1", GEN, DRAW_R, '"draw_r": np.where(drawn, r, 2.0).tolist()'),
    # with the wrong sign
    fault("r of an edge SKU is -1", GEN, EXP, "r = np.where(drawn, np.exp(log_r), -1.0)\n"),
    fault("only the elasticity of an edge SKU has the wrong sign", GEN, ELASTICITY, "(-b_hat * np.where(drawn, r, -1.0)).tolist()"),
    fault("only draw_r of an edge SKU has the wrong sign", GEN, DRAW_R, '"draw_r": np.where(drawn, r, -1.0).tolist()'),
    # each edge source. The generator has one line for all three, so each is taken out of that line, and out of the tuple
    # that it shares with the loader, which silences the loader's refusal of the same source too
    *(fault(f"the generator draws r for {one}", GEN, DRAWN, drawn_but_for(*(x for x in ("edge_inelastic", "edge_elastic", "wrong_sign") if x != one)))
      for one in ("edge_inelastic", "edge_elastic", "wrong_sign")),
    *(fault(f"{one} is no edge source to generator and loader alike", WORLD, SOURCES,
            f"EDGE = {tuple(x for x in ('edge_inelastic', 'edge_elastic', 'wrong_sign') if x != one)!r}")
      for one in ("edge_inelastic", "edge_elastic", "wrong_sign")),
    # an edge SKU as a data SKU, and the other way round
    fault("every edge SKU is drawn as a data SKU is", GEN, DRAWN, "np.ones(len(skus), dtype=bool)"),
    fault("a data SKU is treated as an edge SKU", GEN, DRAWN, drawn_but_for("edge_inelastic", "edge_elastic", "wrong_sign", "data")),
    fault("a weak SKU is treated as an edge SKU", GEN, DRAWN, drawn_but_for("edge_inelastic", "edge_elastic", "wrong_sign", "weak")),
    fault("edge SKUs are drawn and the others are not", GEN, DRAWN, 'np.array([x["source"] in EDGE for x in skus])'),
]


def main() -> None:
    os.environ["PYTHONPATH"] = "src"  # relative, so each clone's own
    kit.CODE, kit.TESTS, kit.BREAKS = "scripts", "tests/worlds", FAULTS
    kit.main(["--jobs", "2"])
    got = json.loads(Path(os.environ["HARNESS_RUN_DIR"], "result.json").read_text())["metrics"]
    sys.exit(got["caught"] != got["breaks"] or got["red_without_a_break"] != 0)


if __name__ == "__main__":
    main()
