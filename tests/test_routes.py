from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes import topics
from app.services import summaries
from app.services.summaries import TopicNotFoundError

app = FastAPI()
app.include_router(topics.router)
client = TestClient(app)


def test_generate_summary_route(monkeypatch):
    async def fake_get_or_generate(topic_id, level, delete_images=False):
        assert topic_id == 5
        assert level == "medium"
        assert delete_images is False
        return {"level": "medium", "summary": "Medium text", "cached": False}

    monkeypatch.setattr(summaries, "get_or_generate", fake_get_or_generate)

    response = client.post("/api/topics/5/summary", json={"level": "medium"})

    assert response.status_code == 200
    assert response.json() == {
        "level": "medium",
        "summary": "Medium text",
        "cached": False,
        "deleted_images": 0,
        "images_deleted": False,
    }


def test_generate_summary_rejects_invalid_level():
    response = client.post("/api/topics/5/summary", json={"level": "short"})
    assert response.status_code == 422


def test_generate_summary_missing_topic(monkeypatch):
    async def fake_get_or_generate(topic_id, level, delete_images=False):
        raise TopicNotFoundError()

    monkeypatch.setattr(summaries, "get_or_generate", fake_get_or_generate)

    response = client.post("/api/topics/999/summary", json={"level": "normal"})

    assert response.status_code == 404
