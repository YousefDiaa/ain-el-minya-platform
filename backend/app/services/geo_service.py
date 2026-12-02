"""Geographic bounding box validation and geospatial calculation service for El Minya Governorate."""
import math
from typing import Tuple
from fastapi import HTTPException, status
from app.core.config import settings

OUT_OF_BOUNDS_DETAIL = {
    "code": "OUT_OF_BOUNDS",
    "message_ar": "الموقع خارج النطاق الجغرافي لمحافظة المنيا",
    "message_en": "Location is outside El Minya Governorate bounds",
}

EARTH_RADIUS_METERS = 6371000.0


def is_within_el_minya(lat: float, lng: float) -> bool:
    """Check if lat/lng coordinates fall within El Minya bounding box."""
    return (
        settings.MIN_LAT <= lat <= settings.MAX_LAT
        and settings.MIN_LNG <= lng <= settings.MAX_LNG
    )


def validate_coordinates(lat: float, lng: float) -> None:
    """
    Validate coordinates against El Minya bounding box.
    Raises HTTP 422 with OUT_OF_BOUNDS detail if outside.
    """
    if not is_within_el_minya(lat, lng):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=OUT_OF_BOUNDS_DETAIL,
        )


def haversine_distance_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Compute great-circle distance in meters between two geodetic points
    using the Haversine formula.
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_METERS * c


def offset_coordinate_meters(
    lat: float,
    lng: float,
    distance_meters: float,
    bearing_degrees: float = 90.0,
) -> Tuple[float, float]:
    """
    Offset a given coordinate by distance_meters in the direction of bearing_degrees.
    Default bearing 90 degrees is East.
    Returns (new_lat, new_lng).
    """
    bearing_rad = math.radians(bearing_degrees)
    lat_rad = math.radians(lat)
    lng_rad = math.radians(lng)

    angular_dist = distance_meters / EARTH_RADIUS_METERS

    new_lat_rad = math.asin(
        math.sin(lat_rad) * math.cos(angular_dist)
        + math.cos(lat_rad) * math.sin(angular_dist) * math.cos(bearing_rad)
    )

    new_lng_rad = lng_rad + math.atan2(
        math.sin(bearing_rad) * math.sin(angular_dist) * math.cos(lat_rad),
        math.cos(angular_dist) - math.sin(lat_rad) * math.sin(new_lat_rad),
    )

    return math.degrees(new_lat_rad), math.degrees(new_lng_rad)
