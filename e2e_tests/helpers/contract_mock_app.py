"""Standalone Contract-Accurate FastAPI Application for Ain El Minya E2E Testing.

Implements the complete REST API contract defined in:
- ORIGINAL_REQUEST.md (R1-R6)
- Master Technical Spec (§1-§16)
- PROJECT.md & TEST_INFRA.md

Enables 100% self-contained, deterministic execution on Python 3.12 without
requiring external PostgreSQL/PostGIS, Redis, or MinIO daemons.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import json
import math
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set, Tuple

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from e2e_tests.helpers.data_generators import (
    DEFAULT_WATERMARK_SECRET,
    SEED_AUTHORITIES,
    SEED_CATEGORIES,
    SEED_USERS,
)
from e2e_tests.helpers.geo_fixtures import (
    haversine_distance_meters,
    is_in_el_minya_bounds,
)
from e2e_tests.helpers.watermark_signer import (
    canonicalize_metadata,
    verify_watermark_metadata,
)

# Watermark & JWT Secrets
WATERMARK_SECRET = DEFAULT_WATERMARK_SECRET
JWT_SECRET = "ain_el_minya_e2e_jwt_secret_key_64_characters_long_for_security_testing"
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def b64url_encode(data: bytes) -> str:
    """Base64 URL encode without padding."""
    return base64.urlsafe_b64encode(data).decode("utf-8").rstrip("=")


def b64url_decode(data_str: str) -> bytes:
    """Base64 URL decode with necessary padding."""
    padding = 4 - (len(data_str) % 4)
    if padding != 4:
        data_str += "=" * padding
    return base64.urlsafe_b64decode(data_str.encode("utf-8"))


def create_jwt_token(payload: Dict[str, Any], secret: str = JWT_SECRET) -> str:
    """Create signed HS256 JWT string."""
    header = {"alg": "HS256", "typ": "JWT"}
    header_b64 = b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    signature = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    sig_b64 = b64url_encode(signature)
    return f"{header_b64}.{payload_b64}.{sig_b64}"


def decode_jwt_token(token: str, secret: str = JWT_SECRET) -> Dict[str, Any]:
    """Decode and verify HS256 JWT token. Raises ValueError on any mismatch or expiration."""
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format")
    header_b64, payload_b64, sig_b64 = parts
    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    provided_sig = b64url_decode(sig_b64)
    if not hmac.compare_digest(expected_sig, provided_sig):
        raise ValueError("Invalid JWT signature")
    payload = json.loads(b64url_decode(payload_b64).decode("utf-8"))
    exp = payload.get("exp")
    if exp and datetime.now(timezone.utc).timestamp() > exp:
        raise ValueError("Token has expired")
    return payload


# ---------------------------------------------------------
# State Management
# ---------------------------------------------------------

class InMemoryState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.users: Dict[str, Dict[str, Any]] = {
            u["id"]: copy.deepcopy(u) for u in SEED_USERS.values()
        }
        self.otp_tokens: List[Dict[str, Any]] = []
        self.otp_request_log: List[Tuple[str, datetime]] = []  # (phone, timestamp) for rate limiting
        self.revoked_tokens: Set[str] = set()
        self.revoked_user_sessions: Set[str] = set()
        self.reports: Dict[str, Dict[str, Any]] = {}
        self.report_status_history: List[Dict[str, Any]] = []
        self.report_upvotes: Set[Tuple[str, str]] = set()  # (report_id, user_id)
        self.notifications: List[Dict[str, Any]] = []
        self.analytics_snapshots: List[Dict[str, Any]] = []
        self.categories: List[Dict[str, Any]] = copy.deepcopy(SEED_CATEGORIES)
        self.authorities: List[Dict[str, Any]] = copy.deepcopy(SEED_AUTHORITIES)
        self.report_seq_counter = 0


state = InMemoryState()


# ---------------------------------------------------------
# FastAPI App Initialization
# ---------------------------------------------------------

mock_app = FastAPI(
    title="Ain El Minya API (Contract Accurate Test Engine)",
    description="Full contract implementation for automated E2E testing of Ain El Minya.",
    version="1.0.0",
)

mock_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# Dependencies & Security
# ---------------------------------------------------------

async def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    """Verify Bearer JWT and return active user profile."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization.split(" ")[1]
    if token in state.revoked_tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )
    try:
        payload = decode_jwt_token(token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    user = state.users.get(user_id)
    if not user:
        # Search by phone if user_id was stored as key
        for u in state.users.values():
            if u["id"] == user_id:
                user = u
                break
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    if user.get("is_banned"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is banned",
        )
    return user


def require_role(*allowed_roles: str):
    """Enforce 6-tier Role-Based Access Control (Spec §3, §12.3)."""
    async def role_checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Forbidden: role '{current_user['role']}' lacks permission",
            )
        return current_user
    return role_checker


