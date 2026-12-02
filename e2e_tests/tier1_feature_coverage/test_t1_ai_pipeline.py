"""Tier 1: Feature Coverage — F14 (Gemini Vision AI Pipeline & Priority Scoring).

Specifications:
- ORIGINAL_REQUEST.md R3
- Master Spec §7.1, §7.2, §7.3
"""
from __future__ import annotations

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestFeature14GeminiAiPipeline:
    """F14: AI Image Classification, Confidence Scoring, and Priority Assignment."""

    async def test_ai_assigns_confidence_and_verification_flags(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify AI pipeline outputs confidence score and marks report ai_verified."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="lighting",
            description="عمود إنارة مكسور والأسلاك مكشوفة تماماً بجوار مدرسة بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert data["ai_verified"] is True
        assert data["ai_confidence"] > 0.8
        assert data["ai_category"] == "lighting"

    async def test_critical_flood_emergency_priority_assignment(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify water flood emergency is assigned 'critical' priority."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="water",
            description="غرق الشارع الرئيسي بسبب انفجار ماسورة ضخمة وتهديد المنازل بالانهيار",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert data["ai_priority"] == "critical"

    async def test_road_damage_default_priority_assignment(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify road damage incident receives 'medium' priority."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="حفرة عميقة في الأسفلت تتسبب في تلف إطارات السيارات",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert resp.json()["ai_priority"] == "medium"

    async def test_garbage_default_priority_assignment(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify standard garbage accumulation receives 'low' priority."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description="أكياس قمامة متفرقة على الرصيف أمام المحلات التجارية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        assert resp.json()["ai_priority"] == "low"

    async def test_suspicious_or_inappropriate_content_flags_human_review(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify potentially inappropriate content sets needs_human_review and pending_review status."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="other",
            description="صورة تتضمن محتوى غير لائق inappropriate ومرفوض للمراجعة البشرية",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert data["needs_human_review"] is True
        assert data["status"] == "pending_review"

    async def test_ai_generates_bilingual_descriptions(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify AI produces both Arabic and English problem summaries."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="road",
            description="تكسير شديد في طبقة الأسفلت بشارع سكة تله بالمنيا",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert "ai_description_ar" in data and len(data["ai_description_ar"]) > 0
        assert "ai_description_en" in data and len(data["ai_description_en"]) > 0
