"""Tier 2: Boundary & Corner Cases — Finite State Machine Invalid Transitions.

Exhaustively verifies illegal state transitions in the report lifecycle
finite-state machine (Spec §4.5, §8.2) and RBAC role authorization boundaries.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestTier2StateMachineInvalidTransitions:
    """Finite state machine illegal transition verification."""

    async def test_jump_submitted_to_in_progress_without_routing_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Illegal Jump: Direct transition submitted -> in_progress rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        resp = await officer_client.update_status(report_id, new_status="in_progress")
        assert resp.status_code == 400
        assert "Invalid status transition" in resp.json()["detail"]

    async def test_jump_submitted_to_escalated_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Illegal Jump: Direct transition submitted -> escalated rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        resp = await officer_client.update_status(report_id, new_status="escalated")
        assert resp.status_code == 400

    async def test_jump_routed_to_resolved_without_in_progress_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Illegal Jump: routed -> resolved without setting in_progress rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        resp = await officer_client.update_status(report_id, new_status="resolved")
        assert resp.status_code == 400

    async def test_backward_transition_resolved_to_submitted_rejected(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Terminal State: Re-opening resolved report back to submitted rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم الحل")

        resp = await officer_client.update_status(report_id, new_status="submitted")
        assert resp.status_code == 400

    async def test_backward_transition_resolved_to_routed_rejected(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Terminal State: Transitioning resolved report back to routed rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم الحل")

        resp = await officer_client.update_status(report_id, new_status="routed")
        assert resp.status_code == 400

    async def test_backward_transition_resolved_to_in_progress_rejected(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        """Terminal State: Transitioning resolved report back to in_progress rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")
        await officer_client.update_status(report_id, new_status="in_progress")
        await field_tech_client.update_status(report_id, new_status="resolved", note="تم الحل")

        resp = await officer_client.update_status(report_id, new_status="in_progress")
        assert resp.status_code == 400

    async def test_reviving_rejected_report_to_in_progress_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Terminal State: Transitioning rejected report to in_progress rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="rejected", note="مرفوض")
        resp = await officer_client.update_status(report_id, new_status="in_progress")
        assert resp.status_code == 400

    async def test_reviving_rejected_report_to_resolved_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Terminal State: Transitioning rejected report to resolved rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="rejected", note="مرفوض")
        resp = await officer_client.update_status(report_id, new_status="resolved")
        assert resp.status_code == 400

    async def test_reviving_rejected_report_to_routed_rejected(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Terminal State: Transitioning rejected report to routed rejected with 400."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="rejected", note="مرفوض")
        resp = await officer_client.update_status(report_id, new_status="routed")
        assert resp.status_code == 400

    async def test_jump_pending_review_to_resolved_directly_rejected(
        self, citizen_client: AinElMinyaClient, moderator_client: AinElMinyaClient
    ):
        """Illegal Jump: pending_review report cannot be resolved without moderation & routing."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محتوى مريب يتطلب المراجعة البشرية inappropriate",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        resp = await moderator_client.update_status(report_id, new_status="resolved")
        assert resp.status_code == 400

    async def test_citizen_updating_status_forbidden(
        self, citizen_client: AinElMinyaClient
    ):
        """RBAC Boundary: Citizen attempting to update report status rejected with 403."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        resp = await citizen_client.update_status(report_id, new_status="in_progress")
        assert resp.status_code == 403

    async def test_unauthenticated_status_update_rejected(
        self, citizen_client: AinElMinyaClient, unauth_client: AinElMinyaClient
    ):
        """Auth Boundary: Unauthenticated caller updating status rejected with 401."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        resp = await unauth_client.update_status(report_id, new_status="in_progress")
        assert resp.status_code == 401

    async def test_update_status_on_non_existent_report_returns_404(
        self, officer_client: AinElMinyaClient
    ):
        """Resource Boundary: Updating status of non-existent UUID returns 404 Not Found."""
        resp = await officer_client.update_status(
            "00000000-0000-4000-8000-000000000000", new_status="routed"
        )
        assert resp.status_code == 404

    async def test_super_admin_has_override_privilege(
        self,
        citizen_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        """Privilege Override: Super admin role can force-transition states when needed."""
        form_data, files = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"])
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # Super admin force resolves directly
        resp = await admin_client.update_status(
            report_id,
            new_status="resolved",
            note="إغلاق إداري استثنائي مباشر بواسطة مدير المنظومة",
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "resolved"
