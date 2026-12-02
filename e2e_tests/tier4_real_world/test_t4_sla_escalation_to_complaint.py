"""Tier 4: Real-World Scenario S05 — Unattended Pothole Escalating to Complaint.

Simulates delayed administrative response:
Road damage report unaddressed past 72h SLA deadline; triggers Level 1 escalation
to Supervisor, followed 48 hours later by Level 2 conversion into an Official Complaint.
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
class TestScenario05SlaEscalationToComplaint:
    """S05: Full escalation ladder from unaddressed road incident to official governor complaint."""

    async def test_scenario_05_unattended_incident_escalates_to_complaint(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        lat, lng = EL_MINYA_LANDMARKS["minya_university"]

        # 1. Citizen submits road damage report (72h SLA)
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            lat=lat,
            lng=lng,
            description="حفرة هبوط شديدة في الطريق المؤدي لبوابة جامعة المنيا لم يلتفت إليها أحد",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report_id = submit_resp.json()["id"]

        # 2. Advance time past 72 hours without authority action (73 hours elapsed)
        await officer_client.time_travel(report_id, hours_ago=73.0)

        # 3. SLA Cron runs and triggers Level 1 escalation to Supervisor
        cron1 = await officer_client.run_sla_check()
        assert cron1.status_code == 200
        assert cron1.json()["escalations_level1"] == 1

        # Check Level 1 report status
        rep_lvl1 = (await officer_client.get_report(report_id)).json()
        assert rep_lvl1["status"] == "escalated"
        assert rep_lvl1["escalation_level"] == 1

        # 4. Advance time another 49 hours without resolution (> 48h after Level 1)
        await officer_client.time_travel(report_id, hours_ago=49.0)

        # 5. SLA Cron runs again and triggers Level 2 escalation -> Official Complaint
        cron2 = await officer_client.run_sla_check()
        assert cron2.status_code == 200
        assert cron2.json()["escalations_level2"] == 1

        # Check Level 2 report status
        rep_lvl2 = (await officer_client.get_report(report_id)).json()
        assert rep_lvl2["escalation_level"] == 2

        # 6. Verify Governor Office (Super Admin) receives formal official complaint notification
        admin_notifs = (await admin_client.get_notifications()).json()
        complaints = [n for n in admin_notifs if n["type"] == "official_complaint" and n["report_id"] == report_id]
        assert len(complaints) == 1
        assert "شكوى رسمية" in complaints[0]["title_ar"]
