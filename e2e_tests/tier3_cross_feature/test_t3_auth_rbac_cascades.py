"""Tier 3: Cross-Feature Combinations — 6-Role Collaborative RBAC Cascades.

Validates multi-role permission boundaries, handoffs, and privilege isolation
across citizen, field_tech, authority_officer, supervisor, moderator, and super_admin.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestTier3AuthRbacCascades:
    """Multi-role collaboration workflows and privilege isolation."""

    async def test_full_six_role_collaboration_cascade(
        self,
        citizen_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Cross-Feature: Complete 6-Role governance workflow on a single civic incident.

        Workflow:
        1. Citizen submits report (flagged for review).
        2. Moderator reviews and approves -> 'routed'.
        3. Authority Officer accepts and starts work -> 'in_progress'.
        4. Field Tech conducts on-site work with proof note -> 'resolved'.
        5. Supervisor reviews closed report in history.
        6. Super Admin audits analytics and snapshot.
        """
        # Step 1: Citizen submits
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محتوى للمراجعة المزدوجة inappropriate للتأكد من تسلسل الأدوار",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Step 2: Moderator clears and routes
        mod_resp = await moderator_client.update_status(
            report_id, new_status="routed", note="تمت مراجعة المحتوى وإجازته للعمل"
        )
        assert mod_resp.status_code == 200

        # Step 3: Officer marks in progress
        off_resp = await officer_client.update_status(
            report_id, new_status="in_progress", note="تكليف فرقة الصيانة الميدانية"
        )
        assert off_resp.status_code == 200

        # Step 4: Field Tech resolves with proof
        tech_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم إنهاء الإصلاحات الميدانية واختبار الموقع",
        )
        assert tech_resp.status_code == 200

        # Step 5: Supervisor views full history
        sup_view = (await supervisor_client.get_report(report_id)).json()
        assert sup_view["status"] == "resolved"
        assert len(sup_view["history"]) == 4

        # Step 6: Super Admin audits KPI & triggers snapshot
        dash = (await admin_client.get_admin_dashboard()).json()
        assert dash["resolved_count"] == 1
        snap = await admin_client.run_analytics_snapshot()
        assert snap.status_code == 200

    async def test_privilege_escalation_block_citizen_cannot_impersonate_officer(
        self, citizen_client: AinElMinyaClient
    ):
        """Privilege Isolation: Citizen attempting to execute officer endpoints rejected (403)."""
        resp = await citizen_client.get_admin_dashboard()
        assert resp.status_code == 403

    async def test_field_tech_cannot_access_admin_analytics(
        self, field_tech_client: AinElMinyaClient
    ):
        """Privilege Isolation: Field technician role has no access to executive KPI dashboard."""
        resp = await field_tech_client.get_admin_dashboard()
        assert resp.status_code == 403

    async def test_moderator_reviews_and_approves_flagged_report_to_routed(
        self,
        citizen_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
    ):
        """Cross-Feature: Moderator queue triage from pending_review to routed."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محتوى مريب يتطلب الفحص البشري الدقيق inappropriate",
        )
        rep = (await citizen_client.submit_report(form_data, files)).json()
        assert rep["status"] == "pending_review"

        # Moderator reviews
        route_resp = await moderator_client.update_status(rep["id"], new_status="routed")
        assert route_resp.status_code == 200
        assert route_resp.json()["status"] == "routed"

    async def test_super_admin_unrestricted_governance_capabilities(
        self,
        citizen_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Super Admin Authority: Super admin can access dashboard, reports, KPIs, snapshots, and overrides."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        rep_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        dash = await admin_client.get_admin_dashboard()
        assert dash.status_code == 200

        kpis = await admin_client.get_admin_kpis()
        assert kpis.status_code == 200

        heatmap = await admin_client.get_admin_heatmap()
        assert heatmap.status_code == 200

        override = await admin_client.update_status(rep_id, new_status="resolved", note="تجاوز إداري")
        assert override.status_code == 200
