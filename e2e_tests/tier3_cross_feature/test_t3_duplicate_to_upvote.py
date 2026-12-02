"""Tier 3: Cross-Feature Combinations — Duplicate Detection to Neighborhood Upvoting.

Connects duplicate detection within 100m radius, citizen upvoting,
status history links, and public map visualization.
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
class TestTier3DuplicateToUpvote:
    """Duplicate identification, neighborhood confirmation, and public map reflection."""

    async def test_duplicate_detection_links_reports_and_enables_neighborhood_upvoting(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        """Cross-Feature: Report 1 submitted -> Neighbor submits duplicate -> 3rd citizen upvotes original."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        lat2, lng2 = offset_coordinate_meters(lat, lng, 45.0, bearing_degrees=90)

        # 1. Citizen A submits original
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            lat=lat,
            lng=lng,
            description="تراكم كبير للقمامة في مدخل شارع أرض سلطان بالمنيا",
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # 2. Citizen B submits nearby (45m away, same category)
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="garbage",
            lat=lat2,
            lng=lng2,
            description="تراكم لنفس القمامة على بعد 45 متراً في نفس المربع السكني",
        )
        dup = (await neighbor_client.submit_report(f2, files2)).json()
        assert dup["duplicate_of"] == orig_id
        assert dup["status"] == "duplicate"

        # 3. Citizen C upvotes original report to confirm community impact
        vote_resp = await upvoter_client.upvote_report(orig_id)
        assert vote_resp.status_code == 200
        assert vote_resp.json()["upvote_count"] == 1

        # 4. Check original report detail view has updated upvote count
        detail = (await citizen_client.get_report(orig_id)).json()
        assert detail["upvote_count"] == 1

    async def test_map_geojson_clusters_upvoted_reports(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        """Cross-Feature: Public map properties accurately provide upvote counts for clustering."""
        lat, lng = EL_MINYA_LANDMARKS["taha_hussein_st"]

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            lat=lat,
            lng=lng,
            description="هبوط أرضي خطير في شارع طه حسين يؤثر على الحركة",
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # 2 neighbors upvote
        await neighbor_client.upvote_report(orig_id)
        await upvoter_client.upvote_report(orig_id)

        # Public map query
        map_resp = await citizen_client.get_public_map(category="road")
        features = map_resp.json()["features"]
        matching = [f for f in features if f["properties"]["id"] == orig_id]
        assert len(matching) == 1
        assert matching[0]["properties"]["upvote_count"] == 2

    async def test_submitting_duplicate_allows_citizen_to_upvote_original(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
    ):
        """Cross-Feature: Citizen whose submission was marked duplicate can also upvote original."""
        lat, lng = EL_MINYA_LANDMARKS["corniche_el_nil"]

        # Citizen A submits
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            lat=lat,
            lng=lng,
            description="أعمدة إنارة مطفأة على كورنيش النيل بالمنيا",
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # Citizen B submits duplicate
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            category="lighting",
            lat=lat,
            lng=lng,
            description="نفس أعمدة الإنارة المطفأة على الكورنيش",
        )
        await neighbor_client.submit_report(f2, files2)

        # Citizen B upvotes original to reinforce importance
        vote_resp = await neighbor_client.upvote_report(orig_id)
        assert vote_resp.status_code == 200
        assert vote_resp.json()["upvote_count"] == 1

    async def test_upvotes_do_not_transfer_from_original_to_duplicate(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
        upvoter_client: AinElMinyaClient,
    ):
        """Data Isolation: Upvotes on original report do not artificially inflate duplicate report."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]

        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="البلاغ الرئيسي المعتمد للحي",
        )
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen_neighbor"]["id"],
            lat=lat,
            lng=lng,
            description="البلاغ التكراري المرتبط",
        )
        dup_id = (await neighbor_client.submit_report(f2, files2)).json()["id"]

        # Upvote original
        await upvoter_client.upvote_report(orig_id)

        # Verify duplicate report upvote_count remains 0
        dup_detail = (await neighbor_client.get_report(dup_id)).json()
        assert dup_detail["upvote_count"] == 0

    async def test_double_upvote_on_linked_duplicate_prevented(
        self,
        citizen_client: AinElMinyaClient,
        neighbor_client: AinElMinyaClient,
    ):
        """Idempotency: Same citizen cannot vote twice on original even if they submitted duplicate."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]

        f1, files1 = generate_submission_payload(user_id=SEED_USERS["citizen"]["id"], lat=lat, lng=lng)
        orig_id = (await citizen_client.submit_report(f1, files1)).json()["id"]

        # First vote
        await neighbor_client.upvote_report(orig_id)

        # Second vote attempt -> 409 Conflict
        v2_resp = await neighbor_client.upvote_report(orig_id)
        assert v2_resp.status_code == 409
