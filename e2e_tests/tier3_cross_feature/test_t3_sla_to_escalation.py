"""Tier 3: Cross-Feature Combinations — SLA Lifecycle to Multi-Level Escalation.

Validates report timing from active state -> 75% warning -> Level 1 supervisor
escalation -> Level 2 official complaint -> Governor notifications.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestTier3SlaToEscalation:
    """Cross-feature multi-level escalation workflow testing."""

    async def test_full_lifecycle_sla_warning_to_level1_and_level2_complaint(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Cross-Feature: Complete SLA breach sequence through Level 1 and Level 2."""
        # 1. Citizen submits critical water emergency (12h SLA)
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق كبير وفيضان مياه الصرف في حي مأهول بالسكان",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # 2. Advance time to 9.5 hours (79% > 75%)
        await officer_client.time_travel(report_id, hours_ago=9.5)
        w_resp = await officer_client.run_sla_check()
        assert w_resp.json()["warnings_sent"] == 1

        # Verify authority officer receives warning
        officer_notifs = (await officer_client.get_notifications()).json()
        assert any(n["type"] == "sla_warning" and n["report_id"] == report_id for n in officer_notifs)

        # 3. Advance time to 13 hours (> 12h SLA deadline)
        await officer_client.time_travel(report_id, hours_ago=13.0)
        esc1_resp = await officer_client.run_sla_check()
        assert esc1_resp.json()["escalations_level1"] == 1

        # Verify report status is now 'escalated' at level 1
        rep_lvl1 = (await officer_client.get_report(report_id)).json()
        assert rep_lvl1["status"] == "escalated"
        assert rep_lvl1["escalation_level"] == 1

        # Verify supervisor and citizen notifications
        sup_notifs = (await supervisor_client.get_notifications()).json()
        assert any(n["type"] == "escalation" and n["report_id"] == report_id for n in sup_notifs)

        # 4. Advance time past 48 hours after escalation (e.g. 50 hours)
        await officer_client.time_travel(report_id, hours_ago=50.0)
        esc2_resp = await officer_client.run_sla_check()
        assert esc2_resp.json()["escalations_level2"] == 1

        # Verify report record converted to Level 2 (Official Complaint)
        rep_lvl2 = (await officer_client.get_report(report_id)).json()
        assert rep_lvl2["escalation_level"] == 2

        # Verify Super Admin / Governor office receives complaint notification
        admin_notifs = (await admin_client.get_notifications()).json()
        assert any(n["type"] == "official_complaint" and n["report_id"] == report_id for n in admin_notifs)

    async def test_timely_resolution_prevents_escalation(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Cross-Feature: Resolving report before SLA deadline cancels escalation logic."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفرة هبوط أسفلتي تم حلها في الموعد المحدد",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Authority routes and field tech resolves at hour 10 (well before 72h SLA)
        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم ردم الحفرة")

        # Advance time by 80 hours (past SLA)
        await officer_client.time_travel(report_id, hours_ago=80.0)
        check_resp = await officer_client.run_sla_check()
        # Resolved reports are skipped
        assert check_resp.json()["escalations_level1"] == 0

        rep = (await officer_client.get_report(report_id)).json()
        assert rep["status"] == "resolved"
        assert rep["escalation_level"] == 0

    async def test_supervisor_intervention_on_escalated_report(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
    ):
        """Cross-Feature: Supervisor can override decisions and reassign escalated report."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق شارع النيل نتيجة تسريب مياه تم تصعيده للمشرف",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Escalate past SLA
        await officer_client.time_travel(report_id, hours_ago=14.0)
        await officer_client.run_sla_check()

        # Supervisor intervenes to restart work
        resp = await supervisor_client.update_status(
            report_id,
            new_status="in_progress",
            note="تدخل مباشر من المشرف لتكليف فريق طوارئ فوري",
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "in_progress"

    async def test_citizen_receives_escalation_update_notification(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Cross-Feature: Citizen transparency — notified immediately when their report escalates."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق وتجمع مياه أمطار لإرسال إشعار التصعيد للمواطن",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.time_travel(report_id, hours_ago=14.0)
        await officer_client.run_sla_check()

        cit_notifs = (await citizen_client.get_notifications()).json()
        matching = [n for n in cit_notifs if n["report_id"] == report_id and n["type"] == "escalation"]
        assert len(matching) == 1
        assert "تصعيد" in matching[0]["title_ar"]

    async def test_admin_dashboard_kpis_reflect_escalation_lifecycle(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Cross-Feature: Dashboard escalated counter immediately reflects SLA breach."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق شارع الجمهورية بالمنيا لتحديث إحصائيات لوحة القيادة",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Initial dashboard check: 0 escalated
        dash_before = (await officer_client.get_admin_dashboard()).json()
        assert dash_before["escalated_count"] == 0

        # Advance past SLA and trigger check
        await officer_client.time_travel(report_id, hours_ago=14.0)
        await officer_client.run_sla_check()

        # Escalated count must now be 1
        dash_after = (await officer_client.get_admin_dashboard()).json()
        assert dash_after["escalated_count"] == 1
