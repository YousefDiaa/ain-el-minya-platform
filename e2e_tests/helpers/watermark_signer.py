"""Digital Watermark Signer & Verifier Fixtures.

Implements the HMAC-SHA256 digital watermark signing algorithm specified
in Master Spec Section 6 and ORIGINAL_REQUEST R2 for Ain El Minya.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, Optional

DEFAULT_WATERMARK_SECRET = "ain_el_minya_watermark_secret_32char_key!"
WATERMARK_SECRET = DEFAULT_WATERMARK_SECRET


def generate_nonce(num_bytes: int = 16) -> str:
    """Generate cryptographically secure hexadecimal nonce (16 bytes = 32 hex chars)."""
    return secrets.token_hex(num_bytes)


def build_watermark_metadata(
    user_id: str,
    lat: float,
    lng: float,
    nonce: Optional[str] = None,
    captured_at: Optional[str] = None,
    app_version: str = "1.0.0",
    device_model: str = "Pixel 8 Pro",
) -> Dict[str, Any]:
    """Build canonical photo metadata dictionary matching the Flutter client spec."""
    if nonce is None:
        nonce = generate_nonce(16)
    if captured_at is None:
        captured_at = datetime.now(timezone.utc).isoformat()

    return {
        "user_id": str(user_id),
        "captured_at": captured_at,
        "lat": f"{float(lat):.6f}",
        "lng": f"{float(lng):.6f}",
        "nonce": nonce,
        "app_version": app_version,
        "device_model": device_model,
    }


def canonicalize_metadata(metadata: Dict[str, Any]) -> str:
    """Serialize metadata to canonical JSON with sorted keys and no unnecessary whitespace."""
    return json.dumps(metadata, sort_keys=True, separators=(",", ":"))


def sign_watermark_metadata(
    metadata: Dict[str, Any],
    secret: str = DEFAULT_WATERMARK_SECRET,
) -> str:
    """Generate HMAC-SHA256 signature over canonically serialized metadata."""
    canonical_payload = canonicalize_metadata(metadata)
    mac = hmac.new(
        key=secret.encode("utf-8"),
        msg=canonical_payload.encode("utf-8"),
        digestmod=hashlib.sha256,
    )
    return mac.hexdigest()


def verify_watermark_metadata(
    metadata: Dict[str, Any],
    signature: str,
    secret: str = DEFAULT_WATERMARK_SECRET,
    max_age_minutes: float = 10.0,
    max_future_skew_seconds: float = 30.0,
    current_time: Optional[datetime] = None,
) -> tuple[bool, Optional[str]]:
    """Verify HMAC-SHA256 signature and timestamp freshness.

    Returns:
        (is_valid: bool, error_code: Optional[str])
    """
    # 1. Required schema fields check
    required_fields = ["user_id", "captured_at", "lat", "lng", "nonce", "app_version"]
    for field in required_fields:
        if field not in metadata or metadata[field] is None:
            return False, f"MISSING_{field.upper()}"

    # 2. Signature check
    expected_sig = sign_watermark_metadata(metadata, secret)
    if not hmac.compare_digest(expected_sig, signature):
        return False, "INVALID_SIGNATURE"

    # 3. Timestamp parse
    raw_captured_at = metadata.get("captured_at")
    if not raw_captured_at:
        return False, "MISSING_TIMESTAMP"

    try:
        captured_at = datetime.fromisoformat(raw_captured_at)
        if captured_at.tzinfo is None:
            captured_at = captured_at.replace(tzinfo=timezone.utc)
    except Exception:
        return False, "MALFORMED_TIMESTAMP"

    now = current_time or datetime.now(timezone.utc)

    # 3. Future clock skew
    time_diff = (now - captured_at).total_seconds()
    if time_diff < -max_future_skew_seconds:
        return False, "FUTURE_TIMESTAMP"

    # 4. Freshness (< max_age_minutes)
    age_minutes = time_diff / 60.0
    if age_minutes > max_age_minutes:
        return False, "EXPIRED_WATERMARK"

    return True, None
