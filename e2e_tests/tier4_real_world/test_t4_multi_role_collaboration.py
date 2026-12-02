"""Tier 4: Real-World Scenario S08 — Full 6-Role Collaborative Governance.

Simulates complete civic operational collaboration across all 6 roles:
1. Citizen submits report.
2. Moderator reviews flagged content.
3. Authority Officer assigns to technician.
4. Field Tech conducts repair & provides proof.
5. Supervisor reviews status & closes inquiry.
6. Super Admin audits system KPIs & snapshots.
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
class TestScenario08MultiRoleCollaboration:
    """S08: End-to-end 6-role cooperative workflow."""

    async def test_scenario_08_complete_six_role_collaboration(
        self,
        citizen_client: AinElMinyaClient,
        moderator_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
        supervisor_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        lat, lng = EL_MINYA_LANDMARKS["minya_university"]

        # Role 1: Citizen submits report
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            lat=lat,
            lng=lng,
            description="كشاف إنارة معلق بأسلاك مكشوفة أمام بوابة كلية الهندسة inappropriate",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report_id = submit_resp.json()["id"]

        # Role 2: Moderator reviews flagged submission and approves routing
        mod_resp = await moderator_client.update_status(
            report_id,
            new_status="routed",
            note="المحتوى سليم وتعبير المواطن عن الخطورة تم إقراره",
        )
        assert mod_resp.status_code == 200

        # Role 3: Authority Officer accepts and dispatches field team
        off_resp = await officer_client.update_status(
            report_id,
            new_status="in_progress",
            note="تكليف الفني مصطفى بالانتقال مع وحدة الصيانة",
        )
        assert off_resp.status_code == 200

        # Role 4: Field Tech completes repair with resolution photo
        tech_resp = await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم فك الكشاف المعطل وتركيب وحدة إنارة جديدة وعزل الأسلاك",
            resolution_photo_url="/uploads/resolutions/eng_faculty_lighting.jpg",
        )
        assert tech_resp.status_code == 200

        # Role 5: Supervisor inspects full resolution history
        sup_view = (await supervisor_client.get_report(report_id)).json()
        assert sup_view["status"] == "resolved"
        assert len(sup_view["history"]) == 4

        # Role 6: Super Admin audits metrics
        dash = (await admin_client.get_admin_dashboard()).json()
        assert dash["resolved_count"] == 1
        assert dash["resolved_percentage"] == 100.0
