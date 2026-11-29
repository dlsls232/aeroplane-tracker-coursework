import json
import pytest
from aeroplane_tracker.models import Aeroplane
from aeroplane_tracker.storage import JSONSaver
from aeroplane_tracker.exceptions import StorageError

def make_plane(code="abc123"):
    return Aeroplane(code, "CALL", "Canada", -100, 50, 9000, 220, False)

def test_add_get_and_replace(tmp_path):
    saver = JSONSaver(tmp_path / "planes.json")
    saver.add_aeroplane(make_plane())
    saver.add_aeroplane(make_plane())
    assert len(saver.get_aeroplanes()) == 1
    assert saver.get_aeroplanes()[0].icao24 == "abc123"

def test_filter_and_delete(tmp_path):
    saver = JSONSaver(tmp_path / "planes.json")
    saver.add_aeroplane(make_plane())
    assert len(saver.get_aeroplanes(origin_country="Canada")) == 1
    assert saver.delete_aeroplane("abc123") is True
    assert saver.delete_aeroplane("abc123") is False
    assert saver.get_aeroplanes() == []

def test_missing_file_returns_empty(tmp_path):
    assert JSONSaver(tmp_path / "missing.json").get_aeroplanes() == []

def test_add_many(tmp_path):
    saver = JSONSaver(tmp_path / "planes.json")
    assert saver.add_many([make_plane("one"), make_plane("two")]) == 2
    assert len(saver.get_aeroplanes()) == 2

def test_add_many_deduplicates_and_updates(tmp_path):
    saver = JSONSaver(tmp_path / "nested" / "planes.json")
    saver.add_many([make_plane("abc123"), make_plane("def456")])
    saver.add_many([make_plane("ABC123")])
    assert len(saver.get_aeroplanes()) == 2

def test_invalid_json_raises_storage_error(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(StorageError):
        JSONSaver(path).get_aeroplanes()

def test_non_list_json_raises_storage_error(tmp_path):
    path = tmp_path / "wrong.json"
    path.write_text(json.dumps({"planes": []}), encoding="utf-8")
    with pytest.raises(StorageError):
        JSONSaver(path).get_aeroplanes()

def test_invalid_record_raises_storage_error(tmp_path):
    path = tmp_path / "bad_record.json"
    path.write_text(json.dumps([{"icao24": "x"}]), encoding="utf-8")
    with pytest.raises(StorageError):
        JSONSaver(path).get_aeroplanes()

def test_unknown_filter_criterion_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        JSONSaver(tmp_path / "planes.json").get_aeroplanes(unknown="value")

def test_delete_is_case_insensitive_and_validates_input(tmp_path):
    saver = JSONSaver(tmp_path / "planes.json")
    saver.add_aeroplane(make_plane("abc123"))
    assert saver.delete_aeroplane(" ABC123 ")
    with pytest.raises(ValueError):
        saver.delete_aeroplane(" ")

def test_add_many_validates_all_items_before_write(tmp_path):
    saver = JSONSaver(tmp_path / "planes.json")
    with pytest.raises(TypeError):
        saver.add_many([make_plane(), "not a plane"])
    assert not (tmp_path / "planes.json").exists()
