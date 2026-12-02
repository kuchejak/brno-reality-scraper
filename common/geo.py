"""Geographic filtering against the official Brno municipal boundary."""

from __future__ import annotations

import math
import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

BRNO_BOUNDARY_PATH = Path(__file__).with_name("brno_boundary.geojson")


@lru_cache(maxsize=1)
def _boundary_polygons() -> list[list[list[list[float]]]]:
    """Read official Brno WGS84 GeoJSON; support polygon and multipolygon."""
    data = json.loads(BRNO_BOUNDARY_PATH.read_text(encoding="utf-8"))
    features = data.get("features", [])
    if not features and data.get("type") == "Feature":
        features = [data]
    polygons = []
    for feature in features:
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates", [])
        if geometry.get("type") == "Polygon":
            if coords:
                polygons.append(coords)
        elif geometry.get("type") == "MultiPolygon":
            polygons.extend(polygon for polygon in coords if polygon)
    if not polygons:
        raise ValueError(f"No polygon geometry in {BRNO_BOUNDARY_PATH}")
    return polygons


def _inside_ring(lon: float, lat: float, ring: list[list[float]]) -> bool:
    inside = False
    previous = ring[-1]
    for current in ring:
        x1, y1 = previous[0], previous[1]
        x2, y2 = current[0], current[1]
        if (y1 > lat) != (y2 > lat):
            crossing_lon = (x2 - x1) * (lat - y1) / (y2 - y1) + x1
            if lon < crossing_lon:
                inside = not inside
        previous = current
    return inside


EARTH_RADIUS_M = 6_371_000.0


def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters between two GPS points."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_M * c


def is_in_target_area(lat: Optional[float], lon: Optional[float]) -> bool:
    """True only when a coordinate falls inside the statutory Brno boundary."""
    if lat is None or lon is None:
        return False
    return any(
        _inside_ring(lon, lat, polygon[0])
        and not any(_inside_ring(lon, lat, hole) for hole in polygon[1:])
        for polygon in _boundary_polygons()
    )


def is_priority_zone(lat: Optional[float], lon: Optional[float]) -> bool:
    """No neighborhood priority zones are defined for the Brno city scope."""
    return False
