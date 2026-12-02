"""Tier 4: Real-World Scenario S09 — Mobile Anti-Fraud Watermark Tamper Defense.

Simulates adversarial attacks against civic reporting platform:
Rogue client attempts:
1. Fake coordinates outside El Minya.
2. Altering photo coordinates after watermark generation.
3. Submitting expired photo captured > 10 minutes ago.
4. Using an arbitrary forged HMAC signature.
System detects and rejects all fraudulent attempts.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)


@pytest.mark.asyncio
class TestScenario09TamperedPhotoFraudDefense:
    """S09: Multi-vector anti-fraud security defense."""

    async def test_scenario_09_anti_fraud_attack_vector_prevention(
        self, citizen_client: AinElMinyaClient
    ):
        # Attack Vector 1: Coordinate out-of-bounds spoofing (Cairo coordinates)
        f1, files1 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            lat=30.0444,
            lng=31.2357,  # Cairo
            description="محاولة إرسال صورة ملتقطة في القاهرة إلى منظومة المنيا",
        )
        r1 = await citizen_client.submit_report(f1, files1)
        assert r1.status_code == 422
        assert r1.json()["detail"]["code"] == "OUT_OF_BOUNDS"

        # Attack Vector 2: Metadata tampering (altering lat after signing)
        f2, files2 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            tamper_metadata=True,
            description="محاولة تزييف الإحداثيات داخل الحزمة بعد توقيع البصمة",
        )
        r2 = await citizen_client.submit_report(f2, files2)
        assert r2.status_code == 422
        assert r2.json()["detail"]["code"] == "INVALID_WATERMARK"

        # Attack Vector 3: Replay attack with expired photo (> 10 minutes old)
        fifteen_min_ago = (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat()
        f3, files3 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            captured_at=fifteen_min_ago,
            description="محاولة إعادة إرسال صورة قديمة ملتقطة منذ أكثر من ربع ساعة",
        )
        r3 = await citizen_client.submit_report(f3, files3)
        assert r3.status_code == 422
        assert r3.json()["detail"]["code"] == "INVALID_WATERMARK"

        # Attack Vector 4: Forged signature digest
        f4, files4 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            tamper_signature=True,
            description="محاولة استخدام توقيع عشوائي مصطنع للتحايل على السيرفر",
        )
        r4 = await citizen_client.submit_report(f4, files4)
        assert r4.status_code == 422
        assert r4.json()["detail"]["code"] == "INVALID_WATERMARK"

        # Attack Vector 5: Legitimate report immediately accepted after thwarted attacks
        f5, files5 = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ حقيقي موثق بالبصمة الرقمية والوقت الحي المعتمد",
        )
        r5 = await citizen_client.submit_report(f5, files5)
        assert r5.status_code == 201
        assert r5.json()["ai_verified"] is True
