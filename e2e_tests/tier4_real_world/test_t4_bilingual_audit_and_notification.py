"""Tier 4: Real-World Scenario S10 — Bilingual Public Transparency & Audit Lifecycle.

Simulates complete bilingual civic transparency:
Arabic-language submission tracked through public portal in both Arabic and English,
full notification history with bilingual text, and historical audit transparency.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestScenario10BilingualAuditAndNotification:
    """S10: Bilingual transparency, notification center, and complete audit trail."""

    async def test_scenario_10_bilingual_transparency_and_audit_journey(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        field_tech_client: AinElMinyaClient,
    ):
        # 1. Citizen submits Arabic description
        arabic_desc = "تلف شديد في بلاط الرصيف أمام موقف سيارات الأقاليم بمدينة المنيا"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description=arabic_desc,
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        assert submit_resp.status_code == 201
        report = submit_resp.json()
        report_id = report["id"]

        # Verify AI generates bilingual descriptions
        assert "ai_description_ar" in report and len(report["ai_description_ar"]) > 0
        assert "ai_description_en" in report and len(report["ai_description_en"]) > 0

        # 2. Officer advances status to routed
        await officer_client.update_status(report_id, new_status="routed", note="تحويل لهيئة الطرق")
        await officer_client.update_status(report_id, new_status="in_progress", note="بدء الصيانة")
        await field_tech_client.update_status(
            report_id,
            new_status="resolved",
            note="تم تبليط الرصيف بالكامل وتسليم الموقع",
        )

        # 3. Verify citizen notifications provide both Arabic and English
        notifs = (await citizen_client.get_notifications()).json()
        assert len(notifs) >= 2  # confirmation + status_update
        for n in notifs:
            assert n["title_ar"] is not None and len(n["title_ar"]) > 0
            assert n["title_en"] is not None and len(n["title_en"]) > 0
            assert n["body_ar"] is not None and len(n["body_ar"]) > 0
            assert n["body_en"] is not None and len(n["body_en"]) > 0

        # 4. Verify public map reflects incident with category label and status
        public_map = (await citizen_client.get_public_map()).json()
        matching = [f for f in public_map["features"] if f["properties"]["id"] == report_id]
        assert len(matching) == 1
        props = matching[0]["properties"]
        assert props["status"] == "resolved"
        assert props["category"] == "road"

        # 5. Verify status history audit records are complete
        detail = (await citizen_client.get_report(report_id)).json()
        history = detail["history"]
        assert len(history) == 4
        assert [h["new_status"] for h in history] == ["submitted", "routed", "in_progress", "resolved"]
