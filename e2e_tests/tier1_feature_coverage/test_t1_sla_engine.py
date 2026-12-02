"""Tier 1: Feature Coverage — F15 (30-Minute SLA Engine) & F16 (Multi-Level Escalation).

Specifications:
- ORIGINAL_REQUEST.md R3
- Master Spec §9.1, §9.2
"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature15SlaEngineAndTiming:
    """F15: SLA Computation and 75% Elapsed Warning Notifications."""

    async def test_critical_priority_sets_12h_deadline(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify critical incidents receive an SLA deadline 12 hours from creation."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق كبير وفيضان للمياه يهدد المساكن بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        data = resp.json()
        assert data["ai_priority"] == "critical"

        created_at = datetime.fromisoformat(data["created_at"])
        sla_deadline = datetime.fromisoformat(data["sla_deadline"])
        diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
        assert round(diff_hours) == 12

    async def test_high_priority_sets_24h_deadline(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify high priority incidents receive an SLA deadline 24 hours from creation."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="تسريب مياه مستمر في الماسورة الفرعية بشارع المحطة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        data = resp.json()
        assert data["ai_priority"] == "high"

        created_at = datetime.fromisoformat(data["created_at"])
        sla_deadline = datetime.fromisoformat(data["sla_deadline"])
        diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
        assert round(diff_hours) == 24

    async def test_medium_priority_sets_72h_deadline(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify medium priority incidents receive an SLA deadline 72 hours from creation."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفر وتكسير بالأسفلت يحتاج إلى رصف وتسوية عاجلة",
        )
        resp = await citizen_client.submit_report(form_data, files)
        data = resp.json()
        assert data["ai_priority"] == "medium"

        created_at = datetime.fromisoformat(data["created_at"])
        sla_deadline = datetime.fromisoformat(data["sla_deadline"])
        diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
        assert round(diff_hours) == 72

    async def test_low_priority_sets_168h_deadline(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify low priority incidents receive an SLA deadline 168 hours (7 days)."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="مخلفات بسيطة على جانبي الطريق الزراعي بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        data = resp.json()
        assert data["ai_priority"] == "low"

        created_at = datetime.fromisoformat(data["created_at"])
        sla_deadline = datetime.fromisoformat(data["sla_deadline"])
        diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
        assert round(diff_hours) == 168

    async def test_sla_check_dispatches_75_percent_warning(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Verify SLA cron triggers warning notification when elapsed time reaches 75%."""
        # 12h SLA report
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق مفاجئ لمياه الصرف في الشارع الرئيسي",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Rewind 9.5 hours (9.5 / 12 = 79% > 75%)
        await officer_client.time_travel(report_id, hours_ago=9.5)

        # Run SLA check
        check_resp = await officer_client.run_sla_check()
        assert check_resp.status_code == 200
        assert check_resp.json()["warnings_sent"] == 1

        # Verify authority officer receives warning notification
        officer_notifs = (await officer_client.get_notifications()).json()
        warning_notifs = [n for n in officer_notifs if n["type"] == "sla_warning"]
        assert len(warning_notifs) == 1
        assert "75%" in warning_notifs[0]["body_ar"]


