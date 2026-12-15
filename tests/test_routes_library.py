from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import db
from app.repositories import settings as settings_repo
from app.repositories import shots as shot_repo
from app.routes import health, images, overview, scan, settings
from app.services import library


def client_for(router) -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_health_ok(monkeypatch):
    monkeypatch.setattr(db, "ping", lambda: None)
    response = client_for(health.router).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_overview_returns_library_data(monkeypatch):
    payload = {
        "topics": [],
        "categories": [],
        "stats": {"topics": 0, "shots": 0, "categories": 0},
        "hours": 24,
        "lastRun": None,
        "scanning": False,
        "errors": [],
    }
    monkeypatch.setattr(library, "overview", lambda: payload)
    response = client_for(overview.router).get("/api/overview")
    assert response.status_code == 200
    assert response.json() == payload


def test_update_settings(monkeypatch):
    saved = []
    monkeypatch.setattr(settings_repo, "update_hours", saved.append)
    response = client_for(settings.router).put("/api/settings", json={"hours": 12})
    assert response.status_code == 200
    assert response.json() == {"hours": 12}
    assert saved == [12]


def test_update_settings_rejects_out_of_range():
    client = client_for(settings.router)
    assert client.put("/api/settings", json={"hours": 0}).status_code == 422
    assert client.put("/api/settings", json={"hours": 169}).status_code == 422


def test_scan_starts_background_task(monkeypatch):
    async def fake_scan():
        return None

    started = []

    def fake_start(coro):
        started.append(coro)
        coro.close()

    monkeypatch.setattr(scan, "start", fake_start)
    response = client_for(scan.router).post("/api/scan")
    assert response.status_code == 202
    assert response.json() == {"scanning": False}
    assert len(started) == 1


def test_image_serves_existing_file(monkeypatch, tmp_path):
    image_file = tmp_path / "shot.png"
    image_file.write_bytes(b"png-bytes")
    monkeypatch.setattr(shot_repo, "get_shot_path", lambda key: str(image_file))
    response = client_for(images.router).get("/image/abc123")
    assert response.status_code == 200
    assert response.content == b"png-bytes"


def test_image_missing_returns_404(monkeypatch, tmp_path):
    monkeypatch.setattr(
        shot_repo, "get_shot_path", lambda key: str(tmp_path / "missing.png")
    )
    response = client_for(images.router).get("/image/abc123")
    assert response.status_code == 404
