"""Tier 1: Feature Coverage — F17 (Admin KPIs & Heatmap API).

Specifications:
- ORIGINAL_REQUEST.md R4
- Master Spec §8.2, §10.2, §10.4
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import EL_MINYA_LANDMARKS


@pytest.mark.asyncio
class TestFeature17AdminKpisAndHeatmap:
    """F17: Admin Dashboard KPI calculations and Heatmap coordinate weighting."""

    async def test_kpi_total_and_pending_counts(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify dashboard accurately reflects total and pending report counts."""
        # Submit 2 reports
        for i in range(2):
            f, files = generate_submission_payload(
                user_id=SEED_USERS["citizen"]["id"],
                lat=28.1100 + (i * 0.005),
                lng=30.7500,
                description=f"بلاغ تجريبي رقم {i+1} للتحقق من عدادات لوحة القيادة",
            )
            await citizen_client.submit_report(f, files)

        dash = (await officer_client.get_admin_dashboard()).json()
        assert dash["total_reports"] == 2
        assert dash["pending_count"] == 2
        assert dash["resolved_count"] == 0
        assert dash["resolved_percentage"] == 0.0

    async def test_resolved_percentage_updates_on_closure(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Verify resolved percentage updates to 50% when 1 of 2 reports is resolved."""
        # Report 1
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.1100,
            lng=30.7500,
            description="البلاغ الأول الذي سيتم إغلاقه بنجاح بواسطة الفني",
        )
        r1_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Report 2 (remains open)
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=28.1200,
            lng=30.7600,
            description="البلاغ الثاني الذي سيظل معلقاً في حالة المراجعة الميدانية",
        )
        await citizen_client.submit_report(f2, files2)

        # Resolve Report 1
        await officer_client.update_status(r1_id, new_status="routed")
        await officer_client.update_status(r1_id, new_status="in_progress")
        await field_tech_client.update_status(r1_id, new_status="resolved", note="تم الإصلاح")

        dash = (await officer_client.get_admin_dashboard()).json()
        assert dash["total_reports"] == 2
        assert dash["resolved_count"] == 1
        assert dash["resolved_percentage"] == 50.0

    async def test_escalated_count_increments_on_sla_breach(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify escalated KPI counter reflects reports breached past SLA."""
        f, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق وتجمع مياه أمطار في نفق المنيا القديم",
        )
        r_id = (await citizen_client.submit_report(f, files)).json()["id"]

        # Breach SLA (13 hours)
        await officer_client.time_travel(r_id, hours_ago=13.0)
        await officer_client.run_sla_check()

        dash = (await officer_client.get_admin_dashboard()).json()
        assert dash["escalated_count"] == 1

    async def test_kpi_detailed_breakdown(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify detailed KPI endpoint returns category breakdown and citizen stats."""
        f, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="بلاغ نظافة لاختبار تصنيف الكي بي آي الإحصائي",
        )
        await citizen_client.submit_report(f, files)

        kpis = (await officer_client.get_admin_kpis()).json()
        assert "category_breakdown" in kpis
        assert kpis["category_breakdown"]["garbage"] >= 1
        assert kpis["registered_citizens"] >= 1

    async def test_heatmap_coordinates_and_weights(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
    ):
        """Verify heatmap endpoint returns weighted coordinates based on priority and upvotes."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        f, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            lat=lat,
            lng=lng,
            description="غرق وانفجار ماسورة رئيسية بحي أرض سلطان",
        )
        r_id = (await citizen_client.submit_report(f, files)).json()["id"]

        # Upvote to increase weight
        await neighbor_client.upvote_report(r_id)

        heatmap = (await officer_client.get_admin_heatmap()).json()
        points = heatmap["points"]
        assert len(points) == 1
        pt = points[0]
        assert pt["lat"] == lat
        assert pt["lng"] == lng
        assert pt["category"] == "water"
        assert pt["weight"] >= 4  # critical priority (4) + 1 upvote = 5
