"""The secret part of the world key: env_spec 13 with V18 (D-0309). Which file the generator takes, that it shows neither the
secret part nor a test world's key, and that the red team's search (event 2922, finding 1) no longer finds one. The formula
itself is tested in test_gen_keys.py, and the script that draws the secret part in test_draw_secret.py."""
import json
import re

import numpy as np
import pytest
import simkit
import worldkit as K
from scipy.stats import rankdata

import storegym

SEALED = ("sealed/test", "sealed/constrained", "sealed/shift", "sealed/variant")
OTHER = K.SECRET[::-1]


@pytest.fixture(params=["full", "tiny"])
def run(request):
    return request.getfixturevalue(request.param)


def public_text(run) -> str:
    """Everything that lies outside sealed/, and what the command printed."""
    assert run.index
    return run.done.text + "".join(p.read_text() for p in sorted(run.out.rglob("*")) if p.is_file() and "sealed" not in p.relative_to(run.out).parts)


def pieces(secret) -> list[str]:
    """Every twelve digits in a row, so that a shortened secret part is found too."""
    return [secret[i:i + 12] for i in range(len(secret) - 11)]


# ---------------------------------------------------------------- the red team's search
def public_key(store, first_day, draw) -> int:
    """The rule that V18 replaced: a hash of public values alone."""
    return int(K.h("world", f"{store}|{first_day}|{draw}")[:12], 16)


def search(world, keys) -> int:
    """Of these keys the one whose shocks rank the sales history of the first morning best. That is
    redteam-T2.9a/scripts/p4b_amended_key.py: an arm sees this history, and whoever has the key knows every later shock."""
    sales = storegym.StoreEnv(world=world).reset(seed=7)[0]["sales_hist"].T  # (days, SKUs), the oldest day first
    score = lambda ranks: (ranks - ranks.mean(0)) / np.maximum(ranks.std(0), 1e-9)
    shown = score(rankdata(sales, axis=0))

    def fit(key):
        rng = np.random.default_rng(np.random.SeedSequence([key, 7, int.from_bytes(b"demand", "big")]))
        shocks = rng.integers(0, 2**52, size=(world["W"], world["N"]), dtype=np.int64)[-len(sales):]
        return float((shown * score(shocks.argsort(axis=0).argsort(axis=0))).mean())
    return max(keys, key=fit)


def anywhere(shape) -> list[tuple]:
    """No window is taken as known: every store, every first day and both draws."""
    return [(store, day, draw) for store in shape.stores for day in range(1, shape.T + 1) for draw in (1, 2)]


def test_the_search_finds_a_key_that_is_made_of_public_values():
    """So it can fail the test below. This one needs no generator."""
    key = public_key("SIM_C3", 641, 2)
    world = simkit.make_world(n=5, t=30, w=28, h=28, f=14, world_key=key)
    assert search(world, {public_key(*place) for place in anywhere(K.TINY)}) == key


def test_with_the_generators_rule_and_public_values_the_search_finds_no_key(tiny):
    """What can stand in the secret part's place: every hash that an open file or the output shows, the hash of the secret
    part's own file among them, and nothing at all. Each goes through the generator's rule and through the documents' own,
    but the empty one through the second alone, since world_key may well refuse it."""
    stand_ins = set(re.findall(r"[0-9a-f]{64}", public_text(tiny)))
    own_hash = K.sha256(tiny.inputs / K.NAMES["secret"])
    assert {own_hash, *(e[k] for e in tiny.index["worlds"] for k in ("sha256", "content_sha256"))} <= stand_ins
    places = [(e["store"], e["first_day"], e["draw"]) for e, _ in tiny.base]
    keys = {rule(*place, r) for place in places for r in stand_ins for rule in (K.generated_key, K.world_key)}
    keys |= {rule(*place) for place in anywhere(K.TINY) for rule in (public_key, lambda *p: K.world_key(*p, ""), lambda *p: K.generated_key(*p, own_hash))}
    true = {w["world_key"] for _, w in tiny.base}
    assert len(true) == 6 and not true & keys
    world = tiny.pairs("sealed/test")[0][1]
    opened = {**world, "family": "train"}  # so that the simulator loads it here
    assert search(opened, keys | {world["world_key"]}) == world["world_key"]  # it would have found the key among them


# ---------------------------------------------------------------- what is shown
def test_no_open_file_and_no_line_of_the_output_has_a_test_worlds_key(run):
    """V6 with V18: they name a test store by its ID, its windows and its files' hashes only."""
    text, keys = public_text(run), {w["world_key"] for _, w in run.pairs(*SEALED)}
    assert len(keys) == len(run.pairs("sealed/test")) and not [k for k in keys if str(k) in text or f"{k:x}" in text]


