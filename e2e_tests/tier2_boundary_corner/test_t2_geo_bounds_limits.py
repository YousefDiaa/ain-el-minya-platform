"""Tier 2: Boundary & Corner Cases — Geographic Bounds Extreme Limits.

Tests exact sub-meter boundaries and extreme coordinate limits for
El Minya Governorate (lat: 27.5–29.0, lng: 30.0–31.5).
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
    BOUNDARY_VALID_POINTS,
    DISTRICT_CENTERS,
)


@pytest.mark.asyncio
class TestTier2GeoBoundsLimits:
    """Extreme limits and boundary edge tests for El Minya geographic constraints."""

    async def test_exact_southern_boundary_lat_27_500000_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: Exact southern boundary (lat 27.500000, lng 30.750000) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=27.500000,
            lng=30.750000,
            description="اختبار الحد الجنوبي الدقيق لمحافظة المنيا عند خط عرض 27.5 بالضبط",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_just_south_of_southern_boundary_lat_27_499990_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: 10 micro-degrees south of southern boundary rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=27.499990,
            lng=30.750000,
            description="اختبار تجاوز الحد الجنوبي لمحافظة المنيا بمسافة طفيفة جداً",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"

    async def test_exact_northern_boundary_lat_29_000000_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: Exact northern boundary (lat 29.000000, lng 30.750000) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=29.000000,
            lng=30.750000,
            description="اختبار الحد الشمالي الدقيق لمحافظة المنيا عند خط عرض 29.0 بالضبط",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_just_north_of_northern_boundary_lat_29_000010_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: 10 micro-degrees north of northern boundary rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=29.000010,
            lng=30.750000,
            description="اختبار تجاوز الحد الشمالي لمحافظة المنيا بمسافة طفيفة جداً",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"

    async def test_exact_western_boundary_lng_30_000000_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: Exact western boundary (lat 28.109880, lng 30.000000) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.109880,
            lng=30.000000,
            description="اختبار الحد الغربي الدقيق لمحافظة المنيا عند خط طول 30.0 بالضبط",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_just_west_of_western_boundary_lng_29_999990_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: 10 micro-degrees west of western boundary rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.109880,
            lng=29.999990,
            description="اختبار تجاوز الحد الغربي لمحافظة المنيا بمسافة طفيفة جداً",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"

    async def test_exact_eastern_boundary_lng_31_500000_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: Exact eastern boundary (lat 28.109880, lng 31.500000) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.109880,
            lng=31.500000,
            description="اختبار الحد الشرقي الدقيق لمحافظة المنيا عند خط طول 31.5 بالضبط",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_just_east_of_eastern_boundary_lng_31_500010_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Boundary Edge: 10 micro-degrees east of eastern boundary rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.109880,
            lng=31.500010,
            description="اختبار تجاوز الحد الشرقي لمحافظة المنيا بمسافة طفيفة جداً",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"

    async def test_southwest_corner_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Corner Limit: Exact South-West vertex (27.5, 30.0) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=27.500000,
            lng=30.000000,
            description="اختبار الركن الجنوبي الغربي الدقيق لحدود المحافظة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_northeast_corner_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Corner Limit: Exact North-East vertex (29.0, 31.5) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=29.000000,
            lng=31.500000,
            description="اختبار الركن الشمالي الشرقي الدقيق لحدود المحافظة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_southeast_corner_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Corner Limit: Exact South-East vertex (27.5, 31.5) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=27.500000,
            lng=31.500000,
            description="اختبار الركن الجنوبي الشرقي الدقيق لحدود المحافظة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_northwest_corner_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Corner Limit: Exact North-West vertex (29.0, 30.0) accepted."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=29.000000,
            lng=30.000000,
            description="اختبار الركن الشمالي الغربي الدقيق لحدود المحافظة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_null_island_coordinates_lat0_lng0_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Extreme Anomaly: Lat 0.0, Lng 0.0 (Null Island) rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=0.0,
            lng=0.0,
            description="محاولة إرسال إحداثيات خط الاستواء وخط غرينتش صفر وصفر",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422
        assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"

    async def test_north_pole_lat90_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Extreme Anomaly: North Pole coordinates (lat 90.0) rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=90.0,
            lng=30.75,
            description="محاولة إرسال إحداثيات القطب الشمالي الأقصى للمنظومة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_south_pole_lat_neg90_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Extreme Anomaly: South Pole coordinates (lat -90.0) rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=-90.0,
            lng=30.75,
            description="محاولة إرسال إحداثيات القطب الجنوبي الأقصى للمنظومة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_date_line_lng180_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Extreme Anomaly: International Date Line (lng 180.0) rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.109880,
            lng=180.0,
            description="محاولة إرسال إحداثيات خط التاريخ الدولي 180 درجة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_inverted_coordinates_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Inversion Anomaly: Swapping lat and lng (lat 30.75, lng 28.11) places report outside bounds."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=30.750300,  # Swapped: > 29.0
            lng=28.109880,  # Swapped: < 30.0
            description="اختبار تبديل خط الطول مكان خط العرض بالخطأ",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_deir_mawas_southern_district_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Southernmost District: Deir Mawas center (lat 27.643333) accepted."""
        lat, lng = DISTRICT_CENTERS["deir_mawas"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="بلاغ من أقصى جنوب المحافظة في مركز دير مواس",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_maghagha_northern_district_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Northern District: Maghagha center (lat 28.648333) accepted."""
        lat, lng = DISTRICT_CENTERS["maghagha"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="بلاغ من شمال محافظة المنيا في مركز مغاغة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201

    async def test_el_idwa_northernmost_district_accepted(
        self, citizen_client: AinElMinyaClient
    ):
        """Northernmost District: El Idwa center (lat 28.694722) accepted."""
        lat, lng = DISTRICT_CENTERS["el_idwa"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="بلاغ من أقصى شمال غرب المحافظة في مركز العدوة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
