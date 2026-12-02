"""Tier 1: Feature Coverage — F06 (Geographic Bounds Enforcement).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §12.2
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import (
    BOUNDARY_INVALID_POINTS,
    DISTRICT_CENTERS,
)


@pytest.mark.asyncio
class TestFeature06GeographicBoundsEnforcement:
    """F06: Geographic Bounds Enforcement for El Minya Governorate (lat 27.5–29.0, lng 30.0–31.5)."""

    async def test_el_minya_city_coordinates_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in El Minya City center are accepted."""
        lat, lng = DISTRICT_CENTERS["el_minya_city"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="حفرة كبيرة تعيق المرور في وسط مدينة المنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert resp.json()["lat"] == lat
        assert resp.json()["lng"] == lng

    async def test_abu_qirqas_district_coordinates_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in Abu Qirqas district center are accepted."""
        lat, lng = DISTRICT_CENTERS["abu_qirqas"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="تسريب مياه في الشارع الرئيسي بمركز أبو قرقاص",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_mallawi_district_coordinates_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in Mallawi district center are accepted."""
        lat, lng = DISTRICT_CENTERS["mallawi"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="أعمدة إنارة معطلة بالقرب من محطة ملوي بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_samalut_district_coordinates_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in Samalut district center are accepted."""
        lat, lng = DISTRICT_CENTERS["samalut"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="تراكم مخلفات هدم وبناء على طريق سمالوط الزراعي",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_cairo_coordinates_rejected_as_out_of_bounds(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in Cairo (outside governorate) are rejected with 422."""
        lat, lng = 30.044420, 31.235712  # Cairo
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="بلاغ من موقع خارج حدود محافظة المنيا تماماً",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        error_detail = resp.json()["detail"]
        assert error_detail["code"] == "OUT_OF_BOUNDS"
        assert "خارج نطاق محافظة المنيا" in error_detail["message_ar"]

    async def test_alexandria_coordinates_rejected_as_out_of_bounds(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify coordinates located in Alexandria are rejected with 422."""
        lat, lng = 31.200092, 29.918739  # Alexandria
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="محاولة إرسال بلاغ من الإسكندرية إلى منظومة المنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"
