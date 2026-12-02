"""Tier 1: Feature Coverage — F09 (PostGIS Duplicate Detection).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §7.4
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import (
    EL_MINYA_LANDMARKS,
    offset_coordinate_meters,
)


@pytest.mark.asyncio
class TestFeature09PostGisDuplicateDetection:
    """F09: Geospatial Duplicate Detection (100m radius, same category, 72h window)."""

    async def test_identical_coordinates_detected_as_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify two reports at exact same coordinates and category are linked as duplicate."""
        lat, lng = EL_MINYA_LANDMARKS["taha_hussein_st"]

        # 1. First citizen submits original report
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="هبوط أرضي خطر في شارع طه حسين بمدينة المنيا",
            lat=lat,
            lng=lng,
        )
        r1_resp = await citizen_client.submit_report(f1, files1)
        assert r1_resp.status_code == 201
        orig_id = r1_resp.json()["id"]

        # 2. Neighbor submits report at exact same point
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            description="حفرة وهبوط في الشارع تعطل حركة السيارات تماماً",
            lat=lat,
            lng=lng,
        )
        r2_resp = await neighbor_client.submit_report(f2, files2)
        assert r2_resp.status_code == 201
        r2_data = r2_resp.json()
        assert r2_data["duplicate_of"] == orig_id
        assert r2_data["status"] == "duplicate"

    async def test_report_within_50m_detected_as_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify report within 50 meters (well within 100m threshold) is detected as duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["corniche_el_nil"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=50.0, bearing_degrees=90)

        # First report
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="كسر في ماسورة مياه رئيسية على كورنيش النيل بالمنيا",
            lat=lat1,
            lng=lng1,
        )
        r1_resp = await citizen_client.submit_report(f1, files1)
        orig_id = r1_resp.json()["id"]

        # Neighbor report 50m away
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="water",
            description="مياه متدفقة بغزارة بالقرب من كورنيش النيل",
            lat=lat2,
            lng=lng2,
        )
        r2_resp = await neighbor_client.submit_report(f2, files2)
        assert r2_resp.status_code == 201
        assert r2_resp.json()["duplicate_of"] == orig_id

    async def test_report_beyond_100m_not_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify report located 150 meters away is treated as an independent incident."""
        lat1, lng1 = EL_MINYA_LANDMARKS["corniche_el_nil"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=150.0, bearing_degrees=90)

        # First report
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="تسريب مياه أمام كوبري النيل بمدينة المنيا",
            lat=lat1,
            lng=lng1,
        )
        r1_resp = await citizen_client.submit_report(f1, files1)
        assert r1_resp.status_code == 201

        # Second report 150m away
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="water",
            description="تسريب مياه آخر مستقل على مسافة 150 متر في منطقة أخرى",
            lat=lat2,
            lng=lng2,
        )
        r2_resp = await neighbor_client.submit_report(f2, files2)
        assert r2_resp.status_code == 201
        assert r2_resp.json()["duplicate_of"] is None
        assert r2_resp.json()["status"] != "duplicate"

    async def test_different_category_same_location_not_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify different category at same coordinates does NOT trigger duplicate detection."""
        lat, lng = EL_MINYA_LANDMARKS["governorate_hq"]

        # First report: road damage
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="تلف كبير في أسفلت الطريق أمام ديوان عام المحافظة",
            lat=lat,
            lng=lng,
        )
        r1_resp = await citizen_client.submit_report(f1, files1)
        assert r1_resp.status_code == 201

        # Second report: lighting failure at same spot
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            description="أعمدة الإنارة مطفأة تماماً أمام ديوان المحافظة",
            lat=lat,
            lng=lng,
        )
        r2_resp = await neighbor_client.submit_report(f2, files2)
        assert r2_resp.status_code == 201
        assert r2_resp.json()["duplicate_of"] is None

    async def test_resolved_report_not_considered_duplicate(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Verify resolved report does not block a new report at the same location."""
        lat, lng = EL_MINYA_LANDMARKS["minya_university"]

        # First report
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="تراكم مخلفات تم تنظيفه مسبقاً أمام الجامعة",
            lat=lat,
            lng=lng,
        )
        r1_resp = await citizen_client.submit_report(f1, files1)
        r1_id = r1_resp.json()["id"]

        # Resolve first report
        await officer_client.update_status(r1_id, new_status="routed")
        await officer_client.update_status(r1_id, new_status="in_progress")
        await officer_client.update_status(r1_id, new_status="resolved", note="تم رفع القمامة بالكامل")

        # New report at same location (recurring problem)
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="garbage",
            description="تراكم جديد للقمامة بعد تنظيف الموقع بيومين أمام الجامعة",
            lat=lat,
            lng=lng,
        )
        r2_resp = await neighbor_client.submit_report(f2, files2)
        assert r2_resp.status_code == 201
        assert r2_resp.json()["duplicate_of"] is None

    async def test_duplicate_response_contains_original_id_reference(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify duplicate response body explicitly points to parent report identifier."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="مشكلة الصرف الصحي في حي أرض سلطان بالمنيا",
        )
        orig = (await citizen_client.submit_report(f1, files1)).json()

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            lat=lat,
            lng=lng,
            description="تأكيد مشكلة الصرف الصحي في نفس الحي ونفس الشارع",
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()

        assert dup["duplicate_of"] == orig["id"]