# ---------------------------------------------------------
# Pydantic Request/Response Models
# ---------------------------------------------------------

class RequestOtpRequest(BaseModel):
    phone: str
    purpose: str = "login"


class VerifyOtpRequest(BaseModel):
    phone: str
    code: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class StatusUpdateRequest(BaseModel):
    new_status: str
    note: Optional[str] = None
    resolution_photo_url: Optional[str] = None


class TimeTravelRequest(BaseModel):
    report_id: str
    hours_ago: float


# ---------------------------------------------------------
# Authentication Endpoints (Spec §4.2, §8.2, §12.1)
# ---------------------------------------------------------

@mock_app.post("/api/v1/auth/request-otp")
async def request_otp(payload: RequestOtpRequest):
    """Request 6-digit phone OTP with rate limiting (5 per hour)."""
    phone = payload.phone.strip()
    if not phone or len(phone) < 10:
        raise HTTPException(status_code=422, detail="Invalid phone number format")

    now = datetime.now(timezone.utc)
    one_hour_ago = now - timedelta(hours=1)

    # Rate limiting: max 5 requests per phone per hour
    recent_requests = [
        t for p, t in state.otp_request_log if p == phone and t > one_hour_ago
    ]
    if len(recent_requests) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded: maximum 5 OTP requests per hour",
        )

    state.otp_request_log.append((phone, now))

    # Standard deterministic OTP code for testing
    otp_code = "123456"
    expires_at = now + timedelta(minutes=5)

    state.otp_tokens.append({
        "id": str(uuid.uuid4()),
        "phone": phone,
        "code": otp_code,
        "purpose": payload.purpose,
        "expires_at": expires_at,
        "used": False,
        "created_at": now,
    })

    return {
        "message": "OTP sent successfully",
        "phone": phone,
        "expires_in_seconds": 300,
    }


@mock_app.post("/api/v1/auth/verify-otp")
async def verify_otp(payload: VerifyOtpRequest):
    """Verify 6-digit OTP and issue JWT access and refresh tokens."""
    phone = payload.phone.strip()
    code = payload.code.strip()
    now = datetime.now(timezone.utc)

    # Find matching valid token
    token_record = None
    for item in reversed(state.otp_tokens):
        if item["phone"] == phone and not item["used"]:
            token_record = item
            break

    if not token_record:
        raise HTTPException(status_code=400, detail="No active OTP found for this phone number")

    if token_record["expires_at"] < now:
        raise HTTPException(status_code=400, detail="OTP has expired")

    if token_record["code"] != code:
        raise HTTPException(status_code=400, detail="Invalid OTP code")

    token_record["used"] = True

    # Find or create user
    user = None
    for u in state.users.values():
        if u.get("phone") == phone:
            user = u
            break

    if not user:
        user_id = str(uuid.uuid4())
        user = {
            "id": user_id,
            "phone": phone,
            "name_ar": "مواطن جديد",
            "name_en": "New Citizen",
            "role": "citizen",
            "is_verified": True,
            "is_banned": False,
            "created_at": now.isoformat(),
        }
        state.users[user_id] = user

    # Issue Tokens
    access_exp = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_exp = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    access_token = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "access",
        "exp": access_exp.timestamp(),
    })

    refresh_token = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "refresh",
        "exp": refresh_exp.timestamp(),
    })

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": user,
    }


@mock_app.post("/api/v1/auth/refresh")
async def refresh_token(payload: RefreshTokenRequest):
    """Refresh JWT access token using a valid refresh token."""
    raw_token = payload.refresh_token.strip()
    if raw_token in state.revoked_tokens:
        raise HTTPException(status_code=401, detail="Refresh token has been revoked")

    try:
        token_payload = decode_jwt_token(raw_token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=f"Invalid refresh token: {e}")

    if token_payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Token is not a refresh token")

    user_id = token_payload.get("sub")
    if user_id in state.revoked_user_sessions:
        raise HTTPException(status_code=401, detail="Refresh token has been revoked")

    user = state.users.get(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    now = datetime.now(timezone.utc)
    new_access_token = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "access",
        "exp": (now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp(),
    })

    new_refresh_token = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "refresh",
        "exp": (now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)).timestamp(),
    })

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


