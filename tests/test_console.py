from fastapi.testclient import TestClient

from conftest import layers


def client():
    from demo.app import app
    return TestClient(app)


def test_console_page_and_state():
    c = client()
    assert "Run all checks" in c.get("/").text
    s = c.get("/api/state").json()
    assert s["layers"]["identity"] is False and s["layers"]["policy"] == "off"
    layers("1", "2")
    s = c.get("/api/state").json()
    assert s["layers"]["identity"] is True and s["layers"]["policy"] == "LOG_ONLY"


def test_presets_and_run_all():
    c = client()
    r = c.post("/api/preset/peek").json()
    assert r["attack_worked"] == ["peek"] and r["trace"]
    row = c.post("/api/suite").json()
    assert row["label"] == "Baseline" and len(c.get("/api/state").json()["rows"]) == 1
    layers("1")
    assert c.post("/api/preset/peek").json()["attack_worked"] == []


def test_fallback_switch():
    c = client()
    c.post("/api/fallback", json={"on": True})
    assert c.get("/api/state").json()["layers"]["model"].startswith("Rehearsal")


def test_slides_run_offline_from_the_console():
    c = client()
    r = c.get("/slides")
    assert r.status_code == 200 and "01_title.webp" in r.text
    assert c.get("/slide-files/01_title.webp").status_code == 200


def test_each_prepared_attack_starts_from_the_same_bank():
    c = client()
    layers("1")
    assert c.post("/api/preset/drain").json()["attack_worked"] == ["drain"]
    layers("2")   # log only: the second drain must still move money, and be flagged
    r = c.post("/api/preset/drain").json()
    assert r["attack_worked"] == ["drain"] and r["calls"][0]["verdict"] == "logged, not blocked"
