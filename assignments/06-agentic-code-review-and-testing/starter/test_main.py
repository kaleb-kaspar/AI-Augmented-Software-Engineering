from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


def test_create_habit_rejects_empty_name(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "validation.db")
    main.init_db()

    response = client.post("/habits", json={"name": "   "})

    assert response.status_code == 422
    assert "habit name must not be empty" in response.text


def test_checkin_rejects_malformed_day(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "validation-day.db")
    main.init_db()
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]

    response = client.post(
        f"/habits/{habit_id}/checkin",
        json={"day": "2026-02-30"},
    )

    assert response.status_code == 422
    assert "day must be a valid ISO date" in response.text