def test_every_hash_that_is_shown_is_one_that_the_interface_names(full):
    """A key has 48 bits, so whoever sees a hash of it can try them all. Each hash that is open is that of a file, of a world's
    contents (2.5), of a store's place (protocol 3.2) or of the code (2.2)."""
    result = (full.run_dir / "result.json").read_text() if full.index else ""
    named = {K.sha256(p) for folder in (full.out, full.inputs) for p in folder.rglob("*") if p.is_file()}
    named |= {K.content_sha256(w) for w in full.worlds.values()} | {K.h("store", s) for s in full.shape.stores}
    hashes = lambda text: set(re.findall(r"\b(?=\d*[a-f])[0-9a-f]{12,}\b(?!-)", text))  # shortened ones too, but no decimal such as 1.2345678901234e-05
    named |= hashes(json.dumps(json.loads(result)["code"]))
    assert {e["sha256"] for e in full.index["worlds"]} <= hashes(public_text(full) + result) <= named


def test_the_secret_part_stands_in_no_file_and_in_no_line_of_the_output(run):
    """READING D, in test-engineer's report: not in a sealed file either, since V18 has it in one file alone."""
    assert run.index
    for text in (run.done.text, *(p.read_text() for p in run.out.rglob("*") if p.is_file())):
        assert not [x for x in pieces(K.SECRET) if x in text]


def test_an_error_that_nobody_foresaw_shows_its_type_and_its_line_and_not_its_text(tmp_path, monkeypatch):
    """2.2: the text can hold a value. Here it holds the secret part and a fitted one."""
    t = K.tables(K.TINY)
    value = max(K.fitted_numbers(t), key=len)

    def breaks(*args, **named):
        raise RuntimeError(f"{K.SECRET} {value}")
    monkeypatch.setattr(K.gen(), "normals", breaks)
    done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
    assert done.status not in (0, None) and "RuntimeError" in done.text and re.search(r"line \d+|:\d+", done.text), done.text
    assert not [x for x in (*pieces(K.SECRET), value) if x in done.text], done.text
    assert not (tmp_path / "out" / "index.json").exists()


# ---------------------------------------------------------------- which file it takes
def prepared(tmp_path, content=K.SECRET) -> list[str]:
    """The command's arguments, with this content in the secret part's file and its hash on the command line."""
    t = K.tables(K.TINY)
    t.secret = content
    return K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated")


@pytest.mark.parametrize("argument", ["--secret", "--secret-sha256"])
def test_the_file_and_its_hash_have_no_default(tmp_path, argument):
    args = prepared(tmp_path)
    at = args.index(argument)
    done = K.command(*args[:at], *args[at + 2:])
    assert done.status == 2 and argument in done.text and not (tmp_path / "out").exists(), done.text


def test_a_file_with_another_hash_is_refused(tmp_path):
    args = prepared(tmp_path)
    (tmp_path / "in" / K.NAMES["secret"]).write_text(OTHER)
    done = K.command(*args)
    assert done.status == 2 and "secret" in done.text and not (tmp_path / "out").exists(), done.text
    assert not [x for x in pieces(OTHER) if x in done.text]


@pytest.mark.parametrize("content", ["", K.SECRET[:-1], K.SECRET + "0", "g" + K.SECRET[1:], f"{K.SECRET}\n{OTHER}"],
                         ids=["empty", "63 digits", "65 digits", "a letter past f", "two of them"])
def test_what_is_not_64_hexadecimal_digits_is_refused_under_its_right_hash(tmp_path, content):
    done = K.command(*prepared(tmp_path, content))
    assert done.status == 2 and "secret" in done.text and not (tmp_path / "out").exists(), done.text
    assert not content or not [x for x in pieces(content) if x in done.text]


def test_a_line_feed_after_the_digits_never_changes_a_key(tmp_path, tiny):
    """V18 has none in the file. A file with one is refused, or its keys are those of the digits alone."""
    done = K.command(*prepared(tmp_path, K.SECRET + "\n"))
    if done.status != 2:
        assert done.status == 0 and tiny.index, done.text
        assert (tmp_path / "out" / "sealed" / "test" / "SIM_C3-641-1.json").read_bytes() == (tiny.out / "sealed" / "test" / "SIM_C3-641-1.json").read_bytes()


def test_another_secret_part_gives_the_same_worlds_with_other_keys_and_draws(tmp_path, tiny):
    """V11.2: a new secret part would be a new set of test worlds."""
    assert tiny.index
    t = K.tables(K.TINY)
    t.secret = OTHER
    worlds = K.build(tmp_path, t).worlds
    assert set(worlds) == set(tiny.worlds)
    for path, w in tiny.worlds.items():
        assert worlds[path]["world_id"] == w["world_id"] and worlds[path]["world_key"] != w["world_key"]
        assert worlds[path]["skus"]["draw_r"] != w["skus"]["draw_r"] and worlds[path]["skus"]["list_price"] == w["skus"]["list_price"]
