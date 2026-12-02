"""Deterministic test data generators and role definitions for Ain El Minya E2E tests."""
from __future__ import annotations

import io
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from e2e_tests.helpers.geo_fixtures import DISTRICT_CENTERS, EL_MINYA_LANDMARKS
from e2e_tests.helpers.watermark_signer import (
    DEFAULT_WATERMARK_SECRET,
    build_watermark_metadata,
    sign_watermark_metadata,
)

WATERMARK_SECRET = DEFAULT_WATERMARK_SECRET

# Standard test users across all 6 roles
SEED_USERS: Dict[str, Dict[str, Any]] = {
    "citizen": {
        "id": "11111111-1111-4111-8111-111111111111",
        "phone": "+201012345671",
        "name_ar": "أحمد محمود - مواطن",
        "name_en": "Ahmed Mahmoud (Citizen)",
        "role": "citizen",
        "is_verified": True,
        "is_banned": False,
    },
    "citizen_neighbor": {
        "id": "11111111-1111-4111-8111-222222222222",
        "phone": "+201012345672",
        "name_ar": "محمود إبراهيم - مواطن مجاور",
        "name_en": "Mahmoud Ibrahim (Neighbor)",
        "role": "citizen",
        "is_verified": True,
        "is_banned": False,
    },
    "citizen_upvoter": {
        "id": "11111111-1111-4111-8111-333333333333",
        "phone": "+201012345673",
        "name_ar": "سارة علي - مواطنة مصوتة",
        "name_en": "Sara Ali (Upvoter)",
        "role": "citizen",
        "is_verified": True,
        "is_banned": False,
    },
    "field_tech": {
        "id": "22222222-2222-4222-8222-222222222222",
        "phone": "+201022345678",
        "name_ar": "مصطفى حسن - فني ميداني",
        "name_en": "Moustafa Hassan (Field Tech)",
        "role": "field_tech",
        "is_verified": True,
        "is_banned": False,
    },
    "authority_officer": {
        "id": "33333333-3333-4333-8333-333333333333",
        "phone": "+201032345678",
        "name_ar": "طارق المنياوي - مسؤول جهة",
        "name_en": "Tarek El-Minyawi (Authority Officer)",
        "role": "authority_officer",
        "is_verified": True,
        "is_banned": False,
    },
    "supervisor": {
        "id": "44444444-4444-4444-8444-444444444444",
        "phone": "+201042345678",
        "name_ar": "د. نادية كمال - مشرفة المحافظة",
        "name_en": "Dr. Nadia Kamal (Supervisor)",
        "role": "supervisor",
        "is_verified": True,
        "is_banned": False,
    },
    "moderator": {
        "id": "55555555-5555-4555-8555-555555555555",
        "phone": "+201052345678",
        "name_ar": "كريم عبد الرحمن - مشرف منصة",
        "name_en": "Karim Abdelrahman (Moderator)",
        "role": "moderator",
        "is_verified": True,
        "is_banned": False,
    },
    "super_admin": {
        "id": "66666666-6666-4666-8666-666666666666",
        "phone": "+201062345678",
        "name_ar": "المهندس عمر سامي - مدير النظام",
        "name_en": "Eng. Omar Samy (Super Admin)",
        "role": "super_admin",
        "is_verified": True,
        "is_banned": False,
    },
}

# Standard test categories matching DB seed data (Spec §4.9)
SEED_CATEGORIES = [
    {
        "key": "garbage",
        "label_ar": "تراكم القمامة",
        "label_en": "Garbage Accumulation",
        "icon": "🗑️",
        "sla_hours": 48,
        "priority": 1,
    },
    {
        "key": "road",
        "label_ar": "تلف الطرق",
        "label_en": "Road Damage",
        "icon": "🛣️",
        "sla_hours": 72,
        "priority": 2,
    },
    {
        "key": "lighting",
        "label_ar": "أعطال الإنارة",
        "label_en": "Lighting Failure",
        "icon": "💡",
        "sla_hours": 96,
        "priority": 3,
    },
    {
        "key": "water",
        "label_ar": "تسريبات المياه",
        "label_en": "Water Leak",
        "icon": "💧",
        "sla_hours": 24,
        "priority": 4,
    },
    {
        "key": "other",
        "label_ar": "مشكلة أخرى",
        "label_en": "Other Issue",
        "icon": "📋",
        "sla_hours": 72,
        "priority": 5,
    },
]

