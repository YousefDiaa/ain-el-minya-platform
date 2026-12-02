"""Tier 4: Real-World Scenario S01 — Garbage Accumulation Crisis in Ard Sultan.

Simulates complete civic journey: Citizen reports severe garbage accumulation in Ard Sultan,
El Minya City. AI classifies and assigns priority, system routes to Cleaning Authority,
SLA deadline set, field cleanup executed with proof, citizen notified, and case closed.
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
class TestScenario01GarbageCrisis:
    """S01: Garbage accumulation crisis lifecycle in Ard Sultan."""

    async def test_scenario_01_complete_garbage_crisis_lifecycle(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]

        # 1. Citizen captures watermarked photo and submits
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            lat=lat,
            lng=lng,
            description="تراكم كميات ضخمة من القمامة والمخلفات أمام مدرسة الأحرار بحي أرض سلطان بمدينة المنيا",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report = submit_resp.json()
        report_id = report["id"]
        report_number = report["report_number"]

        assert "MNY-" in report_number
        assert report["ai_verified"] is True
        assert report["status"] == "submitted"

        # 2. Citizen checks notification inbox for confirmation
        cit_notifs = (await citizen_client.get_notifications()).json()
        assert any(n["report_id"] == report_id and n["type"] == "confirmation" for n in cit_notifs)

        # 3. Authority officer views unrouted reports and routes to sanitation team
        reports_queue = (await officer_client.list_reports(status="submitted", category="garbage")).json()
        assert any(r["id"] == report_id for r in reports_queue)

        route_resp = await officer_client.update_status(
            report_id,
            new_status="routed",
            note="تحويل البلاغ لإدارة النظافة والتجميل بمدينة المنيا للمعاينة العاجلة",
        )
        assert route_resp.status_code == 200

        # 4. Sanitation dispatch moves report to in_progress
        prog_resp = await officer_client.update_status(
            report_id,
            new_status="in_progress",
            note="انطلاق سيارة الجمع واللوادر لرفع التراكمات",
        )
        assert prog_resp.status_code == 200

        # 5. Field tech completes waste removal and uploads resolution proof
        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم رفع كافة أطنان القمامة ورش المنطقة بالمطهرات وغسيل الشارع",
            resolution_photo_url="/uploads/resolutions/ard_sultan_clean.jpg",
        )
        assert resolve_resp.status_code == 200
        resolved_report = resolve_resp.json()
        assert resolved_report["status"] == "resolved"
        assert resolved_report["resolved_by"] == SEED_USERS["field_tech"]["id"]

        # 6. Citizen verifies resolution in their timeline
        my_report = (await citizen_client.get_report(report_id)).json()
        assert my_report["status"] == "resolved"
        assert len(my_report["history"]) == 4  # submitted -> routed -> in_progress -> resolved
