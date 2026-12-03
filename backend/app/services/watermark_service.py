"""HMAC-SHA256 Digital Watermark Verification Service."""
from datetime import datetime, timezone, timedelta
import hashlib
import hmac
import json
from typing import Any, Dict, Optional, Union
import uuid

from fastapi import HTTPException, status
from app.core.config import settings

INVALID_WATERMARK_DETAIL = {
    "code": "INVALID_WATERMARK",
    "message_ar": "الصورة غير موثقة أو تم التلاعب بها",
    "message_en": "Photo watermark is invalid or tampered",
}

USER_ID_MISMATCH_DETAIL = {
    "code": "USER_ID_MISMATCH",
    "message_ar": "معرف المستخدم في البصمة الرقمية لا يطابق المستخدم الحالي",
    "message_en": "Watermark user_id does not match authenticated user",
}

COORDINATES_MISMATCH_DETAIL = {
    "code": "INVALID_WATERMARK",
    "reason": "COORDINATES_MISMATCH",
    "detail": "Coordinates mismatch between form and watermark metadata",
    "message_ar": "عدم تطابق الإحداثيات بين نموذج البلاغ والبصمة المائية",
    "message_en": "Coordinates mismatch between form and watermark metadata",
}

INVALID_COORDINATES_DETAIL = {
    "code": "INVALID_WATERMARK",
    "reason": "INVALID_COORDINATES",
    "detail": "Coordinates mismatch between form and watermark metadata",
    "message_ar": "إحداثيات البصمة المائية غير صالحة",
    "message_en": "Coordinates mismatch between form and watermark metadata",
}


def compute_watermark_signature(metadata: Dict[str, Any], secret: Optional[str] = None) -> str:
    """Compute HMAC-SHA256 signature over canonically sorted JSON metadata."""
    key = (secret or settings.WATERMARK_SECRET).encode("utf-8")
    canonical_payload = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(key, canonical_payload, hashlib.sha256).hexdigest()


def compute_watermark_signature_standard(metadata: Dict[str, Any], secret: Optional[str] = None) -> str:
    """Compute HMAC-SHA256 using json.dumps(sort_keys=True) with default formatting."""
    key = (secret or settings.WATERMARK_SECRET).encode("utf-8")
    payload = json.dumps(metadata, sort_keys=True).encode("utf-8")
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


def verify_watermark_signature(
    metadata: Dict[str, Any],
    signature: str,
    secret: Optional[str] = None,
) -> bool:
    """
    Verify HMAC-SHA256 signature against metadata.
    Accepts both standard and compact JSON serialization for client compatibility.
    """
    if not signature or not isinstance(signature, str):
        return False

    key = (secret or settings.WATERMARK_SECRET).encode("utf-8")
    
    # Try standard json.dumps(sort_keys=True)
    std_payload = json.dumps(metadata, sort_keys=True).encode("utf-8")
    std_sig = hmac.new(key, std_payload, hashlib.sha256).hexdigest()
    if hmac.compare_digest(std_sig, signature):
        return True

    # Try compact separators (",", ":")
    compact_payload = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode("utf-8")
    compact_sig = hmac.new(key, compact_payload, hashlib.sha256).hexdigest()
    if hmac.compare_digest(compact_sig, signature):
        return True

    return False


def parse_iso_datetime(dt_str: str) -> datetime:
    """Parse ISO8601 string to timezone-aware UTC datetime."""
    # Normalize trailing Z to +00:00
    cleaned = dt_str.replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def verify_watermark_freshness(
    captured_at_str: str,
    max_age_minutes: Optional[int] = None,
    future_skew_seconds: Optional[int] = None,
) -> bool:
    """
    Validate the signed capture timestamp.

    Offline capture is a supported flow: a volunteer photographs the problem with
    no connection and the app uploads it later, possibly hours or days after.
    There is therefore no maximum age by default (WATERMARK_MAX_AGE_MINUTES = 0).
    Anti-fraud rests on the signature instead: captured_at and the coordinates are
    part of the HMAC-signed metadata, so editing, moving or backdating them breaks
    the signature and the report is refused.

    A capture time in the future beyond the tolerated clock drift is still refused.
    """
    if not captured_at_str:
        return False

    try:
        captured_at = parse_iso_datetime(captured_at_str)
    except Exception:
        return False

    max_age = settings.WATERMARK_MAX_AGE_MINUTES if max_age_minutes is None else max_age_minutes
    skew = (
        settings.WATERMARK_MAX_FUTURE_SKEW_SECONDS
        if future_skew_seconds is None
        else future_skew_seconds
    )
    now = datetime.now(timezone.utc)

    # A timestamp in the future beyond tolerated clock drift is a tamper signal.
    if captured_at > now + timedelta(seconds=skew):
        return False

    # 0 or negative means "no expiry": an offline capture may be uploaded late.
    if max_age is not None and max_age > 0:
        age = (now - captured_at).total_seconds() / 60.0
        if age > max_age:
            return False

    return True


def validate_watermark(
    metadata: Dict[str, Any],
    signature: str,
    user_id: Optional[Union[str, uuid.UUID]] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    tolerance: float = 0.001,
) -> None:
    """
    Full verification of photo watermark: signature, freshness, user ID, and coordinate match.
    Raises HTTP 422 with appropriate detail code if any check fails.
    """
    # 1. Signature check
    if not verify_watermark_signature(metadata, signature):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_WATERMARK_DETAIL,
        )

    # 2. Capture-time sanity check (no expiry: offline captures upload late)
    captured_at = metadata.get("captured_at")
    if not captured_at or not verify_watermark_freshness(str(captured_at)):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_WATERMARK_DETAIL,
        )

    # 3. User ID match (if caller provided)
    if user_id is not None:
        meta_user_id = metadata.get("user_id")
        if not meta_user_id or str(meta_user_id) != str(user_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=USER_ID_MISMATCH_DETAIL,
            )

    # 4. Coordinate match (if caller provided)
    if lat is not None or lng is not None:
        try:
            meta_lat = float(metadata.get("lat"))
            meta_lng = float(metadata.get("lng"))
            if lat is not None and abs(meta_lat - float(lat)) > tolerance:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=COORDINATES_MISMATCH_DETAIL,
                )
            if lng is not None and abs(meta_lng - float(lng)) > tolerance:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=COORDINATES_MISMATCH_DETAIL,
                )
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=INVALID_COORDINATES_DETAIL,
            )


def is_watermark_valid(
    metadata: Dict[str, Any],
    signature: str,
    user_id: Optional[Union[str, uuid.UUID]] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
) -> bool:
    """Boolean check for watermark validity without raising exceptions."""
    try:
        validate_watermark(metadata, signature, user_id=user_id, lat=lat, lng=lng)
        return True
    except HTTPException:
        return False
