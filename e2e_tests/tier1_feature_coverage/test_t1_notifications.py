"""Tier 1: Feature Coverage — F13 (In-App Notification System).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §4.7, §11
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature13InAppNotificationSystem:
    """F13: In-App Notification Dispatch, Retrieval, and Read Tracking."""

    async def test_submission_dispatches_confirmation_notification(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify report creation triggers an immediate confirmation notification."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ للتأكد من وصول إشعار الاستلام والتأكيد الفوري",
        )
        await citizen_client.submit_report(form_data, files)

        notifs_resp = await citizen_client.get_notifications()
        assert notifs_resp.status_code == 200
        notifs = notifs_resp.json()
        assert len(notifs) >= 1
        conf = notifs[0]
        assert conf["type"] == "confirmation"
        assert conf["is_read"] is False

    async def test_status_update_dispatches_status_notification(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify status change triggers a status update notification for the citizen."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ لتجربة إشعار تغيير الحالة والمتابعة من الجهة المختصة",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await officer_client.update_status(report_id, new_status="routed")

        notifs = (await citizen_client.get_notifications()).json()
        assert len(notifs) >= 2
        update_notif = notifs[0]  # newest first
        assert update_notif["type"] == "status_update"
        assert "routed" in update_notif["body_ar"]

    async def test_notifications_contain_bilingual_content(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify notifications provide both Arabic and English titles and bodies."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="التحقق من توفر الإشعارات باللغتين العربية والإنجليزية",
        )
        await citizen_client.submit_report(form_data, files)

        notifs = (await citizen_client.get_notifications()).json()
        notif = notifs[0]
        assert "title_ar" in notif and len(notif["title_ar"]) > 0
        assert "title_en" in notif and len(notif["title_en"]) > 0
        assert "body_ar" in notif and len(notif["body_ar"]) > 0
        assert "body_en" in notif and len(notif["body_en"]) > 0

    async def test_mark_notification_as_read(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify marking a notification as read updates its is_read flag."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ لاختبار تحديد الإشعار كمقروء في مركز التنبيهات",
        )
        await citizen_client.submit_report(form_data, files)

        notifs = (await citizen_client.get_notifications()).json()
        notif_id = notifs[0]["id"]
        assert notifs[0]["is_read"] is False

        read_resp = await citizen_client.mark_notification_read(notif_id)
        assert read_resp.status_code == 200

        updated_notifs = (await citizen_client.get_notifications()).json()
        matching = [n for n in updated_notifs if n["id"] == notif_id]
        assert matching[0]["is_read"] is True

    async def test_cannot_read_another_users_notification(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify user cannot mark another citizen's notification as read (403 Forbidden)."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="إشعار يخص المواطن الأول ولا يحق للجار التلاعب به",
        )
        await citizen_client.submit_report(form_data, files)
        notifs = (await citizen_client.get_notifications()).json()
        target_id = notifs[0]["id"]

        # Neighbor attempts to mark citizen's notification
        resp = await neighbor_client.mark_notification_read(target_id)
        assert resp.status_code == 403

    async def test_mark_non_existent_notification_returns_404(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify marking non-existent notification returns 404 Not Found."""
        resp = await citizen_client.mark_notification_read("00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404
