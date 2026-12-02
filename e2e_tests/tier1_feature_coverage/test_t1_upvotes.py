"""Tier 1: Feature Coverage — F11 (Citizen Upvoting & Composite PK Duplicate Prevention).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §4.6
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature11CitizenUpvoting:
    """F11: Citizen Upvoting Mechanism and Composite PK Double-Vote Prevention."""

    async def test_citizen_upvote_increments_count(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify citizen can upvote another citizen's report and increment upvote_count to 1."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="مشكلة عمومية في الحي تحتاج إلى تأكيد ودعم المواطنين",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        vote_resp = await neighbor_client.upvote_report(report_id)
        assert vote_resp.status_code == 200
        assert vote_resp.json()["upvote_count"] == 1

    async def test_multiple_citizens_can_upvote_same_report(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        """Verify multiple distinct citizens can increment the upvote counter."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="كسر ماسورة مياه كبرى يؤثر على كامل المربع السكني",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await neighbor_client.upvote_report(report_id)
        vote2_resp = await upvoter_client.upvote_report(report_id)
        assert vote2_resp.status_code == 200
        assert vote2_resp.json()["upvote_count"] == 2

    async def test_duplicate_upvote_by_same_citizen_returns_409(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify composite PK (report_id, citizen_id) prevents double upvoting (409 Conflict)."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محاولة التصويت مرتين من نفس المواطن على نفس البلاغ",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        # First vote succeeds
        v1 = await neighbor_client.upvote_report(report_id)
        assert v1.status_code == 200

        # Second vote by same user fails
        v2 = await neighbor_client.upvote_report(report_id)
        assert v2.status_code == 409
        assert "already upvoted" in v2.json()["detail"]

    async def test_upvoting_non_existent_report_returns_404(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify upvoting non-existent report identifier returns 404 Not Found."""
        resp = await citizen_client.upvote_report("00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404

    async def test_upvote_count_persists_in_report_detail(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify upvote count is reflected when querying single report detail."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="التحقق من ظهور عدد التأييدات في صفحة تفاصيل البلاغ",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await neighbor_client.upvote_report(report_id)
        detail = (await citizen_client.get_report(report_id)).json()
        assert detail["upvote_count"] == 1

    async def test_upvote_count_persists_in_public_map(
        self, citizen_client: AinElMinyaClient, neighbor_client: AinElMinyaClient
    ):
        """Verify upvote count is exposed in public GeoJSON properties."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="التحقق من ظهور عدد التأييدات على الخريطة التفاعلية العامة",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]

        await neighbor_client.upvote_report(report_id)
        map_resp = await citizen_client.get_public_map()
        features = map_resp.json()["features"]
        matching = [f for f in features if f["properties"]["id"] == report_id]
        assert len(matching) == 1
        assert matching[0]["properties"]["upvote_count"] == 1
