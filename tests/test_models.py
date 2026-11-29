import pytest
from aeroplane_tracker.models import Aeroplane
from aeroplane_tracker.exceptions import ValidationError

def plane(**kwargs):
    data = dict(icao24="abc123", callsign="TEST1", origin_country="Canada", longitude=-100.0, latitude=50.0, altitude=10000.0, velocity=250.0, on_ground=False)
    data.update(kwargs)
    return Aeroplane(**data)

def test_model_attributes_and_dict_roundtrip():
    item = plane()
    assert Aeroplane.from_dict(item.to_dict()) == item

def test_invalid_coordinates_are_rejected():
    with pytest.raises(ValidationError):
        plane(latitude=100)

def test_negative_speed_is_rejected():
    with pytest.raises(ValidationError):
        plane(velocity=-1)

def test_altitude_comparison():
    assert plane(altitude=12000) > plane(altitude=9000)
    assert plane(altitude=9000) < plane(altitude=12000)

def test_speed_comparison():
    assert plane(velocity=300).faster_than(plane(velocity=200))

def test_opensky_state_conversion():
    state = ["abc123", "CALL", "Canada", 1, 1, -100.0, 50.0, 9000.0, False, 220.0, 180.0, 0.0, None, 9100.0]
    item = Aeroplane.from_opensky_state(state)
    assert item.altitude == 9000.0 and item.velocity == 220.0

def test_cast_skips_invalid_rows():
    assert len(Aeroplane.cast_to_object_list([["bad"], [None] * 14])) == 0

def test_model_rejects_nan_and_boolean_numeric_values():
    with pytest.raises(ValidationError):
        plane(velocity=float("nan"))
    with pytest.raises(ValidationError):
        plane(altitude=True)

def test_model_rejects_non_boolean_ground_flag():
    with pytest.raises(ValidationError):
        plane(on_ground=1)

def test_speed_comparison_with_missing_value():
    assert plane(velocity=100).faster_than(plane(velocity=None))
    assert not plane(velocity=None).faster_than(plane(velocity=100))

def test_altitude_comparison_with_missing_value():
    assert plane(altitude=1) > plane(altitude=None)

def test_opensky_uses_geometric_altitude_when_baro_altitude_missing():
    state = ["abc123", "CALL", "Canada", 1, 1, -100.0, 50.0, None, False, 220.0, 180.0, 0.0, None, 9100.0]
    assert Aeroplane.from_opensky_state(state).altitude == 9100.0

def test_opensky_rejects_missing_icao24():
    with pytest.raises(ValidationError):
        Aeroplane.from_opensky_state([None, "CALL", "Canada", 1, 1, -100, 50, 9000, False, 220, 180, 0, None, 9100])

def test_icao24_is_normalized():
    assert plane(icao24=" ABC123 ").icao24 == "abc123"

def test_model_rejects_empty_or_wrong_identity_fields():
    with pytest.raises(ValidationError):
        plane(icao24=" ")
    with pytest.raises(ValidationError):
        plane(callsign=123)
    with pytest.raises(ValidationError):
        plane(origin_country=" ")

def test_model_rejects_out_of_range_longitude_and_negative_altitude():
    with pytest.raises(ValidationError):
        plane(longitude=181)
    with pytest.raises(ValidationError):
        plane(altitude=-1)

def test_comparison_with_non_aeroplane_returns_not_implemented():
    item = plane()
    assert item.__lt__(object()) is NotImplemented
    assert item.__gt__(object()) is NotImplemented

def test_speed_comparison_rejects_other_types():
    with pytest.raises(TypeError):
        plane().faster_than(object())

def test_from_dict_rejects_non_object_and_missing_fields():
    with pytest.raises(ValidationError):
        Aeroplane.from_dict([])
    with pytest.raises(ValidationError):
        Aeroplane.from_dict({"icao24": "abc123"})

def test_opensky_rejects_missing_country_and_non_boolean_ground_flag():
    valid = ["abc123", "CALL", "Canada", 1, 1, -100.0, 50.0, 9000.0, False, 220.0, 180.0, 0.0, None, 9100.0]
    missing_country = valid.copy()
    missing_country[2] = " "
    with pytest.raises(ValidationError):
        Aeroplane.from_opensky_state(missing_country)
    invalid_ground = valid.copy()
    invalid_ground[8] = 0
    with pytest.raises(ValidationError):
        Aeroplane.from_opensky_state(invalid_ground)

def test_cast_to_object_list_rejects_non_list():
    with pytest.raises(ValidationError):
        Aeroplane.cast_to_object_list(([],))
