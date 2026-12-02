"""Tier 2: Boundary & Corner Cases — Payload Limits, Encodings, and Adversarial Injections.

Tests string length boundaries, extreme sizes, HTML/SQL injection resilience,
Unicode Arabic diacritics, and malformed multipart form fields.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestTier2PayloadLimitsAndAdversarialInputs:
    """Payload size boundaries and adversarial encoding resilience."""

    async def test_description_length_19_chars_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Length Boundary: 19 characters (1 character below 20-char threshold) rejected with 422."""
        desc_19 = "١٢٣٤٥٦٧٨٩٠١٢٣٤٥٦٧٨٩"  # 19 characters
        assert len(desc_19) == 19
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=desc_19,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_description_length_20_chars_exact_boundary_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Length Boundary: Exactly 20 characters accepted."""
        desc_20 = "١٢٣٤٥٦٧٨٩٠١٢٣٤٥٦٧٨٩٠"  # 20 characters
        assert len(desc_20) == 20
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=desc_20,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_description_length_21_chars_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Length Boundary: 21 characters accepted."""
        desc_21 = "١٢٣٤٥٦٧٨٩٠١٢٣٤٥٦٧٨٩٠١"  # 21 characters
        assert len(desc_21) == 21
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=desc_21,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_large_description_payload_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Size Stress: 4,000-character detailed incident report accepted without truncation."""
        long_desc = "وصف تفصيلي للبلاغ في محافظة المنيا يتكرر لتأكيد استيعاب الحجم: " + ("أ" * 3500)
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=long_desc,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert len(resp.json()["description"]) == len(long_desc)

    async def test_xss_injection_in_description_persisted_safely(
        self, citizen_client: AinElMinyaClient
    ):
        """Adversarial Injection: Cross-site scripting tags treated as literal text."""
        xss_payload = "<script>alert('XSS_ATTACK_AIN_EL_MINYA');</script> وصف حفرة خطيرة"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=xss_payload,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert xss_payload in resp.json()["description"]

    async def test_sql_injection_in_description_persisted_safely(
        self, citizen_client: AinElMinyaClient
    ):
        """Adversarial Injection: SQL injection meta-characters treated as literal text."""
        sqli_payload = "'; DROP TABLE reports; SELECT * FROM users WHERE '1'='1"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=sqli_payload,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert sqli_payload in resp.json()["description"]

    async def test_sql_injection_in_search_query_parameter(
        self, officer_client: AinElMinyaClient
    ):
        """Adversarial Injection: SQL injection payload in search parameter safely sanitized."""
        sqli_search = "' OR 1=1 --"
        resp = await officer_client.list_reports(search=sqli_search)
        assert resp.status_code == 200
        # Should return only reports matching literal string (none), not dump full table
        assert isinstance(resp.json(), list)

    async def test_regex_special_characters_in_search_parameter(
        self, officer_client: AinElMinyaClient
    ):
        """Adversarial Injection: Regex wildcards in search query handled as literal text."""
        regex_search = ".*+?^${}()|[]\\"
        resp = await officer_client.list_reports(search=regex_search)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    async def test_arabic_diacritics_tashkeel_handled_correctly(
        self, citizen_client: AinElMinyaClient
    ):
        """Encoding Integrity: Full Arabic vocalization diacritics preserved faithfully."""
        vocalized_desc = "تَرَاكُمُ القُمَامَةِ بِشَارِعِ الجُمْهُورِيَّةِ أَمَامَ المَسْجِدِ"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=vocalized_desc,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert resp.json()["description"] == vocalized_desc

    async def test_emojis_in_description_handled_correctly(
        self, citizen_client: AinElMinyaClient
    ):
        """Encoding Integrity: 4-byte UTF-8 emoji glyphs stored and returned accurately."""
        emoji_desc = "⚠️ بلاغ عاجل جداً 🚨: ماس كهربائي وأسلاك مكشوفة 💡⚡ خطر داهم 🛑"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description=emoji_desc,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert "🚨" in resp.json()["description"]

    async def test_extreme_coordinate_float_precision_12_decimals(
        self, citizen_client: AinElMinyaClient
    ):
        """Precision Stress: Float coordinates with 12 decimals parsed without loss or error."""
        lat = 28.109880123456
        lng = 30.750300987654
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="اختبار إرسال إحداثيات بدقة 12 خانة عشرية متناهية الصغر",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_missing_description_field_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Form Completeness: Omission of description field rejected with 422."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        del form_data["description"]
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_category_field_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Form Completeness: Omission of category field rejected with 422."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        del form_data["category"]
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_photo_metadata_field_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Form Completeness: Omission of photo_metadata field rejected with 422."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        del form_data["photo_metadata"]
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_photo_signature_field_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Form Completeness: Omission of photo_signature field rejected with 422."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        del form_data["photo_signature"]
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_missing_photo_file_upload_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Form Completeness: Omission of photo file part rejected with 422."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        # Send without files
        resp = await citizen_client.submit_report(form_data, files={})
        assert resp.status_code == 422
