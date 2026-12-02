"""Tier 3: Cross-Feature Combinations — Field Resolution to Admin KPI & Snapshot Updates.

Validates the full closure lifecycle: field technician on-site repair proof,
citizen notification, admin dashboard KPI computation, and daily snapshot aggregation.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestTier3ResolutionToKpi:
    """Field resolution verification, KPI recalculation, and snapshot aggregation."""

    async def test_field_resolution_proof_updates_admin_kpis_and_snapshot_metrics(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Cross-Feature: Submission -> Assignment -> Tech repair with photo -> KPI resolved % -> Daily Snapshot."""
        # 1. Citizen submits report
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="عطل إنارة خطير وكشاف ساقط بالشارع الرئيسي",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # 2. Officer routes to field team
        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")

        # 3. Field tech completes work and provides photo proof
        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم استبدال العمود وتثبيت الكشاف الجديد بنجاح",
            resolution_photo_url="/uploads/resolutions/lamp_fixed_proof.jpg",
        )
        assert resolve_resp.status_code == 200

        # 4. Verify Citizen receives resolution notification
        cit_notifs = (await citizen_client.get_notifications()).json()
        assert any(n["report_id"] == report_id and "resolved" in n["body_ar"] for n in cit_notifs)

        # 5. Verify Admin Dashboard reflects 100% resolved
        dash = (await officer_client.get_admin_dashboard()).json()
        assert dash["total_reports"] == 1
        assert dash["resolved_count"] == 1
        assert dash["resolved_percentage"] == 100.0

        # 6. Execute Daily Analytics Snapshot
        snap_resp = await admin_client.run_analytics_snapshot()
        assert snap_resp.status_code == 200
        snapshots = (await admin_client.get_analytics_snapshots()).json()
        lighting_snap = [s for s in snapshots if s["category"] == "lighting"][0]
        assert lighting_snap["resolved_reports"] == 1

    async def test_multiple_resolutions_increment_dashboard_percentage_and_count(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Cross-Feature: Incremental resolution updates KPI rates from 0% -> 50% -> 100%."""
        r_ids = []
        for i in range(2):
            f, files = generate_submission_payload(
                user_id=SEED_USERS["citizen"]["id"],
                lat=28.1100 + (i * 0.005),
                lng=30.7500,
                description=f"بلاغ تجريبي رقم {i+1} لحساب نسبة الإنجاز والحل",
            )
            r_ids.append((await citizen_client.submit_report(f, files)).json()["id"])

        # Initial state: 0% resolved
        d0 = (await officer_client.get_admin_dashboard()).json()
        assert d0["resolved_percentage"] == 0.0

        # Resolve first report: 50%
        await officer_client.update_status(r_ids[0], new_status="routed")
        await officer_client.update_status(r_ids[0], new_status="in_progress")
        await field_tech_client.update_status(r_ids[0], new_status="resolved", note="حل 1")

        d1 = (await officer_client.get_admin_dashboard()).json()
        assert d1["resolved_percentage"] == 50.0

        # Resolve second report: 100%
        await officer_client.update_status(r_ids[1], new_status="routed")
        await officer_client.update_status(r_ids[1], new_status="in_progress")
        await field_tech_client.update_status(r_ids[1], new_status="resolved", note="حل 2")

        d2 = (await officer_client.get_admin_dashboard()).json()
        assert d2["resolved_percentage"] == 100.0

    async def test_resolution_photo_url_and_note_persisted_in_audit_history(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Cross-Feature: Status history and report detail retain resolution proof forever."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="توثيق الإغلاق الميداني بالصور",
            resolution_photo_url="/uploads/proof_image_123.jpg",
        )

        detail = (await officer_client.get_report(report_id)).json()
        assert detail["resolution_photo_url"] == "/uploads/proof_image_123.jpg"
        assert detail["resolution_note"] == "توثيق الإغلاق الميداني بالصور"
        assert detail["resolved_by"] == SEED_USERS["field_tech"]["id"]

    async def test_citizen_notified_on_successful_resolution(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Cross-Feature: Notification contains report number and resolution status text."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        rep_data = (await citizen_client.submit_report(form_data, files)).json()
        report_id = rep_data["id"]
        report_num = rep_data["report_number"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم الانتهاء")

        notifs = (await citizen_client.get_notifications()).json()
        res_notif = [n for n in notifs if n["report_id"] == report_id and "resolved" in n["body_ar"]][0]
        assert report_num in res_notif["title_ar"]

    async def test_admin_analytics_snapshot_aggregates_average_resolution_hours(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Cross-Feature: Snapshot records average resolution hours metric."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم رصف الموقع")

        await admin_client.run_analytics_snapshot()
        snapshots = (await admin_client.get_analytics_snapshots()).json()
        assert len(snapshots) >= 1
        assert "avg_resolution_hours" in snapshots[0]
