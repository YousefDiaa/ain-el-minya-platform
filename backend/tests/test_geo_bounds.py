"""Tests for Geographic Bounding Box Validation (El Minya Governorate)."""
import pytest
from fastapi import HTTPException

from app.services.geo_service import is_within_el_minya, validate_coordinates


def test_in_bounds_coordinates_accepted():
    """Test coordinates inside El Minya city and governorate."""
    # El Minya City center
    assert is_within_el_minya(28.109885, 30.750301) is True
    validate_coordinates(28.109885, 30.750301)

    # Mallawi center
    assert is_within_el_minya(27.7314, 30.8417) is True
    validate_coordinates(27.7314, 30.8417)

    # Beni Mazar
    assert is_within_el_minya(28.4961, 30.8003) is True
    validate_coordinates(28.4961, 30.8003)

    # Samalut
    assert is_within_el_minya(28.3122, 30.7103) is True
    validate_coordinates(28.3122, 30.7103)


def test_boundary_limits_accepted():
    """Test exact boundary points (min/max bounds)."""
    assert is_within_el_minya(27.5, 30.0) is True
    validate_coordinates(27.5, 30.0)

    assert is_within_el_minya(29.0, 31.5) is True
    validate_coordinates(29.0, 31.5)


def test_out_of_bounds_rejected():
    """Test coordinates outside El Minya raise 422 OUT_OF_BOUNDS."""
    # Cairo (lat 30.0444, lng 31.2357)
    assert is_within_el_minya(30.0444, 31.2357) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_coordinates(30.0444, 31.2357)
    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] == "OUT_OF_BOUNDS"
    assert "خارج النطاق الجغرافي لمحافظة المنيا" in exc_info.value.detail["message_ar"]
    assert "El Minya Governorate bounds" in exc_info.value.detail["message_en"]

    # Alexandria (lat 31.2001, lng 29.9187)
    assert is_within_el_minya(31.2001, 29.9187) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_coordinates(31.2001, 29.9187)
    assert exc_info.value.status_code == 422

    # Aswan / Luxor (lat 25.6872, lng 32.6396)
    assert is_within_el_minya(25.6872, 32.6396) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_coordinates(25.6872, 32.6396)
    assert exc_info.value.status_code == 422

    # Negative coordinates
    assert is_within_el_minya(-28.0, 30.5) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_coordinates(-28.0, 30.5)
    assert exc_info.value.status_code == 422
