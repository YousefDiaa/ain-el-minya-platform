"""Geodetic coordinate fixtures and spatial utilities for El Minya Governorate.

Covers geographic bounds enforcement (lat 27.5-29.0, lng 30.0-31.5),
district centroids, boundary edge points, out-of-bounds coordinates,
and Haversine geodesic distance calculation.
"""
from __future__ import annotations

import math
from typing import Dict, Tuple

# El Minya Governorate official bounding box per Master Spec §12.2
EL_MINYA_BOUNDS = {
    "lat_min": 27.500000,
    "lat_max": 29.000000,
    "lng_min": 30.000000,
    "lng_max": 31.500000,
}

# District centroids across El Minya Governorate
DISTRICT_CENTERS: Dict[str, Tuple[float, float]] = {
    "el_minya_city": (28.109880, 30.750300),
    "abu_qirqas": (27.933333, 30.833333),
    "mallawi": (27.731389, 30.841944),
    "samalut": (28.312222, 30.710000),
    "beni_mazar": (28.496389, 30.800000),
    "maghagha": (28.648333, 30.841944),
    "matay": (28.418889, 30.779167),
    "deir_mawas": (27.643333, 30.852778),
    "el_idwa": (28.694722, 30.752222),
}

# Key landmarks in El Minya City
EL_MINYA_LANDMARKS = {
    "ard_sultan": (28.115400, 30.748200),
    "corniche_el_nil": (28.106500, 30.756200),
    "taha_hussein_st": (28.112100, 30.749500),
    "minya_university": (28.087200, 30.761000),
    "governorate_hq": (28.108900, 30.751200),
}

# Boundary edge points (Valid, inside the bounding box)
BOUNDARY_VALID_POINTS = [
    (27.500000, 30.750000),  # Southern limit
    (29.000000, 30.750000),  # Northern limit
    (28.109880, 30.000000),  # Western limit
    (28.109880, 31.500000),  # Eastern limit
    (27.500000, 30.000000),  # South-West corner
    (29.000000, 31.500000),  # North-East corner
    (27.500001, 30.000001),  # Inside boundary by 1e-6
    (28.999999, 31.499999),  # Inside boundary by 1e-6
]

# Out of bounds points (Invalid, should be rejected with 422)
BOUNDARY_INVALID_POINTS = [
    (27.499900, 30.750000),  # Just south of southern boundary
    (29.000100, 30.750000),  # Just north of northern boundary
    (28.109880, 29.999900),  # Just west of western boundary
    (28.109880, 31.500100),  # Just east of eastern boundary
    (30.044420, 31.235712),  # Cairo (outside El Minya)
    (31.200092, 29.918739),  # Alexandria (outside El Minya)
    (25.687243, 32.639637),  # Luxor (outside El Minya)
    (51.507351, -0.127758),  # London (international out-of-bounds)
]


def is_in_el_minya_bounds(lat: float, lng: float) -> bool:
    """Check whether a given latitude/longitude pair falls within El Minya bounds."""
    return (
        EL_MINYA_BOUNDS["lat_min"] <= float(lat) <= EL_MINYA_BOUNDS["lat_max"]
        and EL_MINYA_BOUNDS["lng_min"] <= float(lng) <= EL_MINYA_BOUNDS["lng_max"]
    )


def haversine_distance_meters(
    lat1: float, lng1: float, lat2: float, lng2: float
) -> float:
    """Calculate the great-circle distance between two geodetic coordinates in meters.

    Uses spherical earth model (R = 6,371,000 meters).
    """
    earth_radius = 6371000.0  # meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return earth_radius * c


def offset_coordinate_meters(
    lat: float,
    lng: float,
    distance_meters: float,
    bearing_degrees: float = 90.0,
) -> Tuple[float, float]:
    """Calculate new (lat, lng) offset from origin by an exact distance in meters.

    Args:
        lat: Initial latitude in decimal degrees.
        lng: Initial longitude in decimal degrees.
        distance_meters: Distance to offset along bearing.
        bearing_degrees: Compass direction (0=North, 90=East, 180=South, 270=West).
    """
    earth_radius = 6371000.0  # meters
    angular_distance = distance_meters / earth_radius
    bearing_rad = math.radians(bearing_degrees)

    lat_rad = math.radians(lat)
    lng_rad = math.radians(lng)

    new_lat_rad = math.asin(
        math.sin(lat_rad) * math.cos(angular_distance)
        + math.cos(lat_rad) * math.sin(angular_distance) * math.cos(bearing_rad)
    )

    new_lng_rad = lng_rad + math.atan2(
        math.sin(bearing_rad) * math.sin(angular_distance) * math.cos(lat_rad),
        math.cos(angular_distance) - math.sin(lat_rad) * math.sin(new_lat_rad),
    )

    return math.degrees(new_lat_rad), math.degrees(new_lng_rad)
