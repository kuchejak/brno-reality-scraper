"""The collection's area scope is all of statutory Brno.

The official WGS84 municipal boundary is shared with common.geo so the city
and area passes use exactly the same footprint.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Optional

from common.geo import is_in_target_area


def contains(lat: Optional[float], lon: Optional[float]) -> bool:
    return is_in_target_area(lat, lon)


def shape_containing(lat: Optional[float], lon: Optional[float]) -> Optional[str]:
    return "brno" if contains(lat, lon) else None


def name_suggests_area(text: Optional[str]) -> bool:
    """Whether locality text warrants resolving an otherwise unplaced row."""
    if not text:
        return False
    folded = unicodedata.normalize("NFKD", text.casefold())
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    return bool(re.search(r"\bbrno\b", folded))


def describe() -> dict:
    return {"scope": "statutory Brno", "boundary": "brno_boundary.geojson"}
