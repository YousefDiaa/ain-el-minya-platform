"""Tier 1: Feature Coverage — F07 (Sequential Numbering) & F08 (Report Submission Flow).

Specifications:
- ORIGINAL_REQUEST.md R1, R2
- Master Spec §4.4, §8.3
"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.data_generators import (
    SEED_USERS,
    generate_submission_payload,
)
from e2e_tests.helpers.geo_fixtures import EL_MINYA_LANDMARKS


@pytest.mark.asyncio
class TestFeature07SequentialReportNumbering:
    """F07: Atomic Sequential Report Numbering (MNY-YYYY-NNNNN)."""

    async def test_first_report_receives_sequence_00001(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify the first report submitted in a fresh system is MNY-YYYY-00001."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="البلاغ الأول لتوثيق التسلسل الرقمي المعتمد",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        report_number = resp.json()["report_number"]
        current_year = datetime.now(timezone.utc).year
        assert report_number == f"MNY-{current_year}-00001"

    async def test_consecutive_reports_increment_atomically(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify back-to-back submissions increment sequence monotonically."""
        numbers = []
        for i in range(3):
            form_data, files = generate_submission_payload(
                user_id=SEED_USERS["citizen"]["id"],
                lat=28.1100 + (i * 0.005),  # ensure distinct locations (>100m)
                lng=30.7500 + (i * 0.005),
                description=f"تقرير متسلسل تجريبي رقم {i+1} للتحقق من الترقيم",
            )
            resp = await citizen_client.submit_report(form_data, files)
            assert resp.status_code == 201
            numbers.append(resp.json()["report_number"])

        current_year = datetime.now(timezone.utc).year
        assert numbers[0] == f"MNY-{current_year}-00001"
        assert numbers[1] == f"MNY-{current_year}-00002"
        assert numbers[2] == f"MNY-{current_year}-00003"

    async def test_report_number_format_matches_governorate_specification(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify format strictly adheres to 'MNY-YYYY-NNNNN' pattern."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="التحقق من نمط رقم البلاغ الرسمي المعتمد",
        )
        resp = await citizen_client.submit_report(form_data, files)
        num = resp.json()["report_number"]
        parts = num.split("-")
        assert len(parts) == 3
        assert parts[0] == "MNY"
        assert len(parts[1]) == 4 and parts[1].isdigit()
        assert len(parts[2]) == 5 and parts[2].isdigit()

    async def test_report_number_uniqueness(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify all generated report numbers are mutually exclusive."""
        nums = set()
        for i in range(4):
            form_data, files = generate_submission_payload(
                user_id=SEED_USERS["citizen"]["id"],
                lat=28.1100 + (i * 0.004),
                lng=30.7500,
                description=f"تقرير للتأكد من تفرد الأرقام رقم {i+1}",
            )
            resp = await citizen_client.submit_report(form_data, files)
            assert resp.status_code == 201
            num = resp.json()["report_number"]
            assert num not in nums
            nums.add(num)
        assert len(nums) == 4

    async def test_search_report_by_sequential_number(
        self, citizen_client: AinElMinyaClient, officer_client: AinElMinyaClient
    ):
        """Verify reports can be queried and retrieved by sequential report number."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ تجريبي للاختبار والبحث بالرقم المسلسل",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        target_num = submit_resp.json()["report_number"]

        search_resp = await officer_client.list_reports(search=target_num)
        assert search_resp.status_code == 200
        found = search_resp.json()
        assert len(found) == 1
        assert found[0]["report_number"] == target_num


@pytest.mark.asyncio
class TestFeature08ReportSubmissionFlow:
    """F08: Multipart Form Submission and Validation Flow."""

    async def test_complete_report_submission_persists_fields(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify submitted report retains all content, location, and metadata fields."""
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]
        desc = "تراكم كبير للقمامة بجوار سور مدرسة الثانوية بنات بالمنيا"
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="garbage",
            description=desc,
            lat=lat,
            lng=lng,
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 201
        data = resp.json()
        assert data["description"] == desc
        assert data["category"] == "garbage"
        assert data["lat"] == lat
        assert data["lng"] == lng
        assert data["status"] == "submitted"
        assert data["citizen_id"] == SEED_USERS["citizen"]["id"]

    async def test_short_description_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify descriptions shorter than 20 characters are rejected with 422."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="قمامة هنا",  # 9 chars (< 20)
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_invalid_category_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify submission with non-existent category key is rejected with 422."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            category="unsupported_category_name",
            description="وصف المشكلة يتجاوز الحد الأدنى من الحروف ولكن التصنيف غير صحيح",
        )
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_empty_photo_file_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify submission with zero-byte photo upload is rejected with 422."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="محاولة إرسال بلاغ بملف صورة فارغ تماماً بدون أي بيانات",
        )
        files["photo"] = ("empty.jpg", b"", "image/jpeg")
        resp = await citizen_client.submit_report(form_data, files)
        assert resp.status_code == 422

    async def test_submission_creates_status_history_entry(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify initial report submission logs the first entry in status history."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ للتحقق من تسجيل سجل الحالة الأولي في قاعدة البيانات",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        report_id = submit_resp.json()["id"]

        detail_resp = await citizen_client.get_report(report_id)
        assert detail_resp.status_code == 200
        history = detail_resp.json()["history"]
        assert len(history) >= 1
        assert history[0]["new_status"] == "submitted"

    async def test_citizen_can_view_own_submitted_report(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify citizen can retrieve their newly submitted report via report list."""
        form_data, files = generate_submission_payload(
            user_id=SEED_USERS["citizen"]["id"],
            description="بلاغ سيظهر في شاشة بلاغاتي الخاصة بالمواطن المسجل",
        )
        submit_resp = await citizen_client.submit_report(form_data, files)
        report_id = submit_resp.json()["id"]

        list_resp = await citizen_client.list_reports()
        assert list_resp.status_code == 200
        ids = [r["id"] for r in list_resp.json()]
        assert report_id in ids
