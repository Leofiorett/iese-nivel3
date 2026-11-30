from fastapi.testclient import TestClient

from app.db import init_db
from app.main import app

init_db()
client = TestClient(app)


def test_health():
    assert client.get("/api/salud").json()["ok"] is True


def test_catalog_and_exam():
    catalog = client.get("/api/catalogo").json()
    assert catalog["total_items"] == 125
    exam = client.get("/api/examenes/itm/3").json()
    assert exam["duracion_min"] == 35
    assert len(exam["tareas"]) == 4


def test_sources_and_transcripts():
    fuentes = client.get("/api/fuentes").json()
    assert len(fuentes) == 18
    exam = client.get("/api/examenes/general/1").json()
    assert any(tarea.get("transcripcion") for tarea in exam["tareas"])


def test_attempt_and_progress_flow():
    profile = "test-profile"
    client.post("/api/perfiles", json={"id": profile, "nombre": "Prueba"})
    exam = client.get("/api/examenes/general/1").json()
    task = exam["tareas"][0]
    item = task["items"][0]
    key = f"general-p1-t{task['numero']}-n{item['n']}"
    response = client.post(
        "/api/intentos",
        json={
            "profile_id": profile,
            "track": "general",
            "parte": 1,
            "respuestas": {key: item["answer"]},
        },
    )
    assert response.status_code == 200
    assert response.json()["correctas"] == 1
    progreso = client.get(f"/api/progreso/{profile}").json()
    assert progreso["intentos"] == 1
    assert progreso["por_track"]["general"]["promedio"] == 1.0


def test_writing_submission():
    response = client.post(
        "/api/submissions",
        json={
            "profile_id": "test-profile",
            "track": "itm",
            "parte": 4,
            "task_id": "itm-p4-a",
            "tipo": "writing",
            "contenido": "This is a briefing.",
        },
    )
    assert response.status_code == 200
    assert response.json()["tipo"] == "writing"