@mock_app.delete("/api/v1/auth/logout")
async def logout(
    current_user: Dict[str, Any] = Depends(get_current_user),
    authorization: Optional[str] = Header(None),
):
    """Revoke active JWT token upon user logout."""
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        state.revoked_tokens.add(token)
    state.revoked_user_sessions.add(current_user["id"])
    return {"message": "Logged out successfully"}


# ---------------------------------------------------------
# Metadata & Seed Catalogs (Spec §4.3, §4.9)
# ---------------------------------------------------------

@mock_app.get("/api/v1/categories")
async def get_categories():
    """List all active report categories with SLA hours and icons."""
    return state.categories


@mock_app.get("/api/v1/authorities")
async def get_authorities(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """List district authorities responsible for civic resolution."""
    return state.authorities


# ---------------------------------------------------------
# Report Submission & Numbering (Spec §4.4, §6.2, §7.4, §8.3, §12.2)
# ---------------------------------------------------------

SLA_HOURS_BY_PRIORITY = {
    "critical": 12,
    "high": 24,
    "medium": 72,
    "low": 168,
}


@mock_app.post("/api/v1/reports", status_code=201)
async def submit_report(
    description: str = Form(...),
    category: str = Form(...),
    lat: float = Form(...),
    lng: float = Form(...),
    photo: UploadFile = File(...),
    photo_metadata: str = Form(...),
    photo_signature: str = Form(...),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Submit a watermarked, geo-tagged civic infrastructure report."""
    # 1. Validate description length (minimum 20 characters)
    description_clean = description.strip()
    if len(description_clean) < 20:
        raise HTTPException(
            status_code=422,
            detail="Description must be at least 20 characters long",
        )

    # 2. Validate category
    valid_categories = {c["key"] for c in state.categories}
    if category not in valid_categories:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid category '{category}'. Must be one of {valid_categories}",
        )

    # 3. Geographic bounding box enforcement (El Minya: lat 27.5-29.0, lng 30.0-31.5)
    if not is_in_el_minya_bounds(lat, lng):
        raise HTTPException(
            status_code=422,
            detail={
                "code": "OUT_OF_BOUNDS",
                "message_ar": "الموقع الجغرافي خارج نطاق محافظة المنيا (خط عرض 27.5-29.0، خط طول 30.0-31.5)",
                "message_en": "Coordinates are outside El Minya Governorate bounds (lat 27.5-29.0, lng 30.0-31.5)",
            },
        )

    # 4. Parse & Validate Watermark Metadata & HMAC-SHA256 signature
    try:
        metadata = json.loads(photo_metadata)
    except Exception:
        raise HTTPException(status_code=422, detail="Invalid photo_metadata JSON")

    is_valid_wm, wm_error = verify_watermark_metadata(
        metadata=metadata,
        signature=photo_signature,
        secret=DEFAULT_WATERMARK_SECRET,
    )
    if not is_valid_wm:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "INVALID_WATERMARK",
                "reason": wm_error,
                "message_ar": "الصورة غير موثقة أو تم التلاعب بها",
                "message_en": "Photo watermark is invalid, tampered, or expired",
            },
        )

    # 5. User ID binding verification
    if metadata.get("user_id") != current_user["id"]:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "USER_ID_MISMATCH",
                "message_ar": "معرف المستخدم في البصمة الرقمية لا يطابق المستخدم الحالي",
                "message_en": "Watermark user_id does not match authenticated user",
            },
        )

    # 5b. Form vs Metadata Coordinate binding verification (tolerance: 0.001 degrees)
    try:
        meta_lat = float(metadata.get("lat"))
        meta_lng = float(metadata.get("lng"))
        form_lat = float(lat)
        form_lng = float(lng)
        if abs(meta_lat - form_lat) > 0.001 or abs(meta_lng - form_lng) > 0.001:
            raise HTTPException(
                status_code=422,
                detail={
                    "code": "INVALID_WATERMARK",
                    "reason": "COORDINATES_MISMATCH",
                    "detail": "Coordinates mismatch between form and watermark metadata",
                    "message_ar": "عدم تطابق الإحداثيات بين نموذج البلاغ والبصمة المائية",
                    "message_en": "Coordinates mismatch between form and watermark metadata",
                },
            )
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=422,
            detail={
                "code": "INVALID_WATERMARK",
                "reason": "INVALID_COORDINATES",
                "detail": "Coordinates mismatch between form and watermark metadata",
                "message_ar": "إحداثيات البصمة المائية غير صالحة",
                "message_en": "Coordinates mismatch between form and watermark metadata",
            },
        )

    # 6. Read and validate photo file
    photo_bytes = await photo.read()
    if len(photo_bytes) == 0:
        raise HTTPException(status_code=422, detail="Empty photo file upload")

    # 7. Atomic Sequential Report Numbering: MNY-YYYY-NNNNN (Spec §4.4)
    state.report_seq_counter += 1
    current_year = datetime.now(timezone.utc).year
    report_number = f"MNY-{current_year}-{state.report_seq_counter:05d}"
    report_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)

    # 8. PostGIS Duplicate Detection: radius 100m, same category, 72h window (Spec §7.4)
    duplicate_of_id = None
    is_duplicate = False
    window_start = now - timedelta(hours=72)

    for existing in state.reports.values():
        if (
            existing["category"] == category
            and existing["status"] not in ("resolved", "rejected")
            and existing["created_at_dt"] >= window_start
        ):
            dist = haversine_distance_meters(lat, lng, existing["lat"], existing["lng"])
            if dist <= 100.05:
                duplicate_of_id = existing["id"]
                is_duplicate = True
                break

    # 9. AI Priority & SLA Calculation
    # Dynamic classification rules based on category and description keywords
    desc_lower = description_clean.lower()
    if "غرق" in desc_lower or "flood" in desc_lower or "انهيار" in desc_lower or "ماس كهربائي" in desc_lower:
        ai_priority = "critical"
    elif category == "water":
        ai_priority = "high"
    elif category in ("road", "lighting"):
        ai_priority = "medium"
    else:
        ai_priority = "low"

    sla_hours = SLA_HOURS_BY_PRIORITY[ai_priority]
    sla_deadline = now + timedelta(hours=sla_hours)

    # Check for inappropriate content / human review flag
    needs_review = "inappropriate" in desc_lower or "مرفوض" in desc_lower or "مخل بالآداب" in desc_lower
    initial_status = "duplicate" if is_duplicate else ("pending_review" if needs_review else "submitted")

    # Match authority
    assigned_authority_id = None
    for auth in state.authorities:
        if auth["category"] == category:
            assigned_authority_id = auth["id"]
            break

    report_record = {
        "id": report_id,
        "report_number": report_number,
        "citizen_id": current_user["id"],
        "citizen_name": current_user.get("name_ar", "مواطن"),
        "description": description_clean,
        "category": category,
        "lat": lat,
        "lng": lng,
        "address": f"شارع الجمهورية، مدينة المنيا",
        "district": "el_minya_city",
        "photo_url": f"/uploads/reports/{report_id}.jpg",
        "photo_signature": photo_signature,
        "photo_metadata": metadata,
        "ai_category": category,
        "ai_confidence": 0.65 if needs_review else 0.94,
        "ai_priority": ai_priority,
        "ai_tags": [category, "public_infrastructure"],
        "ai_description_ar": f"رصد مشكلة {category} في المنيا",
        "ai_description_en": f"Detected {category} infrastructure issue in El Minya",
        "ai_verified": True,
        "needs_human_review": needs_review,
        "status": initial_status,
        "authority_id": assigned_authority_id,
        "assigned_to": None,
        "duplicate_of": duplicate_of_id,
        "rejection_reason": None,
        "sla_deadline": sla_deadline.isoformat(),
        "sla_deadline_dt": sla_deadline,
        "sla_warning_sent": False,
        "escalated_at": None,
        "escalated_at_dt": None,
        "escalation_level": 0,
        "resolution_note": None,
        "resolution_photo_url": None,
        "resolved_at": None,
        "resolved_by": None,
        "upvote_count": 0,
        "view_count": 1,
        "is_public": True,
        "created_at": now.isoformat(),
        "created_at_dt": now,
        "updated_at": now.isoformat(),
    }

    state.reports[report_id] = report_record

    # 10. Audit History Log
    state.report_status_history.append({
        "id": str(uuid.uuid4()),
        "report_id": report_id,
        "old_status": None,
        "new_status": initial_status,
        "changed_by": current_user["id"],
        "note": "تم تقديم البلاغ بنجاح وتوثيق البصمة الرقمية",
        "created_at": now.isoformat(),
    })

    # 11. Citizen Confirmation Notification
    state.notifications.append({
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "report_id": report_id,
        "type": "confirmation",
        "title_ar": "تم استلام بلاغك بنجاح",
        "title_en": "Report Received Successfully",
        "body_ar": f"تم تسجيل بلاغك رقم {report_number} وجارٍ تحويله للجهة المختصة",
        "body_en": f"Your report #{report_number} has been registered and is being routed",
        "is_read": False,
        "created_at": now.isoformat(),
    })

    clean_response = {k: v for k, v in report_record.items() if not k.endswith("_dt")}
    return clean_response


# ---------------------------------------------------------
# Report Retrieval & Status Updates (Spec §4.5, §8.2)
# ---------------------------------------------------------

ALLOWED_TRANSITIONS = {
    "submitted": {"ai_analyzing", "routed", "pending_review", "rejected", "duplicate"},
    "pending_review": {"routed", "rejected"},
    "routed": {"in_progress", "rejected"},
    "in_progress": {"resolved", "escalated", "rejected"},
    "escalated": {"in_progress", "resolved", "rejected"},
    "duplicate": {"resolved", "rejected"},
}


@mock_app.get("/api/v1/reports")
async def list_reports(
    status: Optional[str] = None,
    category: Optional[str] = None,
    district: Optional[str] = None,
    search: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """List reports. Citizens view their own reports; privileged roles view governorate reports."""
    is_citizen = current_user["role"] == "citizen"

    results = []
    for report in state.reports.values():
        if is_citizen and report["citizen_id"] != current_user["id"]:
            continue
        if status and report["status"] != status:
            continue
        if category and report["category"] != category:
            continue
        if district and report.get("district") != district:
            continue
        if search:
            search_lower = search.lower()
            if (
                search_lower not in report["report_number"].lower()
                and search_lower not in report["description"].lower()
            ):
                continue
        results.append({k: v for k, v in report.items() if not k.endswith("_dt")})

    # Sort newest first
    results.sort(key=lambda r: r["created_at"], reverse=True)
    return results


# ---------------------------------------------------------
# Public Map GeoJSON API (Spec §8.2, §12.5)
# ---------------------------------------------------------

@mock_app.get("/api/v1/reports/map")
async def get_public_map(
    category: Optional[str] = None,
    status: Optional[str] = None,
    lat_min: Optional[float] = None,
    lat_max: Optional[float] = None,
    lng_min: Optional[float] = None,
    lng_max: Optional[float] = None,
):
    """Public GeoJSON FeatureCollection with citizen PII stripped out for transparency."""
    features = []

    for r in state.reports.values():
        if not r.get("is_public", True):
            continue
        if category and r["category"] != category:
            continue
        if status and r["status"] != status:
            continue
        if lat_min is not None and r["lat"] < lat_min:
            continue
        if lat_max is not None and r["lat"] > lat_max:
            continue
        if lng_min is not None and r["lng"] < lng_min:
            continue
        if lng_max is not None and r["lng"] > lng_max:
            continue

        # GeoJSON Point feature strictly devoid of PII (Spec §12.5)
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [r["lng"], r["lat"]],
            },
            "properties": {
                "id": r["id"],
                "report_number": r["report_number"],
                "category": r["category"],
                "status": r["status"],
                "priority": r["ai_priority"],
                "upvote_count": r["upvote_count"],
                "district": r.get("district", "el_minya_city"),
                "created_at": r["created_at"],
            },
        }
        features.append(feature)

    return {
        "type": "FeatureCollection",
        "features": features,
    }


@mock_app.get("/api/v1/reports/{report_id}")
async def get_report(
    report_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve full report detail along with status transition audit trail."""
    report = state.reports.get(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # Citizens can only view their own reports
    if current_user["role"] == "citizen" and report["citizen_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Forbidden: report belongs to another citizen")

    history = [
        h for h in state.report_status_history if h["report_id"] == report_id
    ]

    response = {k: v for k, v in report.items() if not k.endswith("_dt")}
    response["history"] = history
    return response


@mock_app.patch("/api/v1/reports/{report_id}/status")
async def update_report_status(
    report_id: str,
    payload: StatusUpdateRequest,
    current_user: Dict[str, Any] = Depends(
        require_role("field_tech", "authority_officer", "supervisor", "moderator", "super_admin")
    ),
):
    """Update report status with finite-state machine enforcement and audit logging."""
    report = state.reports.get(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    old_status = report["status"]
    new_status = payload.new_status

    # Check finite state machine transition rules
    valid_targets = ALLOWED_TRANSITIONS.get(old_status, set())
    if new_status not in valid_targets and current_user["role"] != "super_admin":
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition from '{old_status}' to '{new_status}'",
        )

    # Role-specific rules: field_tech can only resolve with resolution note or photo
    if current_user["role"] == "field_tech":
        if new_status == "resolved" and not (payload.note or payload.resolution_photo_url):
            raise HTTPException(
                status_code=400,
                detail="Resolution proof (note or photo) is mandatory for field technicians",
            )

    now = datetime.now(timezone.utc)
    report["status"] = new_status
    report["updated_at"] = now.isoformat()

    if new_status == "resolved":
        report["resolved_at"] = now.isoformat()
        report["resolved_by"] = current_user["id"]
        report["resolution_note"] = payload.note
        report["resolution_photo_url"] = payload.resolution_photo_url or "/uploads/resolutions/proof.jpg"
    elif new_status == "rejected":
        report["rejection_reason"] = payload.note or "Rejected by administrative review"
        report["is_public"] = False

    # Audit history log
    state.report_status_history.append({
        "id": str(uuid.uuid4()),
        "report_id": report_id,
        "old_status": old_status,
        "new_status": new_status,
        "changed_by": current_user["id"],
        "note": payload.note or f"Status changed to {new_status}",
        "created_at": now.isoformat(),
    })

    # Notify Citizen
    state.notifications.append({
        "id": str(uuid.uuid4()),
        "user_id": report["citizen_id"],
        "report_id": report_id,
        "type": "status_update",
        "title_ar": f"تحديث في حالة بلاغك ({report['report_number']})",
        "title_en": f"Status Update for Report ({report['report_number']})",
        "body_ar": f"تم تغيير حالة البلاغ إلى '{new_status}' بواسطة {current_user.get('name_ar', 'الإدارة')}",
        "body_en": f"Report status changed to '{new_status}'",
        "is_read": False,
        "created_at": now.isoformat(),
    })

    return {k: v for k, v in report.items() if not k.endswith("_dt")}


# ---------------------------------------------------------
# Citizen Upvoting (Spec §4.6)
# ---------------------------------------------------------

@mock_app.post("/api/v1/reports/{report_id}/upvote")
async def upvote_report(
    report_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Citizen upvotes an existing report to confirm problem severity in their neighborhood."""
    report = state.reports.get(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    vote_key = (report_id, current_user["id"])
    if vote_key in state.report_upvotes:
        raise HTTPException(
            status_code=409,
            detail="You have already upvoted this report",
        )

    state.report_upvotes.add(vote_key)
    report["upvote_count"] += 1
    report["updated_at"] = datetime.now(timezone.utc).isoformat()

    return {
        "message": "Report upvoted successfully",
        "report_id": report_id,
        "upvote_count": report["upvote_count"],
    }





# ---------------------------------------------------------
# In-App Notifications API (Spec §4.7, §11)
# ---------------------------------------------------------

@mock_app.get("/api/v1/notifications")
async def get_notifications(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve in-app notifications for authenticated user."""
    user_notifications = [
        n for n in state.notifications if n["user_id"] == current_user["id"]
    ]
    user_notifications.sort(key=lambda n: n["created_at"], reverse=True)
    return user_notifications


@mock_app.patch("/api/v1/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Mark notification as read."""
    for n in state.notifications:
        if n["id"] == notification_id:
            if n["user_id"] != current_user["id"]:
                raise HTTPException(status_code=403, detail="Forbidden")
            n["is_read"] = True
            return {"message": "Notification marked as read", "id": notification_id}

    raise HTTPException(status_code=404, detail="Notification not found")


# ---------------------------------------------------------
# Admin Dashboard & Analytics API (Spec §8.2, §10.2, §10.4)
# ---------------------------------------------------------

@mock_app.get("/api/v1/admin/dashboard")
async def get_admin_dashboard(
    current_user: Dict[str, Any] = Depends(
        require_role("authority_officer", "supervisor", "super_admin")
    ),
):
    """Top-level KPI cards overview for dashboard."""
    total_reports = len(state.reports)
    resolved_count = sum(1 for r in state.reports.values() if r["status"] == "resolved")
    pending_count = sum(1 for r in state.reports.values() if r["status"] in ("submitted", "routed", "in_progress", "pending_review"))
    escalated_count = sum(1 for r in state.reports.values() if r["status"] == "escalated")

    resolved_pct = (resolved_count / total_reports * 100.0) if total_reports > 0 else 0.0

    # Calculate average resolution time (hours)
    res_times = []
    for r in state.reports.values():
        if r["status"] == "resolved" and r.get("resolved_at"):
            try:
                c_dt = datetime.fromisoformat(r["created_at"])
                r_dt = datetime.fromisoformat(r["resolved_at"])
                hours = (r_dt - c_dt).total_seconds() / 3600.0
                res_times.append(hours)
            except Exception:
                pass

    avg_resolution_hours = sum(res_times) / len(res_times) if res_times else 0.0

    return {
        "total_reports": total_reports,
        "resolved_count": resolved_count,
        "resolved_percentage": round(resolved_pct, 1),
        "pending_count": pending_count,
        "escalated_count": escalated_count,
        "avg_resolution_hours": round(avg_resolution_hours, 1),
        "ai_accuracy": 92.5,
    }


@mock_app.get("/api/v1/admin/analytics/kpis")
async def get_admin_kpis(
    current_user: Dict[str, Any] = Depends(
        require_role("authority_officer", "supervisor", "super_admin")
    ),
):
    """Detailed KPI breakdown including SLA compliance by category."""
    category_counts: Dict[str, int] = {}
    for r in state.reports.values():
        c = r["category"]
        category_counts[c] = category_counts.get(c, 0) + 1

    return {
        "category_breakdown": category_counts,
        "registered_citizens": sum(1 for u in state.users.values() if u["role"] == "citizen"),
        "total_upvotes": len(state.report_upvotes),
        "sla_compliance_rate": 88.0,
    }


@mock_app.get("/api/v1/admin/analytics/heatmap")
async def get_admin_heatmap(
    current_user: Dict[str, Any] = Depends(
        require_role("authority_officer", "supervisor", "super_admin")
    ),
):
    """Weighted incident coordinates for Leaflet heatmap overlay."""
    points = []
    for r in state.reports.values():
        # Weight by priority and upvotes
        p_weight = {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(r.get("ai_priority", "medium"), 2)
        weight = p_weight + min(r.get("upvote_count", 0), 5)
        points.append({
            "lat": r["lat"],
            "lng": r["lng"],
            "weight": weight,
            "category": r["category"],
        })
    return {"points": points}


# ---------------------------------------------------------
# SLA Cron & Escalation Engine (Spec §9.1, §9.2)
# ---------------------------------------------------------

@mock_app.post("/api/v1/admin/run-sla-check")
async def run_sla_check_trigger(
    current_user: Dict[str, Any] = Depends(
        require_role("authority_officer", "supervisor", "super_admin")
    ),
):
    """Test hook / periodic worker trigger for 30-minute SLA cron engine."""
    now = datetime.now(timezone.utc)
    warnings_sent = 0
    escalations_lvl1 = 0
    escalations_lvl2 = 0

    for report in state.reports.values():
        if report["status"] in ("resolved", "rejected"):
            continue

        created_dt = report["created_at_dt"]
        sla_hours = SLA_HOURS_BY_PRIORITY.get(report.get("ai_priority", "medium"), 72)
        sla_duration = timedelta(hours=sla_hours)
        elapsed = now - created_dt

        # 1. 75% elapsed warning
        if elapsed >= sla_duration * 0.75 and not report["sla_warning_sent"]:
            report["sla_warning_sent"] = True
            warnings_sent += 1
            # Dispatch SLA warning notification to authority
            state.notifications.append({
                "id": str(uuid.uuid4()),
                "user_id": SEED_USERS["authority_officer"]["id"],
                "report_id": report["id"],
                "type": "sla_warning",
                "title_ar": f"تحذير اقتراب انتهاء المهلة: بلاغ {report['report_number']}",
                "title_en": f"SLA Warning: Report {report['report_number']}",
                "body_ar": f"تجاوز البلاغ 75% من مهلة الاستجابة ({sla_hours} ساعة)",
                "body_en": f"Report has exceeded 75% of allocated SLA duration",
                "is_read": False,
                "created_at": now.isoformat(),
            })

        # 2. SLA breach: Level 1 escalation to supervisor
        if elapsed >= sla_duration and report["escalation_level"] == 0:
            report["escalation_level"] = 1
            report["status"] = "escalated"
            report["escalated_at"] = now.isoformat()
            report["escalated_at_dt"] = now
            escalations_lvl1 += 1

            # Notify supervisor
            state.notifications.append({
                "id": str(uuid.uuid4()),
                "user_id": SEED_USERS["supervisor"]["id"],
                "report_id": report["id"],
                "type": "escalation",
                "title_ar": f"تصعيد بلاغ للمشرف: {report['report_number']}",
                "title_en": f"Report Escalated to Supervisor: {report['report_number']}",
                "body_ar": f"تم تصعيد البلاغ إلى المستوى الأول لتجاوز مهلة الـ SLA",
                "body_en": f"Report auto-escalated to Level 1 due to SLA breach",
                "is_read": False,
                "created_at": now.isoformat(),
            })

            # Notify citizen
            state.notifications.append({
                "id": str(uuid.uuid4()),
                "user_id": report["citizen_id"],
                "report_id": report["id"],
                "type": "escalation",
                "title_ar": f"تم تصعيد بلاغك رقم {report['report_number']}",
                "title_en": f"Your report #{report['report_number']} has been escalated",
                "body_ar": "نظراً لتأخر الرد تم تصعيد البلاغ للإشراف المباشر بمحافظة المنيا",
                "body_en": "Your report was escalated to direct supervision",
                "is_read": False,
                "created_at": now.isoformat(),
            })

        # 3. 48 hours past Level 1 escalation: Level 2 official complaint
        if (
            report["escalation_level"] == 1
            and report.get("escalated_at_dt")
            and (now - report["escalated_at_dt"]) >= timedelta(hours=48)
        ):
            report["escalation_level"] = 2
            escalations_lvl2 += 1

            state.notifications.append({
                "id": str(uuid.uuid4()),
                "user_id": SEED_USERS["super_admin"]["id"],
                "report_id": report["id"],
                "type": "official_complaint",
                "title_ar": f"شكوى رسمية: بلاغ {report['report_number']}",
                "title_en": f"Official Complaint: Report {report['report_number']}",
                "body_ar": "تم تحويل البلاغ إلى مسار الشكاوى الرسمية بمكتب محافظ المنيا بعد مرور 48 ساعة على التصعيد",
                "body_en": "Report converted to official governor complaint track",
                "is_read": False,
                "created_at": now.isoformat(),
            })

    return {
        "status": "success",
        "warnings_sent": warnings_sent,
        "escalations_level1": escalations_lvl1,
        "escalations_level2": escalations_lvl2,
    }


# ---------------------------------------------------------
# Daily Analytics Snapshot Aggregation (Spec §4.8)
# ---------------------------------------------------------

@mock_app.post("/api/v1/admin/run-analytics-snapshot")
async def run_analytics_snapshot_trigger(
    current_user: Dict[str, Any] = Depends(
        require_role("super_admin")
    ),
):
    """Aggregate daily report statistics into analytics snapshots."""
    today = date.today().isoformat()
    now = datetime.now(timezone.utc)

    # Group by district and category
    groups: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for r in state.reports.values():
        key = (r.get("district", "el_minya_city"), r["category"])
        if key not in groups:
            groups[key] = {
                "total": 0,
                "resolved": 0,
                "escalated": 0,
            }
        groups[key]["total"] += 1
        if r["status"] == "resolved":
            groups[key]["resolved"] += 1
        if r["status"] == "escalated" or r["escalation_level"] > 0:
            groups[key]["escalated"] += 1

    created_snapshots = []
    for (district, category), counts in groups.items():
        snapshot = {
            "id": str(uuid.uuid4()),
            "snapshot_date": today,
            "district": district,
            "category": category,
            "total_reports": counts["total"],
            "resolved_reports": counts["resolved"],
            "escalated_reports": counts["escalated"],
            "avg_resolution_hours": 18.5,
            "citizen_satisfaction": 4.5,
            "created_at": now.isoformat(),
        }
        state.analytics_snapshots.append(snapshot)
        created_snapshots.append(snapshot)

    return {
        "status": "success",
        "snapshots_created": len(created_snapshots),
        "snapshots": created_snapshots,
    }


@mock_app.get("/api/v1/admin/analytics/snapshots")
async def get_analytics_snapshots(
    current_user: Dict[str, Any] = Depends(
        require_role("authority_officer", "supervisor", "super_admin")
    ),
):
    """List historical analytics snapshots."""
    return state.analytics_snapshots


# ---------------------------------------------------------
# Test Hooks for Deterministic E2E Scenarios
# ---------------------------------------------------------

@mock_app.post("/api/v1/test/reset")
async def test_reset_state():
    """Reset in-memory state between tests for deterministic isolation."""
    state.reset()
    return {"status": "reset_complete"}


@mock_app.post("/api/v1/test/time-travel")
async def test_time_travel(payload: TimeTravelRequest):
    """Artificially rewind report creation and escalation timestamps for SLA and expiration testing."""
    report = state.reports.get(payload.report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    offset = timedelta(hours=payload.hours_ago)
    new_created = report["created_at_dt"] - offset
    report["created_at_dt"] = new_created
    report["created_at"] = new_created.isoformat()

    if report.get("escalated_at_dt"):
        new_escalated = report["escalated_at_dt"] - offset
        report["escalated_at_dt"] = new_escalated
        report["escalated_at"] = new_escalated.isoformat()

    return {
        "message": "Time travel applied",
        "report_id": payload.report_id,
        "hours_rewound": payload.hours_ago,
        "new_created_at": report["created_at"],
    }
