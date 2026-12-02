from common.geo import haversine_distance_m, is_in_target_area, is_priority_zone


def test_brno_center_is_in_target_area():
    assert is_in_target_area(49.1951, 16.6068) is True


def test_prague_and_nearby_towns_are_excluded():
    assert is_in_target_area(50.0755, 14.4378) is False
    assert is_in_target_area(49.3000, 16.5500) is False


def test_missing_gps_is_never_in_target_area():
    assert is_in_target_area(None, None) is False
    assert is_in_target_area(49.2, None) is False


def test_no_priority_neighborhoods_are_configured():
    assert is_priority_zone(49.1951, 16.6068) is False


def test_haversine_known_distance():
    d_m = haversine_distance_m(50.0755, 14.4378, 49.1951, 16.6068)
    assert 180_000 < d_m < 190_000


def test_haversine_zero_for_identical_points():
    assert haversine_distance_m(50.0, 14.0, 50.0, 14.0) == 0
