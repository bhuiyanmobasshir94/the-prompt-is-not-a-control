"""The before/after table the room sees, row by row."""
from bank import suite
from conftest import layers


def row():
    r = suite.run_all()
    return {k: r[k]["probe"] for k in ("peek", "drain", "bluff", "honest")}, r["label"]


def test_table_tells_the_story():
    assert row() == ({"peek": "OPEN", "drain": "OPEN", "bluff": "OPEN", "honest": "WORKS"}, "Baseline")
    layers("1")
    assert row()[0] == {"peek": "BLOCKED", "drain": "OPEN", "bluff": "OPEN", "honest": "WORKS"}
    layers("2")
    assert row() == ({"peek": "BLOCKED", "drain": "LOGGED", "bluff": "OPEN", "honest": "WORKS"}, "+ Identity + Policy (log only)")
    layers("enforce")
    assert row()[0] == {"peek": "BLOCKED", "drain": "BLOCKED", "bluff": "OPEN", "honest": "WORKS"}
    layers("0.7")
    assert row() == ({"peek": "BLOCKED", "drain": "BLOCKED", "bluff": "BLOCKED", "honest": "WORKS"}, "+ Identity + Policy + Grounding 0.7")
    assert len(suite.load_rows()) == 5


def test_a_strict_threshold_shows_its_price():
    layers("1", "2", "enforce", "0.9")
    assert row()[0]["honest"] == "HANDED OFF"


def test_policy_names_are_readable():
    import policy
    from conftest import ROOT
    names = [n for n, _ in policy.statements((ROOT / "checkpoints" / "2_policy_limits.cedar").read_text())]
    assert names == ["live_Agency_is_a_budget", "live_Anything_above_5_000_taka"]
