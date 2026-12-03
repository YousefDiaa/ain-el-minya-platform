"""Tests for HMAC-SHA256 Digital Watermark Verification and Anti-Fraud."""
from datetime import datetime, timedelta, timezone
import uuid
import pytest
from fastapi import HTTPException

from app.core.config import settings
from app.services.watermark_service import (
    compute_watermark_signature,
    compute_watermark_signature_standard,
    is_watermark_valid,
    validate_watermark,
    verify_watermark_freshness,
    verify_watermark_signature,
)


@pytest.fixture
def base_metadata():
    """Sample valid metadata bundle."""
    return {
        "user_id": str(uuid.uuid4()),
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "lat": "28.109885",
        "lng": "30.750301",
        "nonce": "a1b2c3d4e5f60718",
        "app_version": "1.0.0",
    }


def test_valid_watermark_passes(base_metadata):
    """Test that valid metadata and matching HMAC signature pass verification."""
    sig = compute_watermark_signature(base_metadata)
    assert verify_watermark_signature(base_metadata, sig) is True

    # Full validation
    validate_watermark(
        base_metadata,
        sig,
        user_id=base_metadata["user_id"],
        lat=28.109885,
        lng=30.750301,
    )
    assert is_watermark_valid(base_metadata, sig, user_id=base_metadata["user_id"], lat=28.109885, lng=30.750301) is True


def test_old_capture_is_accepted(base_metadata):
    """An offline capture uploaded days later is still valid: no maximum age."""
    old_time = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
    base_metadata["captured_at"] = old_time
    sig = compute_watermark_signature(base_metadata)

    assert verify_watermark_freshness(old_time) is True

    # Full validation passes for an old but validly signed capture.
    validate_watermark(
        base_metadata,
        sig,
        user_id=base_metadata["user_id"],
        lat=28.109885,
        lng=30.750301,
    )


def test_backdated_capture_breaks_signature(base_metadata):
    """Rewriting captured_at to look recent invalidates the signature."""
    old_time = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
    base_metadata["captured_at"] = old_time
    sig = compute_watermark_signature(base_metadata)

    backdated = dict(base_metadata)
    backdated["captured_at"] = datetime.now(timezone.utc).isoformat()

    assert verify_watermark_signature(backdated, sig) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(backdated, sig, user_id=base_metadata["user_id"])
    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] == "INVALID_WATERMARK"


def test_moved_capture_breaks_signature(base_metadata):
    """A photo cannot be moved to another location: lat/lng are signed."""
    old_time = (datetime.now(timezone.utc) - timedelta(hours=6)).isoformat()
    base_metadata["captured_at"] = old_time
    sig = compute_watermark_signature(base_metadata)

    moved = dict(base_metadata)
    moved["lat"] = "28.200000"

    assert verify_watermark_signature(moved, sig) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(moved, sig, user_id=base_metadata["user_id"])
    assert exc_info.value.status_code == 422


def test_future_skew_fails(base_metadata):
    """Test that a future timestamp beyond tolerated clock drift fails."""
    future_time = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    base_metadata["captured_at"] = future_time
    sig = compute_watermark_signature(base_metadata)

    assert verify_watermark_freshness(future_time) is False

    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(base_metadata, sig)
    assert exc_info.value.status_code == 422


def test_explicit_max_age_still_enforced_when_configured(base_metadata):
    """A deployment may opt back into a maximum age; the knob still works."""
    old_time = (datetime.now(timezone.utc) - timedelta(minutes=45)).isoformat()
    assert verify_watermark_freshness(old_time, max_age_minutes=10) is False
    assert verify_watermark_freshness(old_time, max_age_minutes=60) is True


def test_tampered_metadata_fails(base_metadata):
    """Test that modifying any metadata field invalidates the HMAC signature."""
    sig = compute_watermark_signature(base_metadata)

    # Tamper lat
    tampered = dict(base_metadata)
    tampered["lat"] = "28.109999"

    assert verify_watermark_signature(tampered, sig) is False
    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(tampered, sig)
    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] == "INVALID_WATERMARK"


def test_wrong_secret_key_fails(base_metadata):
    """Test that signature created with a wrong secret key is rejected."""
    wrong_sig = compute_watermark_signature(base_metadata, secret="attacker_fake_secret_key_1234567")
    assert verify_watermark_signature(base_metadata, wrong_sig) is False

    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(base_metadata, wrong_sig)
    assert exc_info.value.status_code == 422


def test_user_id_mismatch_fails(base_metadata):
    """Test that submitter user_id mismatch with metadata user_id fails."""
    sig = compute_watermark_signature(base_metadata)
    different_user_id = str(uuid.uuid4())

    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(base_metadata, sig, user_id=different_user_id)
    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] in ("USER_ID_MISMATCH", "INVALID_WATERMARK")


def test_coordinate_mismatch_tolerance(base_metadata):
    """Test that coordinates differing beyond tolerance (0.001) are rejected."""
    sig = compute_watermark_signature(base_metadata)

    # Close coordinates within tolerance -> should pass
    validate_watermark(base_metadata, sig, lat=28.109890, lng=30.750305, tolerance=0.001)

    # Far coordinates beyond tolerance -> should fail
    with pytest.raises(HTTPException) as exc_info:
        validate_watermark(base_metadata, sig, lat=28.120000, lng=30.750000, tolerance=0.001)
    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] == "INVALID_WATERMARK"
