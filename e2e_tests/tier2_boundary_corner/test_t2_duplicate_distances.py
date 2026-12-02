"""Tier 2: Boundary & Corner Cases — Sub-Meter Duplicate Distance & Time Windows.

Tests sub-meter boundaries around the 100-meter radius threshold (99m vs 101m)
and the 72-hour sliding time window (71h50m vs 72h10m).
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
class TestTier2DuplicateDistances:
    """Sub-meter threshold boundaries and temporal limits for duplicate detection."""

    async def test_distance_99m_detected_as_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Distance Boundary: 99.0 meters (inside 100m threshold) is detected as duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["ard_sultan"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=99.0, bearing_degrees=90)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفرة هبوط في الأسفلت بحي أرض سلطان الأصلية",
            lat=lat1,
            lng=lng1,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            description="حفرة هبوط على بعد 99 متراً بالضبط من البلاغ الأول",
            lat=lat2,
            lng=lng2,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id
        assert dup["status"] == "duplicate"

    async def test_distance_100m_exact_boundary_detected_as_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Distance Boundary: Exactly 100.0 meters is detected as duplicate (dist <= 100m)."""
        lat1, lng1 = EL_MINYA_LANDMARKS["ard_sultan"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=100.0, bearing_degrees=0)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفرة هبوط في الأسفلت بحي أرض سلطان الأصلية",
            lat=lat1,
            lng=lng1,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            description="حفرة هبوط على بعد 100 متر بالضبط شمال البلاغ الأول",
            lat=lat2,
            lng=lng2,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id

    async def test_distance_101m_not_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Distance Boundary: 101.0 meters (outside 100m threshold) is NOT a duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["ard_sultan"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=101.0, bearing_degrees=90)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفرة هبوط في الأسفلت بحي أرض سلطان الأصلية",
            lat=lat1,
            lng=lng1,
        )
        await citizen_client.submit_report(f1, files1)

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            description="حفرة هبوط أخرى تبعد 101 متراً وتعد بلاغاً مستقلاً",
            lat=lat2,
            lng=lng2,
        )
        res = (await neighbor_client.submit_report(f2, files2)).json()
        assert res["duplicate_of"] is None
        assert res["status"] != "duplicate"

    async def test_distance_offset_north_0deg(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Directional Invariance: 80 meters North (0°) detected as duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["taha_hussein_st"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=80.0, bearing_degrees=0)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="أعمدة إنارة معطلة في شارع طه حسين بالمنيا",
            lat=lat1,
            lng=lng1,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            description="أعمدة معطلة على بعد 80 متراً جهة الشمال",
            lat=lat2,
            lng=lng2,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id

    async def test_distance_offset_south_180deg(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Directional Invariance: 80 meters South (180°) detected as duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["taha_hussein_st"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=80.0, bearing_degrees=180)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="أعمدة إنارة معطلة في شارع طه حسين بالمنيا",
            lat=lat1,
            lng=lng1,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            description="أعمدة معطلة على بعد 80 متراً جهة الجنوب",
            lat=lat2,
            lng=lng2,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id

    async def test_distance_offset_west_270deg(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Directional Invariance: 80 meters West (270°) detected as duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["taha_hussein_st"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=80.0, bearing_degrees=270)

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="أعمدة إنارة معطلة في شارع طه حسين بالمنيا",
            lat=lat1,
            lng=lng1,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            description="أعمدة معطلة على بعد 80 متراً جهة الغرب",
            lat=lat2,
            lng=lng2,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id

    async def test_temporal_window_71h50m_detected_as_duplicate(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Temporal Window Boundary: Report created 71.8 hours ago (< 72h) triggers duplicate."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="تراكم قمامة تم الإبلاغ عنه قبل 71 ساعة ونصف",
            lat=lat,
            lng=lng,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Rewind report 1 creation by 71.8 hours
        await officer_client.time_travel(orig_id, hours_ago=71.8)

        # Submit new report at same location
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="garbage",
            description="تأكيد مشكلة القمامة قبل إغلاق نافذة الـ 72 ساعة",
            lat=lat,
            lng=lng,
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id

    async def test_temporal_window_72h10m_not_duplicate(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Temporal Window Boundary: Report created 72.2 hours ago (> 72h) is NOT a duplicate."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="تراكم قمامة تم الإبلاغ عنه قبل أكثر من 72 ساعة كاملة",
            lat=lat,
            lng=lng,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Rewind report 1 creation by 72.2 hours
        await officer_client.time_travel(orig_id, hours_ago=72.2)

        # New report at same location now treated as fresh incident
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="garbage",
            description="تراكم قمامة جديد بعد انقضاء مهلة الـ 72 ساعة السابقة",
            lat=lat,
            lng=lng,
        )
        res = (await neighbor_client.submit_report(f2, files2)).json()
        assert res["duplicate_of"] is None
        assert res["status"] != "duplicate"

    async def test_rejected_report_at_same_point_not_duplicate(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
    ):
        """State Invalidation: Rejected report at same point does not trigger duplicate link."""
        lat, lng = EL_MINYA_LANDMARKS["corniche_el_nil"]
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="بلاغ تم رفضه سابقاً بسبب خطأ في الإدخال والمعاينة",
            lat=lat,
            lng=lng,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Moderator rejects the first report
        await moderator_client.update_status(orig_id, new_status="rejected", note="بيانات خاطئة")

        # Second citizen submits at exact same point
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="water",
            description="بلاغ صحيح ومستقل في نفس الموقع بعد رفض البلاغ الخاطئ",
            lat=lat,
            lng=lng,
        )
        res = (await neighbor_client.submit_report(f2, files2)).json()
        assert res["duplicate_of"] is None

    async def test_different_category_at_10m_distance_not_duplicate(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Cross-Category Immunity: Different category only 10m away is not a duplicate."""
        lat1, lng1 = EL_MINYA_LANDMARKS["minya_university"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=10.0, bearing_degrees=90)

        # Water leak
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="تسريب مياه أمام بوابة الجامعة الرئيسية",
            lat=lat1,
            lng=lng1,
        )
        await citizen_client.submit_report(f1, files1)

        # Lighting at 10m
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            description="كشاف إنارة مكسور على بعد 10 أمتار من موقع تسريب المياه",
            lat=lat2,
            lng=lng2,
        )
        res = (await neighbor_client.submit_report(f2, files2)).json()
        assert res["duplicate_of"] is None

    async def test_three_consecutive_nearby_reports_link_to_first(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        """Clustering: 3 neighbors submit within 50m; 2nd and 3rd both link to the 1st."""
        lat, lng = EL_MINYA_LANDMARKS["governorate_hq"]
        lat2, lng2 = offset_coordinate_meters(lat, lng, 30.0, bearing_degrees=0)
        lat3, lng3 = offset_coordinate_meters(lat, lng, 60.0, bearing_degrees=90)

        # Citizen 1 submits
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="البلاغ الأصلي الأول للمشكلة أمام ديوان المحافظة",
            lat=lat,
            lng=lng,
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Citizen 2 submits 30m away
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            description="البلاغ الثاني من الجار على بعد 30 متراً",
            lat=lat2,
            lng=lng2,
        )
        dup2 = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup2["duplicate_of"] == orig_id

        # Citizen 3 submits 60m away
        f3, files3 = generate_submission_payload(
            user_id=SEED_USERS["citizen_upvoter"]["id"],
            category="road",
            description="البلاغ الثالث من مواطن آخر على بعد 60 متراً",
            lat=lat3,
            lng=lng3,
        )
        dup3 = (await upvoter_client.submit_report(f3, files3)).json()
        assert dup3["duplicate_of"] == orig_id
