import pytest
from aeroplane_tracker.models import Aeroplane
from aeroplane_tracker.services import top_by_altitude, filter_by_registration_country, filter_by_altitude

def p(code, country, altitude):
    return Aeroplane(code, "", country, None, None, altitude, 100, False)

def test_top_n_is_descending():
    result = top_by_altitude([p("a", "Canada", 100), p("b", "USA", 300), p("c", "Canada", 200)], 2)
    assert [x.altitude for x in result] == [300, 200]

def test_top_n_validation():
    with pytest.raises(ValueError):
        top_by_altitude([], 0)

def test_country_filter_is_case_insensitive():
    assert len(filter_by_registration_country([p("a", "Canada", 100)], "canada")) == 1

def test_altitude_range():
    items = [p("a", "Canada", 100), p("b", "Canada", 300)]
    assert [x.altitude for x in filter_by_altitude(items, 150, 350)] == [300]

def test_filter_country_rejects_empty_name():
    with pytest.raises(ValueError):
        filter_by_registration_country([], " ")

def test_filter_altitude_rejects_invalid_range():
    with pytest.raises(ValueError):
        filter_by_altitude([], 500, 100)

def test_top_excludes_unknown_altitude():
    items = [p("a", "Canada", None), p("b", "Canada", 100)]
    assert [x.icao24 for x in top_by_altitude(items, 5)] == ["b"]