# Standard authorities for routing
SEED_AUTHORITIES = [
    {
        "id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
        "name_ar": "إدارة النظافة والتجميل - مدينة المنيا",
        "name_en": "Sanitation & Beautification Dept - El Minya City",
        "category": "garbage",
        "district": "el_minya_city",
        "contact_email": "sanitation.minya@gov.eg",
        "sla_hours": 48,
    },
    {
        "id": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",
        "name_ar": "هيئة الطرق والكباري - محافظة المنيا",
        "name_en": "Roads & Bridges Authority - El Minya",
        "category": "road",
        "district": "el_minya_city",
        "contact_email": "roads.minya@gov.eg",
        "sla_hours": 72,
    },
    {
        "id": "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
        "name_ar": "شبكة كهرباء المنيا - قطاع الإنارة",
        "name_en": "Minya Electricity Network - Lighting Sector",
        "category": "lighting",
        "district": "el_minya_city",
        "contact_email": "electricity.minya@gov.eg",
        "sla_hours": 96,
    },
    {
        "id": "dddddddd-dddd-4ddd-8ddd-dddddddddddd",
        "name_ar": "شركة مياه الشرب والصرف الصحي بالمنيا",
        "name_en": "Potable Water & Sanitation Co. - El Minya",
        "category": "water",
        "district": "el_minya_city",
        "contact_email": "water.minya@gov.eg",
        "sla_hours": 24,
    },
    {
        "id": "eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee",
        "name_ar": "غرفة العمليات المركزية - ديوان عام المحافظة",
        "name_en": "Central Operations Room - Governorate HQ",
        "category": "other",
        "district": "el_minya_city",
        "contact_email": "operations.minya@gov.eg",
        "sla_hours": 72,
    },
]


def generate_test_image_bytes(
    width: int = 100,
    height: int = 100,
    color: Tuple[int, int, int] = (64, 128, 200),
    fmt: str = "JPEG",
) -> bytes:
    """Generate minimal valid image bytes for photo upload testing."""
    image = Image.new("RGB", (width, height), color=color)
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    return buffer.getvalue()


def generate_submission_payload(
    user_id: Optional[str] = None,
    category: str = "garbage",
    description: str = "تراكم كميات كبيرة من القمامة في حي أرض سلطان أمام المدارس",
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    secret: str = DEFAULT_WATERMARK_SECRET,
    captured_at: Optional[str] = None,
    nonce: Optional[str] = None,
    tamper_signature: bool = False,
    tamper_metadata: bool = False,
    app_version: str = "1.0.0",
) -> Tuple[Dict[str, Any], Dict[str, Tuple[str, bytes, str]]]:
    """Generate complete multipart form payload for report submission.

    Returns:
        (form_data_dict, files_dict_for_httpx)
    """
    if user_id is None:
        user_id = SEED_USERS["citizen"]["id"]
    if lat is None or lng is None:
        lat, lng = EL_MINYA_LANDMARKS["ard_sultan"]

    metadata = build_watermark_metadata(
        user_id=user_id,
        lat=lat,
        lng=lng,
        nonce=nonce,
        captured_at=captured_at,
        app_version=app_version,
    )

    signature = sign_watermark_metadata(metadata, secret)

    if tamper_signature:
        # Invert or alter last character of hex signature
        signature = signature[:-1] + ("0" if signature[-1] != "0" else "1")

    if tamper_metadata:
        # Change coordinate inside metadata so signature no longer matches
        metadata["lat"] = f"{float(lat) + 0.05:.6f}"

    form_data = {
        "description": description,
        "category": category,
        "lat": str(lat),
        "lng": str(lng),
        "photo_metadata": json.dumps(metadata),
        "photo_signature": signature,
    }

    photo_bytes = generate_test_image_bytes(120, 90, color=(180, 70, 50))
    files = {
        "photo": ("watermarked_report.jpg", photo_bytes, "image/jpeg"),
    }

    return form_data, files