@pytest.mark.asyncio
class TestFeature16MultiLevelEscalation:
    """F16: Multi-Level Escalation to Supervisor (Level 1) and Official Complaint (Level 2)."""

    async def test_sla_breach_triggers_level_1_escalation(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Verify report exceeding 100% SLA time auto-escalates to Level 1."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق شارع النيل بمياه مجهولة المصدر وتأخر المعاينة",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # 13 hours elapsed (> 12h SLA)
        await officer_client.time_travel(report_id, hours_ago=13.0)

        check_resp = await officer_client.run_sla_check()
        assert check_resp.status_code == 200
        assert check_resp.json()["escalations_level1"] == 1

        # Check report record
        rep = (await officer_client.get_report(report_id)).json()
        assert rep["escalation_level"] == 1
        assert rep["status"] == "escalated"
        assert rep["escalated_at"] is not None

    async def test_level_1_escalation_notifies_supervisor_and_citizen(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
    ):
        """Verify Level 1 escalation notifies both the governorate supervisor and the citizen."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق وتجمع مياه أمطار لم يتم التعامل معه نهائياً",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.time_travel(report_id, hours_ago=13.0)
        await officer_client.run_sla_check()

        # Check supervisor inbox
        sup_notifs = (await supervisor_client.get_notifications()).json()
        sup_esc = [n for n in sup_notifs if n["type"] == "escalation"]
        assert len(sup_esc) >= 1

        # Check citizen inbox
        cit_notifs = (await citizen_client.get_notifications()).json()
        cit_esc = [n for n in cit_notifs if n["type"] == "escalation"]
        assert len(cit_esc) >= 1

    async def test_48h_after_escalation_triggers_level_2_complaint(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Verify report remaining unaddressed 48h past Level 1 escalates to Level 2 (Official Complaint)."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق شارع الجمهورية مستمر منذ أيام بدون أي تدخل ميداني",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Breach SLA (13h elapsed) -> Trigger Level 1
        await officer_client.time_travel(report_id, hours_ago=13.0)
        await officer_client.run_sla_check()

        # Rewind additional 49 hours past escalation
        await officer_client.time_travel(report_id, hours_ago=49.0)

        # Second SLA check -> Trigger Level 2
        check2_resp = await officer_client.run_sla_check()
        assert check2_resp.status_code == 200
        assert check2_resp.json()["escalations_level2"] == 1

        # Verify report record
        rep = (await officer_client.get_report(report_id)).json()
        assert rep["escalation_level"] == 2

        # Verify admin receives official complaint notification
        admin_notifs = (await admin_client.get_notifications()).json()
        complaints = [n for n in admin_notifs if n["type"] == "official_complaint"]
        assert len(complaints) >= 1
        assert "شكوى رسمية" in complaints[0]["title_ar"]

    async def test_sla_level2_official_complaint_notification_dispatched(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Verify official complaint notification details when escalated to Level 2."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق كبير لمياه الصرف وتجاهل تام للبلاغ بالمنيا",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Breach SLA (13h elapsed) -> Trigger Level 1
        await officer_client.time_travel(report_id, hours_ago=13.0)
        await officer_client.run_sla_check()

        # Rewind 49h past escalation
        await officer_client.time_travel(report_id, hours_ago=49.0)
        await officer_client.run_sla_check()

        # Check report state
        rep = (await officer_client.get_report(report_id)).json()
        assert rep["escalation_level"] == 2

        # Check super_admin notifications specifically
        admin_notifs = (await admin_client.get_notifications()).json()
        complaints = [
            n for n in admin_notifs
            if n["type"] == "official_complaint" and n["report_id"] == report_id
        ]
        assert len(complaints) == 1
        target_complaint = complaints[0]
        assert target_complaint["is_read"] is False
        assert rep["report_number"] in target_complaint["title_ar"]
        assert rep["report_number"] in target_complaint["title_en"]
        assert "شكوى رسمية" in target_complaint["title_ar"]

    async def test_sla_escalation_ignores_resolved_reports(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Verify reports in 'resolved' state are never auto-escalated even if time exceeds SLA."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="تسريب مياه تم إصلاحه ومعالجته نهائياً بدون تأخير",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Transition report to routed -> in_progress -> resolved
        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم إنهاء أعمال الإصلاح واستبدال الوصلة التالفة بالكامل",
        )
        assert resolve_resp.status_code == 200

        # Confirm status is resolved
        rep = (await officer_client.get_report(report_id)).json()
        assert rep["status"] == "resolved"

        # Time travel well past SLA (e.g. 50 hours ago)
        await officer_client.time_travel(report_id, hours_ago=50.0)

        # Trigger SLA check
        check_resp = await officer_client.run_sla_check()
        assert check_resp.status_code == 200
        assert check_resp.json()["escalations_level1"] == 0
        assert check_resp.json()["escalations_level2"] == 0

        # Verify report remains resolved and unescalated
        rep_after = (await officer_client.get_report(report_id)).json()
        assert rep_after["status"] == "resolved"
        assert rep_after["escalation_level"] == 0

    async def test_sla_escalation_ignores_rejected_reports(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
    ):
        """Verify reports in 'rejected' state are never auto-escalated even if time exceeds SLA."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="بلاغ غير مطابق للشروط وتم رفضه من قبل المشرف المختص",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Reject report as moderator
        reject_resp = await moderator_client.update_status(
            report_id,
            new_status="rejected",
            note="المحتوى مكرر أو غير واضح المعالم",
        )
        assert reject_resp.status_code == 200

        rep = (await officer_client.get_report(report_id)).json()
        assert rep["status"] == "rejected"

        # Time travel well past SLA
        await officer_client.time_travel(report_id, hours_ago=40.0)

        # Trigger SLA check
        check_resp = await officer_client.run_sla_check()
        assert check_resp.status_code == 200
        assert check_resp.json()["escalations_level1"] == 0
        assert check_resp.json()["escalations_level2"] == 0

        # Verify report remains rejected
        rep_after = (await officer_client.get_report(report_id)).json()
        assert rep_after["status"] == "rejected"
        assert rep_after["escalation_level"] == 0
