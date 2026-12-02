"""Tier 1: Feature Coverage — F05 (Digital Watermark Verification).

Specifications:
- ORIGINAL_REQUEST.md R2
- Master Spec §6.1, §6.2
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    DEFAULT_WATERMARK_SECRET,
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import EL_MINYA_LANDMARKS
from e2e_tests.helpers.watermark_signer import (
    build_watermark_metadata,
    sign_watermark_metadata,
)


@pytest.mark.asyncio
class TestFeature05DigitalWatermarkVerification:
    """F05: Digital Watermark Verification and Anti-Fraud Security."""

    async def test_valid_watermark_signature_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify report submission succeeds with genuine HMAC-SHA256 watermark."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="تراكم مخلفات قمامة في شارع الجمهورية بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert data["ai_verified"] is True
        assert "photo_signature" in data

    async def test_canonical_json_key_sorting_passes_verification(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify metadata canonicalization strictly sorts keys for HMAC consistency."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)

        # Shuffle dictionary key insertion order
        shuffled = {
            "nonce": metadata["nonce"],
            "lat": metadata["lat"],
            "user_id": metadata["user_id"],
            "device_model": metadata["device_model"],
            "captured_at": metadata["captured_at"],
            "app_version": metadata["app_version"],
            "lng": metadata["lng"],
        }
        sig = sign_watermark_metadata(shuffled, DEFAULT_WATERMARK_SECRET)

        form_data, files = generate_submission_payload(
            user_id=user_id,
            lat=lat,
            lng=lng,
            captured_at=metadata["captured_at"],
            nonce=metadata["nonce"],
        )
        form_data["photo_metadata"] = json.dumps(shuffled)
        form_data["photo_signature"] = sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_tampered_signature_rejected_with_422(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify altered signature string fails watermark verification."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            tamper_signature=True,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        error_detail = resp.json()["detail"]
        assert error_detail["code"] == "INVALID_WATERMARK"

    async def test_tampered_coordinates_in_metadata_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify modified coordinates inside metadata payload break HMAC digest."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            tamper_metadata=True,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"

    async def test_user_id_mismatch_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify watermark signed with different citizen ID than submitter is rejected."""
        # Authenticated as SEED_USERS["citizen"], but signed with neighbor's ID
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "USER_ID_MISMATCH"

    async def test_expired_timestamp_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify photo captured more than 10 minutes ago is rejected as stale."""
        fifteen_minutes_ago = (
            datetime.now(timezone.utc) - timedelta(minutes=15)
        ).isoformat()

        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=fifteen_minutes_ago,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"
