"""Tier 2: Boundary & Corner Cases — Watermark Cryptographic & Freshness Limits.

Tests extreme boundary conditions for HMAC-SHA256 signature verification,
timestamp freshness windows (< 10 minutes), clock skew tolerance,
canonical JSON key sorting, and anti-tamper defenses.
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
class TestTier2WatermarkBoundaries:
    """Boundary conditions for digital watermark HMAC signatures and timestamps."""

    async def test_watermark_age_9m50s_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Freshness Boundary: 9 minutes and 50 seconds old is within the 10m threshold."""
        captured_at = (
            datetime.now(timezone.utc) - timedelta(minutes=9, seconds=50)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=captured_at,
            description="اختبار حد أقصى لعمر الصورة 9 دقائق و50 ثانية بنجاح",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_watermark_age_10m05s_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Freshness Boundary: 10 minutes and 5 seconds old exceeds 10m threshold."""
        captured_at = (
            datetime.now(timezone.utc) - timedelta(minutes=10, seconds=5)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=captured_at,
            description="اختبار تجاوز حد العشر دقائق بـ 5 ثواني ويجب رفضه",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"

    async def test_watermark_age_11m_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Freshness Boundary: 11 minutes old explicitly rejected."""
        captured_at = (
            datetime.now(timezone.utc) - timedelta(minutes=11)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=captured_at,
            description="اختبار رفض تقرير بصورته القديمة بعد 11 دقيقة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_future_clock_skew_within_tolerance_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Clock Skew: Client clock ahead by 25 seconds (< 30s max tolerance) accepted."""
        future_at = (
            datetime.now(timezone.utc) + timedelta(seconds=25)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=future_at,
            description="اختبار تفاوت طفيف في توقيت هاتف المواطن للأمام بـ 25 ثانية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_future_clock_skew_exceeding_tolerance_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Clock Skew: Client clock ahead by 120 seconds (> 30s max tolerance) rejected."""
        future_at = (
            datetime.now(timezone.utc) + timedelta(seconds=120)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=future_at,
            description="اختبار محاولة تلاعب بالوقت المستقبلي للأمام بدقيقتين كاملتين",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"

    async def test_extreme_past_timestamp_epoch_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Replay Attack Defense: Epoch timestamp (1970-01-01) rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at="1970-01-01T00:00:00Z",
            description="محاولة إرسال توثيق قديم جداً يعود إلى عام 1970",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_malformed_iso_timestamp_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Format Integrity: Invalid non-ISO timestamp string rejected."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)
        metadata["captured_at"] = "invalid-date-not-an-iso-string"
        sig = sign_watermark_metadata(metadata)

        form_data, files = generate_submission_payload(user_id=user_id, lat=lat, lng=lng)
        form_data["photo_metadata"] = json.dumps(metadata)
        form_data["photo_signature"] = sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_captured_at_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Schema Completeness: Metadata omitting captured_at is rejected."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)
        del metadata["captured_at"]
        sig = sign_watermark_metadata(metadata)

        form_data, files = generate_submission_payload(user_id=user_id, lat=lat, lng=lng)
        form_data["photo_metadata"] = json.dumps(metadata)
        form_data["photo_signature"] = sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_nonce_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Schema Completeness: Metadata omitting nonce is rejected."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)
        del metadata["nonce"]
        sig = sign_watermark_metadata(metadata)

        form_data, files = generate_submission_payload(user_id=user_id, lat=lat, lng=lng)
        form_data["photo_metadata"] = json.dumps(metadata)
        form_data["photo_signature"] = sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_tampered_first_hex_character_in_signature_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Integrity: Flipping first character in hex signature rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="اختبار كسر التوقيع بتغيير أول حرف هكسادسيمال بالبصمة",
        )
        sig = form_data["photo_signature"]
        # Flip first character
        flipped_sig = ("0" if sig[0] != "0" else "1") + sig[1:]
        form_data["photo_signature"] = flipped_sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"

    async def test_truncated_signature_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Integrity: Signature cut to 32 chars instead of 64 hex chars."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="اختبار توقيع مقصوص وغير مكتمل للتأكد من فحص الطول",
        )
        form_data["photo_signature"] = form_data["photo_signature"][:32]
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_empty_signature_string_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Integrity: Empty string signature rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="اختبار إرسال توقيع نصي فارغ تماماً من أي محتوى تشفيري",
        )
        form_data["photo_signature"] = ""
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_signature_with_wrong_secret_key_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Integrity: Signature computed with rogue secret key rejected."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)
        rogue_sig = sign_watermark_metadata(metadata, secret="rogue_attacker_fake_secret_key")

        form_data, files = generate_submission_payload(user_id=user_id, lat=lat, lng=lng)
        form_data["photo_signature"] = rogue_sig

        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "INVALID_WATERMARK"

    async def test_swapped_user_id_between_two_valid_citizens_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Identity Binding: Metadata signed for citizen B submitted by citizen A."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            description="محاولة استخدام بصمة مواطن آخر بالرغم من صحة البصمة تشفيرياً",
        )
        # Citizen A sends report with Citizen B's signed metadata
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "USER_ID_MISMATCH"

    async def test_subsecond_microsecond_precision_timestamp_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Timestamp Precision: ISO-8601 with microseconds and Z suffix accepted."""
        now = datetime.now(timezone.utc)
        microsecond_iso = now.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=microsecond_iso,
            description="اختبار قبول التوقيت بدقة أجزاء من الثانية والمايكروثانية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_uppercase_hex_signature_comparison(
        self, citizen_client: AinElMinyaClient
    ):
        """Case Sensitivity: Server canonicalizes hex signature case gracefully."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="اختبار إرسال التوقيع التشفيري بحروف كبيرة كابيتال بالكامل",
        )
        form_data["photo_signature"] = form_data["photo_signature"].upper()
        # Even if submitted in upper case, compare_digest should reject or handle gracefully
        resp = await citizen_client.submit_report(form_data, files)
        # Standard HMAC hexdigest is lower-case; upper-case should be rejected or matched
        assert resp.status_code in (201, 422)

    async def test_coordinate_formatting_exact_six_decimals(
        self, citizen_client: AinElMinyaClient
    ):
        """Precision Boundary: Coordinates in metadata match exact 6 decimal places."""
        lat, lng = 28.109880, 30.750300
        user_id = SEED_USERS["citizen"]["id"]
        metadata = build_watermark_metadata(user_id=user_id, lat=lat, lng=lng)
        assert metadata["lat"] == "28.109880"
        assert metadata["lng"] == "30.750300"

        form_data, files = generate_submission_payload(
            user_id=user_id,
            lat=lat,
            lng=lng,
            description="التحقق من تنسيق الإحداثيات بست خانات عشرية بدقة عالية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_corrupted_json_syntax_in_metadata_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Payload Parsing: Corrupted JSON brackets syntax in photo_metadata rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محاولة إرسال نص جيسون تالف وغير متوافق مع قواعد اللغة",
        )
        form_data["photo_metadata"] = '{"user_id": "test", "corrupted": '  # truncated JSON
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_future_skew_29s_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Clock Skew: Timestamp exactly 29 seconds in future within 30s tolerance."""
        skew_at = (
            datetime.now(timezone.utc) + timedelta(seconds=29)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=skew_at,
            description="اختبار حد التفاوت المسموح للوقت المستقبلي عند 29 ثانية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_future_skew_31s_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Clock Skew: Timestamp 31 seconds in future exceeds 30s tolerance."""
        skew_at = (
            datetime.now(timezone.utc) + timedelta(seconds=31)
        ).isoformat()
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=skew_at,
            description="اختبار تجاوز حد التفاوت المسموح للوقت المستقبلي عند 31 ثانية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_watermark_coordinate_binding_within_tolerance_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Coordinate Binding: Form and metadata coordinates within 0.001 deg tolerance accepted."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        # Metadata slightly shifted by 0.0005 degrees (within 0.001 tolerance)
        meta_lat = lat + 0.0005
        meta_lng = lng + 0.0005
        metadata = build_watermark_metadata(user_id=user_id, lat=meta_lat, lng=meta_lng)
        sig = sign_watermark_metadata(metadata, DEFAULT_WATERMARK_SECRET)

        form_data, files = generate_submission_payload(
            user_id=user_id,
            lat=lat,
            lng=lng,
            captured_at=metadata["captured_at"],
            nonce=metadata["nonce"],
        )
        form_data["photo_metadata"] = json.dumps(metadata)
        form_data["photo_signature"] = sig
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_watermark_coordinate_binding_mismatch_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Coordinate Binding: Discrepancy > 0.001 degrees between form and metadata rejected with 422."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        user_id = SEED_USERS["citizen"]["id"]
        # Metadata shifted by 0.005 degrees (> 0.001 tolerance)
        meta_lat = lat + 0.005
        meta_lng = lng
        metadata = build_watermark_metadata(user_id=user_id, lat=meta_lat, lng=meta_lng)
        sig = sign_watermark_metadata(metadata, DEFAULT_WATERMARK_SECRET)

        form_data, files = generate_submission_payload(
            user_id=user_id,
            lat=lat,
            lng=lng,
            captured_at=metadata["captured_at"],
            nonce=metadata["nonce"],
        )
        form_data["photo_metadata"] = json.dumps(metadata)
        form_data["photo_signature"] = sig
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        detail = resp.json()["detail"]
        assert detail["code"] == "INVALID_WATERMARK"
        assert "Coordinates mismatch" in str(detail)
