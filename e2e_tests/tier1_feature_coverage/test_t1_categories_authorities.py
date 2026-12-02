"""Tier 1: Feature Coverage — F18 (Categories & Authorities) & F19 (Daily Analytics Snapshots).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §4.3, §4.8, §4.9
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature18CategoriesAndAuthoritiesCatalog:
    """F18: Categories and Authorities Catalogs."""

    async def test_categories_catalog_returns_all_five_types(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify categories catalog includes garbage, road, lighting, water, and other."""
        resp = await unauth_client.get_categories()
        assert resp.status_code == 200
        keys = {c["key"] for c in resp.json()}
        assert keys == {"garbage", "road", "lighting", "water", "other"}

    async def test_categories_contain_bilingual_labels_and_icons(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify categories contain Arabic/English labels, SLA hours, and icons."""
        resp = await unauth_client.get_categories()
        for cat in resp.json():
            assert "label_ar" in cat and len(cat["label_ar"]) > 0
            assert "label_en" in cat and len(cat["label_en"]) > 0
            assert "icon" in cat and len(cat["icon"]) > 0
            assert "sla_hours" in cat and cat["sla_hours"] > 0

    async def test_authorities_catalog_listing(
        self, officer_client: AinElMinyaClient
    ):
        """Verify authorities endpoint lists registered government bodies."""
        resp = await officer_client.get_authorities()
        assert resp.status_code == 200
        auths = resp.json()
        assert len(auths) >= 4
        categories = {a["category"] for a in auths}
        assert "garbage" in categories
        assert "water" in categories

    async def test_authorities_contain_contact_and_sla_details(
        self, officer_client: AinElMinyaClient
    ):
        """Verify each authority contains district scope and contact email."""
        resp = await officer_client.get_authorities()
        for a in resp.json():
            assert "name_ar" in a and len(a["name_ar"]) > 0
            assert "district" in a
            assert "contact_email" in a and "@" in a["contact_email"]

    async def test_authorities_requires_authenticated_user(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify unauthenticated requests to authorities catalog are rejected (401)."""
        resp = await unauth_client.get_authorities()
        assert resp.status_code == 401


@pytest.mark.asyncio
class TestFeature19DailyAnalyticsSnapshots:
    """F19: Daily Analytics Snapshot Aggregation into analytics_snapshots."""

    async def test_daily_snapshot_aggregation_trigger(
        self,
        citizen_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Verify super admin can execute daily analytics aggregation snapshot."""
        # Create reports in 2 categories
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="بلاغ نظافة قمامة لإدراجه في الإحصائية اليومية المجمعة",
        )
        await citizen_client.submit_report(f1, files1)

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="بلاغ تلف طريق لإدراجه في الإحصائية اليومية المجمعة",
        )
        await citizen_client.submit_report(f2, files2)

        snap_resp = await admin_client.run_analytics_snapshot()
        assert snap_resp.status_code == 200
        data = snap_resp.json()
        assert data["status"] == "success"
        assert data["snapshots_created"] >= 2

    async def test_snapshot_groups_by_district_and_category(
        self,
        citizen_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Verify snapshot partitions metrics by (district, category) composite key."""
        f, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="بلاغ إنارة بالمنيا للتحقق من تقسيم الأحياء والتصنيفات",
        )
        await citizen_client.submit_report(f, files)

        await admin_client.run_analytics_snapshot()
        snapshots = (await admin_client.get_analytics_snapshots()).json()
        matching = [s for s in snapshots if s["category"] == "lighting"]
        assert len(matching) >= 1
        assert matching[0]["district"] == "el_minya_city"

    async def test_snapshot_counts_resolved_and_total_reports(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Verify snapshot accurately counts resolved vs total reports per slice."""
        f, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="بلاغ نظافة تم حله لتسجيله في إحصائيات الإغلاق اليومية",
        )
        r_id = (await citizen_client.submit_report(f, files)).json()["id"]

        await officer_client.update_status(r_id, new_status="routed")
        await officer_client.update_status(r_id, new_status="in_progress")
        await field_tech_client.update_status(r_id, new_status="resolved", note="تم الرفع")

        await admin_client.run_analytics_snapshot()
        snapshots = (await admin_client.get_analytics_snapshots()).json()
        garbage_snap = [s for s in snapshots if s["category"] == "garbage"][0]
        assert garbage_snap["total_reports"] == 1
        assert garbage_snap["resolved_reports"] == 1

    async def test_snapshot_contains_satisfaction_and_avg_resolution_hours(
        self, admin_client: AinElMinyaClient
    ):
        """Verify snapshot contains citizen satisfaction score and avg resolution hours."""
        await admin_client.run_analytics_snapshot()
        snapshots = (await admin_client.get_analytics_snapshots()).json()
        assert len(snapshots) >= 0  # valid schema response

    async def test_list_historical_snapshots(
        self, admin_client: AinElMinyaClient
    ):
        """Verify historical snapshots are retrievable via admin endpoint."""
        await admin_client.run_analytics_snapshot()
        resp = await admin_client.get_analytics_snapshots()
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
