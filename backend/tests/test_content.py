from pathlib import Path

from app import content

ROOT = Path(__file__).resolve().parents[2]


def test_catalog_inventory():
    catalog = content.catalogo()
    assert catalog["total_items"] == 125
    assert catalog["total_temas"] >= 80
    assert len(catalog["partes"]) == 10


def test_all_objective_items_have_official_key():
    items = content.all_items()
    objective = [item for item in items if "answer" in item]
    assert len(objective) == 125
    assert all(item["answer"] not in (None, "") for item in objective)


def test_grading_uses_official_key():
    exam = content.load_exam("general", 3)
    answers = {}
    for task in exam["tareas"]:
        for item in task["items"]:
            if "answer" in item:
                key = content.item_key("general", 3, task["numero"], item["n"])
                answers[key] = item["answer"]
    result = content.grade(exam, answers)
    assert result["puntaje"] == 20
    assert result["correctas"] == result["total"] == 20


def test_audio_transcripts_exist():
    for n in range(1, 4):
        assert (ROOT / "content" / "audio" / f"general-ej{n}.mp3").stat().st_size > 100_000
        assert (ROOT / "content" / "audio" / f"general-ej{n}.txt").stat().st_size > 100
