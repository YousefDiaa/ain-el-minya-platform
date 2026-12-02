"""Tier 4: Real-World Scenario S04 — Duplicate Neighborhood Reports & Upvotes.

Simulates community reporting: Two neighbors submit photos 40 meters apart
for the same road pothole; the 2nd is detected as a duplicate and linked;
a 3rd neighbor confirms the incident via upvote, updating public map clustering.
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import (
    EL_MINYA_LANDMARKS,
    offset_coordinate_meters,
)


@pytest.mark.asyncio
class TestScenario04DuplicateCitizenReports:
    """S04: Duplicate neighborhood reporting and upvote aggregation."""

    async def test_scenario_04_duplicate_and_upvoting_lifecycle(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        lat1, lng1 = EL_MINYA_LANDMARKS["taha_hussein_st"]
        lat2, lng2 = offset_coordinate_meters(lat1, lng1, distance_meters=40.0, bearing_degrees=90)

        # 1. Neighbor A submits report for deep pothole
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            lat=lat1,
            lng=lng1,
            description="حفرة هبوط أسفلتي عميقة في منتصف شارع طه حسين تعيق حركة المرور",
        )
        orig_resp = await citizen_client.submit_report(f1, files1)
        assert orig_resp.status_code == 201
        orig_id = orig_resp.json()["id"]

        # 2. Neighbor B (living on the same block, 40m away) submits report for same problem
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="road",
            lat=lat2,
            lng=lng2,
            description="تكسير شديد في الأسفلت بنفس الشارع تسبب في كسر ميزان سيارة",
        )
        dup_resp = await neighbor_client.submit_report(f2, files2)
        assert dup_resp.status_code == 201
        dup_data = dup_resp.json()

        # Duplicate auto-detection links back to original
        assert dup_data["duplicate_of"] == orig_id
        assert dup_data["status"] == "duplicate"

        # 3. Neighbor C sees the incident on the public map and upvotes it
        vote_resp = await upvoter_client.upvote_report(orig_id)
        assert vote_resp.status_code == 200
        assert vote_resp.json()["upvote_count"] == 1

        # 4. Verify public map exposes the incident with updated weight and vote count
        map_resp = await citizen_client.get_public_map(category="road")
        features = map_resp.json()["features"]
        matching = [f for f in features if f["properties"]["id"] == orig_id]
        assert len(matching) == 1
        assert matching[0]["properties"]["upvote_count"] == 1
