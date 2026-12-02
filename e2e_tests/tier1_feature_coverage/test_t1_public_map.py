"""Tier 1: Feature Coverage — F12 (Public Clustered Map GeoJSON Feed & Privacy).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §8.2, §12.5
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import DISTRICT_CENTERS, EL_MINYA_LANDMARKS


@pytest.mark.asyncio
class TestFeature12PublicMapGeoJson:
    """F12: Public Map GeoJSON API and PII Sanitization."""

    async def test_returns_valid_geojson_feature_collection(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify endpoint returns standard RFC 7946 GeoJSON FeatureCollection."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ للتحقق من هيكل رد الجيوجيسون للخريطة العامة",
        )
        await citizen_client.submit_report(form_data, files)

        resp = await citizen_client.get_public_map()
        assert resp.status_code == 200
        data = resp.json()
        assert data["type"] == "FeatureCollection"
        assert isinstance(data["features"], list)
        assert len(data["features"]) >= 1

    async def test_feature_geometry_point_coordinates(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify geometry is a Point with [longitude, latitude] ordering."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat,
            lng=lng,
            description="التحقق من صحة ترتيب الإحداثيات خط الطول ثم خط العرض",
        )
        await citizen_client.submit_report(form_data, files)

        map_resp = await citizen_client.get_public_map()
        features = map_resp.json()["features"]
        feature = features[0]
        assert feature["geometry"]["type"] == "Point"
        coords = feature["geometry"]["coordinates"]
        assert len(coords) == 2
        assert coords[0] == lng  # Longitude first in GeoJSON standard
        assert coords[1] == lat  # Latitude second

    async def test_pii_sanitization_no_citizen_private_data(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify public map strictly strips citizen PII (Spec §12.5)."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ للتأكد من حجب البيانات الشخصية للمواطن تماماً",
        )
        await citizen_client.submit_report(form_data, files)

        map_resp = await citizen_client.get_public_map()
        for f in map_resp.json()["features"]:
            props = f["properties"]
            assert "citizen_id" not in props
            assert "citizen_name" not in props
            assert "phone" not in props
            assert "photo_metadata" not in props
            assert "photo_signature" not in props

    async def test_filter_map_by_category(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify filtering public map features by specific incident category."""
        # Submit garbage report
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            lat=28.1100,
            lng=30.7500,
            description="بلاغ نظافة قمامة لاختبار فلتر الخريطة التفاعلية بالمنيا",
        )
        await citizen_client.submit_report(f1, files1)

        # Submit lighting report
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            lat=28.1200,
            lng=30.7600,
            description="بلاغ إنارة كهرباء لاختبار فلتر الخريطة التفاعلية بالمنيا",
        )
        await citizen_client.submit_report(f2, files2)

        # Filter only lighting
        resp = await citizen_client.get_public_map(category="lighting")
        assert resp.status_code == 200
        for f in resp.json()["features"]:
            assert f["properties"]["category"] == "lighting"

    async def test_filter_map_by_status(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify filtering public map by report resolution status."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ لاختبار الفلترة بحالة البلاغ على الخريطة العامة",
        )
        report_id = (await citizen_client.submit_report(form_data, files)).json()["id"]
        await officer_client.update_status(report_id, new_status="routed")

        resp = await citizen_client.get_public_map(status="routed")
        assert resp.status_code == 200
        for f in resp.json()["features"]:
            assert f["properties"]["status"] == "routed"

    async def test_bounding_box_coordinate_filtering(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify spatial windowing by bounding box coordinates."""
        # El Minya City (lat ~28.11)
        lat_c, lng_c = DISTRICT_CENTERS["el_minya_city"]
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat_c,
            lng=lng_c,
            description="بلاغ يقع داخل النافذة الجغرافية المحددة للاختبار",
        )
        await citizen_client.submit_report(f1, files1)

        # Samalut (lat ~28.31)
        lat_s, lng_s = DISTRICT_CENTERS["samalut"]
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=lat_s,
            lng=lng_s,
            description="بلاغ يقع خارج النافذة الجغرافية المحددة للاختبار",
        )
        await citizen_client.submit_report(f2, files2)

        # Query only around El Minya City
        resp = await citizen_client.get_public_map(
            lat_min=28.00, lat_max=28.20, lng_min=30.60, lng_max=30.85
        )
        features = resp.json()["features"]
        assert len(features) == 1
        assert features[0]["geometry"]["coordinates"][1] == lat_c
