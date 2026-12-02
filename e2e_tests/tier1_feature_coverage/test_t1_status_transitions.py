"""Tier 1: Feature Coverage — F10 (Report Status Transitions & History).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §4.5, §8.2
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature10ReportStatusTransitionsAndHistory:
    """F10: Finite State Machine transitions and report_status_history audit trail."""

    async def test_transition_submitted_to_routed(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify report can be routed to responsible authority."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="تقرير لتجربة تحويل البلاغ إلى الجهة المختصة",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        report_id = submit_resp.json()["id"]

        route_resp = await officer_client.update_status(report_id, new_status="routed")
        assert route_resp.status_code == 200
        assert route_resp.json()["status"] == "routed"

    async def test_transition_routed_to_in_progress(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify routed report can be marked in progress by field authority."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="تقرير لتجربة بدء العمل الميداني وإصلاح العطل",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        progress_resp = await officer_client.update_status(report_id, new_status="in_progress")
        assert progress_resp.status_code == 200
        assert progress_resp.json()["status"] == "in_progress"

    async def test_field_tech_resolves_with_note(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Verify field tech can transition in_progress to resolved with proof note."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="عطل إنارة تم التوجه إليه وإصلاحه بواسطة الفني الميداني",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")

        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم استبدال الكشاف المحروق وتأمين الأسلاك بالكامل",
            resolution_photo_url="/uploads/resolutions/repaired_lamp.jpg",
        )
        assert resolve_resp.status_code == 200
        data = resolve_resp.json()
        assert data["status"] == "resolved"
        assert data["resolved_by"] == SEED_USERS["field_tech"]["id"]
        assert data["resolution_note"] == "تم استبدال الكشاف المحروق وتأمين الأسلاك بالكامل"

    async def test_invalid_state_jump_submitted_to_resolved_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify direct jump from submitted to resolved without in_progress is rejected."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محاولة تخطي المراحل والقفز المباشر من التقديم إلى الإغلاق",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Jump directly to resolved
        jump_resp = await officer_client.update_status(report_id, new_status="resolved")
        assert jump_resp.status_code == 400
        assert "Invalid status transition" in jump_resp.json()["detail"]

    async def test_field_tech_resolution_without_proof_rejected(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Verify field technician cannot resolve a report without note or photo proof."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محاولة إغلاق بلاغ بواسطة فني ميداني بدون تقديم إثبات حل",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")

        # Attempt to resolve with no note or photo
        fail_resp = await field_tech_client.update_status(report_id, new_status="resolved")
        assert fail_resp.status_code == 400
        assert "Resolution proof" in fail_resp.json()["detail"]

    async def test_status_history_captures_complete_audit_trail(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Verify history table contains immutable audit records for every status change."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="اختبار تتبع سجل العمليات وتغير الحالات الكامل بالبلاغ",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed", note="تحويل لقطاع النظافة")
        await officer_client.update_status(report_id, new_status="in_progress", note="بدء الرفع")
        await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="اكتمل العمل بنجاح",
        )

        detail_resp = await officer_client.get_report(report_id)
        assert detail_resp.status_code == 200
        history = detail_resp.json()["history"]

        assert len(history) == 4
        assert history[0]["new_status"] == "submitted"
        assert history[1]["new_status"] == "routed"
        assert history[2]["new_status"] == "in_progress"
        assert history[3]["new_status"] == "resolved"
