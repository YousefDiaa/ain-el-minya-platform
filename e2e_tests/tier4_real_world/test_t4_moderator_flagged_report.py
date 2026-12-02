"""Tier 4: Real-World Scenario S06 — Objectionable / Inappropriate Photo Rejected.

Simulates content moderation lifecycle:
Citizen submits report containing inappropriate or objectionable material;
AI classifier detects flag, routes to Moderator queue ('pending_review');
Moderator inspects, rejects report with Arabic reason, and citizen is notified.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestScenario06ModeratorFlaggedReport:
    """S06: Content moderation and rejection of inappropriate civic submissions."""

    async def test_scenario_06_objectionable_report_moderation_workflow(
        self,
        citizen_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
    ):
        # 1. Citizen submits photo flagged as inappropriate or objectionable
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="other",
            description="صورة تتضمن عبارات مسيئة inappropriate ومخالفة لآداب النشر العامة",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report = submit_resp.json()
        report_id = report["id"]

        # AI classifier flags human review
        assert report["needs_human_review"] is True
        assert report["status"] == "pending_review"

        # 2. Moderator checks review queue
        review_queue = (await moderator_client.list_reports(status="pending_review")).json()
        assert any(r["id"] == report_id for r in review_queue)

        # 3. Moderator rejects report with explicit explanation in Arabic
        reject_reason = "تم رفض البلاغ لمخالفته شروط الاستخدام ولاحتوائه على محتوى غير لائق"
        reject_resp = await moderator_client.update_status(
            report_id,
            new_status="rejected",
            note=reject_reason,
        )
        assert reject_resp.status_code == 200
        rejected_data = reject_resp.json()
        assert rejected_data["status"] == "rejected"
        assert rejected_data["rejection_reason"] == reject_reason

        # 4. Citizen receives rejection notification with reason
        cit_notifs = (await citizen_client.get_notifications()).json()
        assert any(n["report_id"] == report_id and "rejected" in n["body_ar"] for n in cit_notifs)

        # 5. Rejected report does NOT appear on the public map
        public_map = (await citizen_client.get_public_map()).json()
        assert not any(f["properties"]["id"] == report_id for f in public_map["features"])
