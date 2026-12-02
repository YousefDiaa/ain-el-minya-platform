"""Tier 4: Real-World Scenario S03 — Broken Streetlight & Field Tech Resolution in Abu Qirqas.

Simulates field dispatch and technical resolution:
Citizen reports broken streetlight in Abu Qirqas center, Authority Officer assigns
to field tech, technician travels to site, fixes wiring, uploads photo proof, and closes report.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import DISTRICT_CENTERS


@pytest.mark.asyncio
class TestScenario03StreetlightFieldResolution:
    """S03: Field technician inspection and physical repair in Abu Qirqas."""

    async def test_scenario_03_field_tech_repair_workflow(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        lat, lng = DISTRICT_CENTERS["abu_qirqas"]

        # 1. Citizen reports dark street due to failed lighting
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            lat=lat,
            lng=lng,
            description="انقطاع كامل للإنارة في شارع المحطة بمركز أبو قرقاص ووجود أسلاك مكشوفة خطيرة",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report_id = submit_resp.json()["id"]

        # 2. Electricity authority officer reviews and dispatches field team
        await officer_client.update_status(report_id, new_status="routed", note="تحويل لشبكة كهرباء أبو قرقاص")
        await officer_client.update_status(
            report_id,
            new_status="in_progress",
            note="تكليف الفني مصطفى حسن بالانتقال بسيارة البرج",
        )

        # 3. Field technician conducts on-site repair and uploads resolution photo
        resolve_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم عزل الأسلاك المكشوفة وتركيب كشاف ليد جديد وإنارة الشارع بالكامل",
            resolution_photo_url="/uploads/resolutions/abu_qirqas_lamp_repaired.jpg",
        )
        assert resolve_resp.status_code == 200

        # 4. Check audit log and field technician attribution
        report_detail = (await citizen_client.get_report(report_id)).json()
        assert report_detail["status"] == "resolved"
        assert report_detail["resolved_by"] == SEED_USERS["field_tech"]["id"]
        assert report_detail["resolution_photo_url"] is not None

        # 5. Check citizen received resolution notification
        cit_notifs = (await citizen_client.get_notifications()).json()
        assert any(n["report_id"] == report_id and "resolved" in n["body_ar"] for n in cit_notifs)
