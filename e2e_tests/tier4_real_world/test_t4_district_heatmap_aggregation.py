"""Tier 4: Real-World Scenario S07 — City-Wide Incident Heatmap & Daily Analytics.

Simulates multi-district incident load across El Minya Governorate:
Incidents submitted across El Minya City, Mallawi, and Samalut;
system produces sanitized public GeoJSON map and calculates admin density heatmap.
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
class TestScenario07DistrictHeatmapAggregation:
    """S07: Governorate-wide spatial clustering and weighted heatmap aggregation."""

    async def test_scenario_07_district_heatmap_and_analytics_flow(
        self,
        citizen_client: AinElMinyaClient,
        officer_client: AinElMinyaClient,
        admin_client: AinElMinyaClient,
    ):
        districts = [
            ("el_minya_city", "garbage", "تراكم مخلفات في ميدان الساعة بمدينة المنيا"),
            ("mallawi", "road", "تلف أسفلتي عند مدخل مدينة ملوي بحري"),
            ("samalut", "lighting", "عطل إنارة في طريق سمالوط الغربي"),
            ("abu_qirqas", "water", "تسريب مياه في محيط مستشفى أبو قرقاص"),
        ]

        # 1. Submit reports across 4 distinct districts
        for d_key, category, desc in districts:
            lat, lng = DISTRICT_CENTERS[d_key]
            f, files = generate_submission_payload(
                user_id=SEED_USERS["citizen"]["id"],
                category=category,
                lat=lat,
                lng=lng,
                description=desc,
            )
            resp = await citizen_client.submit_report(f, files)
            assert resp.status_code == 201

        # 2. Query public map: verify all 4 points appear without PII
        pub_map = (await citizen_client.get_public_map()).json()
        assert len(pub_map["features"]) == 4
        for feat in pub_map["features"]:
            assert "citizen_id" not in feat["properties"]
            assert feat["geometry"]["type"] == "Point"

        # 3. Query admin weighted heatmap
        heatmap = (await officer_client.get_admin_heatmap()).json()
        points = heatmap["points"]
        assert len(points) == 4
        # Verify points have positive density weights
        for pt in points:
            assert pt["weight"] >= 1

        # 4. Super Admin triggers daily snapshot aggregation
        snap_resp = await admin_client.run_analytics_snapshot()
        assert snap_resp.status_code == 200
        data = snap_resp.json()
        assert data["snapshots_created"] >= 1
