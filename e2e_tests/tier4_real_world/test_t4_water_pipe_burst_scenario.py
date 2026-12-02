"""Tier 4: Real-World Scenario S02 — Water Main Burst & Emergency SLA Near Corniche El Nil.

Simulates emergency response to a major water pipe rupture:
AI assigns critical priority (12h SLA), SLA cron evaluates 75% threshold,
dispatches warning alert, and field crew resolves the breach within deadline.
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
class TestScenario02WaterPipeBurst:
    """S02: Emergency water burst and SLA monitoring near Corniche El Nil."""

    async def test_scenario_02_water_burst_emergency_sla_lifecycle(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        lat, lng = EL_MINYA_LANDMARKS["corniche_el_nil"]

        # 1. Citizen reports severe water main break
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            lat=lat,
            lng=lng,
            description="غرق كورنيش النيل بالمنيا نتيجة كسر خط مياه طرد رئيسي وتوقف حركة المرور",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report = submit_resp.json()
        report_id = report["id"]

        # AI detects flood/emergency -> critical priority (12h SLA)
        assert report["ai_priority"] == "critical"

        # 2. Officer immediately routes and begins work
        await officer_client.update_status(report_id, new_status="routed", note="إخطار طوارئ شركة المياه")
        await officer_client.update_status(report_id, new_status="in_progress", note="غلق المحابس وبدء الحفر")

        # 3. Simulate passage of 9.2 hours (77% elapsed > 75% warning trigger)
        await officer_client.time_travel(report_id, hours_ago=9.2)

        # 4. 30-Minute SLA cron engine executes check
        cron_resp = await officer_client.run_sla_check()
        assert cron_resp.status_code == 200
        assert cron_resp.json()["warnings_sent"] == 1

        # 5. Authority officer inbox receives SLA warning alert
        officer_notifs = (await officer_client.get_notifications()).json()
        assert any(n["type"] == "sla_warning" and n["report_id"] == report_id for n in officer_notifs)

        # 6. Field technician finalizes emergency pipe repair before the 12h deadline
        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم لحام الكسر واستبدال الوصلة المتضررة وإعادة ضخ مياه الشرب",
            resolution_photo_url="/uploads/resolutions/pipe_welded.jpg",
        )
        assert resolve_resp.status_code == 200

        # 7. Final status inspection confirms resolved without supervisor escalation
        final_rep = (await officer_client.get_report(report_id)).json()
        assert final_rep["status"] == "resolved"
        assert final_rep["escalation_level"] == 0
