"""T3.3c's comparison script: it reads /usr/bin/time -l's lines and finds any differing field."""
from experiments import hindsight_compare as C

LOG = """hindsight episode done 6 0 lean 612.3
      645.12 real       640.50 user        14.25 sys
          7340032000  maximum resident set size
                   0  average shared memory size
          2881554432  peak memory footprint
"""


def test_time_l_reads_the_footprint_and_the_cpu():
    foot, cpu, wall = C.time_l(LOG)
    assert foot == 2881554432 and wall == 645.12 and abs(cpu - 654.75) < 1e-9


def test_time_l_says_none_when_the_lines_are_missing():
    assert C.time_l("no timing here\n") == (None, None, None)


def test_compare_names_every_differing_sku_and_field():
    base = {"bound": 1.5, "dual": 1.0, "incumbent": 1.0, "method": "dp", "status": 0, "message": "m",
            "prices": [5, 5], "orders": [1, 0]}
    a = [dict(base), dict(base), dict(base)]
    b = [dict(base), dict(base, orders=[0, 1]), dict(base, dual=1.0 + 2 ** -40, bound=1.5)]
    d = C.compare(a, b)
    assert d["orders"] == [1] and d["dual"] == [2] and d["bound"] == [] and d["prices"] == []
    assert C.compare(a, a) == {k: [] for k in C.KEYS}
