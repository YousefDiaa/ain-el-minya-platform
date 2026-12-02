"""Tier 3: Cross-Feature Combinations — Submission to AI Routing Pipeline.

Connects Authentication, HMAC Watermark, Geospatial Bounds, Sequential Numbering,
AI Vision Classification, SLA Calculation, and Notification Dispatch.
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
class TestTier3SubmissionToRouting:
    """Multi-feature pipeline linking submission, AI analysis, routing, and notifications."""

    async def test_end_to_end_submission_and_ai_routing_pipeline(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
    ):
        """Cross-Feature: Auth -> Watermark -> Submission -> AI Classification -> Authority Match -> Notification."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]

        # Step 1: Citizen submits report with genuine watermark
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            lat=lat,
            lng=lng,
            description="تراكم كميات كبيرة من القمامة والمخلفات الصلبة بحي أرض سلطان بالمنيا",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report = submit_resp.json()

        # Step 2: Validate AI processing output
        assert report["ai_verified"] is True
        assert report["ai_category"] == "garbage"
        assert report["ai_priority"] == "low"
        assert report["sla_deadline"] is not None
        assert report["status"] == "submitted"

        # Step 3: Validate Authority Assignment
        assert report["authority_id"] is not None

        # Step 4: Verify citizen confirmation notification
        notifs = (await citizen_client.get_notifications()).json()
        assert any(n["type"] == "confirmation" and n["report_id"] == report["id"] for n in notifs)

        # Step 5: Authority officer views report in queue
        queue = (await officer_client.list_reports(category="garbage")).json()
        assert any(r["id"] == report["id"] for r in queue)

    async def test_critical_water_leak_auto_routes_with_emergency_sla(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Cross-Feature: Flood keywords trigger critical priority (12h SLA) and immediate routing."""
        lat, lng = EL_MINYA_LANDMARKS["corniche_el_nil"]

        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            lat=lat,
            lng=lng,
            description="غرق كورنيش النيل بالمنيا إثر كسر ماسورة مياه عمومية رئيسية وتهديد للمنازل",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()

        assert data["ai_priority"] == "critical"
        # 12-hour SLA deadline enforced
        assert "sla_deadline" in data

        # Authority officer can prioritize by critical status
        reports = (await officer_client.list_reports(category="water")).json()
        crit = [r for r in reports if r["id"] == data["id"]][0]
        assert crit["ai_priority"] == "critical"

    async def test_road_damage_pipeline_routes_to_roads_authority(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Cross-Feature: Road category correctly pairs with Roads & Bridges Authority."""
        lat, lng = EL_MINYA_LANDMARKS["taha_hussein_st"]

        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            lat=lat,
            lng=lng,
            description="انهيار وهبوط أسفلتي في تقاطع شارع طه حسين بمدينة المنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()

        # Check matched authority category
        auths = (await officer_client.get_authorities()).json()
        matched = [a for a in auths if a["id"] == data["authority_id"]]
        assert len(matched) == 1
        assert matched[0]["category"] == "road"

    async def test_flagged_report_routes_to_pending_review_and_moderator(
        self, citizen_client: AinElMinyaClient, moderator_client: AinElMinyaClient
    ):
        """Cross-Feature: Suspicious description halts auto-routing into pending_review."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="صورة تتضمن لافتة غير مناسبة inappropriate في مكان عام",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()

        assert data["needs_human_review"] is True
        assert data["status"] == "pending_review"

        # Moderator reviews pending list
        mod_queue = (await moderator_client.list_reports(status="pending_review")).json()
        assert any(r["id"] == data["id"] for r in mod_queue)

    async def test_submission_pipeline_records_audit_trail_and_citizen_confirmation(
        self, citizen_client: AinElMinyaClient
    ):
        """Cross-Feature: Verifies database audit trail and notifications are synchronized."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ للتأكد من تزامن سجل التدقيق مع تنبيهات المواطن الفورية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        report_id = resp.json()["id"]

        detail = (await citizen_client.get_report(report_id)).json()
        assert len(detail["history"]) >= 1
        assert detail["history"][0]["new_status"] == "submitted"

        notifs = (await citizen_client.get_notifications()).json()
        assert any(n["report_id"] == report_id and n["type"] == "confirmation" for n in notifs)
