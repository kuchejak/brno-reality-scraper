from common.collection_area import contains, name_suggests_area, shape_containing


def test_area_scope_is_the_whole_statutory_city():
    assert contains(49.1951, 16.6068)
    assert shape_containing(49.1951, 16.6068) == "brno"
    assert not contains(49.30, 16.55)


def test_missing_coordinates_remain_unplaced():
    assert not contains(None, None)
    assert shape_containing(None, None) is None


def test_name_hint_is_city_specific():
    assert name_suggests_area("Brno - Žabovřesky")
    assert not name_suggests_area("Kuřim")
