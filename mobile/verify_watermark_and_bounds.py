"""
Automated Verification Script for Ain El Minya Mobile Application (Python)
Verifies:
1. Cryptographic HMAC-SHA256 test vectors & canonical JSON serialization parity with backend
2. El Minya Governorate geographic bounds validation (27.5-29.0 lat, 30.0-31.5 lng)
3. Pin-to-photo coordinate tolerance check (<= 0.001 deg)
4. Form input validations (description min 20 chars, phone regex, 5 categories)
5. Offline vault draft 10-minute freshness detection
"""

import hmac
import hashlib
import json
import re
from datetime import datetime, timezone

WATERMARK_SECRET = "ain_el_minya_watermark_secret_32char_key!"

def canonical_json(metadata: dict) -> str:
    return json.dumps(metadata, sort_keys=True, separators=(",", ":"))

def compute_hmac_sha256(payload: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()

def is_within_el_minya(lat: float, lng: float) -> bool:
    return 27.5 <= lat <= 29.0 and 30.0 <= lng <= 31.5

def is_within_tolerance(lat1: float, lng1: float, lat2: float, lng2: float, tolerance: float = 0.001) -> bool:
    eps = 1e-7
    return abs(lat1 - lat2) <= (tolerance + eps) and abs(lng1 - lng2) <= (tolerance + eps)

def validate_description(desc: str) -> bool:
    if not desc or len(desc.strip()) < 20:
        return False
    return True

def validate_egyptian_phone(phone: str) -> bool:
    if not phone:
        return False
    clean = re.sub(r"\s+", "", phone.strip())
    pattern = r"^(?:\+20|0020|0)?1[0125]\d{8}$"
    return bool(re.match(pattern, clean))

def is_timestamp_fresh(iso_timestamp: str, max_age_minutes: int = 10) -> bool:
    try:
        captured = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        diff = (now - captured).total_seconds() / 60.0
        return -0.5 <= diff < max_age_minutes
    except Exception:
        return False

total_tests = 0
passed_tests = 0

def assert_test(description: str, condition: bool):
    global total_tests, passed_tests
    total_tests += 1
    if condition:
        passed_tests += 1
        print(f"[PASS] {description}")
    else:
        print(f"[FAIL] {description}")

print("===============================================================")
print("   AIN EL MINYA MOBILE - PYTHON VERIFICATION SUITE   ")
print("===============================================================\n")

# 1. Cryptographic HMAC Parity
print("--- 1. Cryptographic HMAC-SHA256 Parity ---")
metadata = {
    "app_version": "1.0.0",
    "captured_at": "2026-11-20T10:00:00Z",
    "lat": "28.109885",
    "lng": "30.750301",
    "nonce": "a1b2c3d4e5f60718",
    "user_id": "d3b07384-d113-4c9f-8611-a83d735049b1",
}
expected_canonical = '{"app_version":"1.0.0","captured_at":"2026-11-20T10:00:00Z","lat":"28.109885","lng":"30.750301","nonce":"a1b2c3d4e5f60718","user_id":"d3b07384-d113-4c9f-8611-a83d735049b1"}'
expected_sig = "eb5ef71914a9504b1cc50a92de5706b850e34f195670b3da6a13a0d96d400c4d"

payload = canonical_json(metadata)
assert_test("Canonical JSON sorts keys and matches expected format", payload == expected_canonical)

sig = compute_hmac_sha256(payload, WATERMARK_SECRET)
assert_test(f"HMAC matches backend test vector ({expected_sig})", sig == expected_sig)

tampered = dict(metadata)
tampered["lat"] = "28.109999"
tampered_sig = compute_hmac_sha256(canonical_json(tampered), WATERMARK_SECRET)
assert_test("Altering coordinate alters HMAC completely", tampered_sig != sig)

# 2. Geographic Bounds
print("\n--- 2. Geographic Bounds Validation ---")
assert_test("El Minya City Center (28.109883, 30.750301) inside bounds", is_within_el_minya(28.109883, 30.750301))
assert_test("Mallawi (27.7314, 30.8417) inside bounds", is_within_el_minya(27.7314, 30.8417))
assert_test("Samalut (28.3122, 30.7103) inside bounds", is_within_el_minya(28.3122, 30.7103))
assert_test("Beni Mazar (28.4961, 30.8003) inside bounds", is_within_el_minya(28.4961, 30.8003))
assert_test("Bounds min corner (27.5, 30.0) inside bounds", is_within_el_minya(27.5, 30.0))
assert_test("Bounds max corner (29.0, 31.5) inside bounds", is_within_el_minya(29.0, 31.5))
assert_test("Cairo outside bounds rejected", not is_within_el_minya(30.0444, 31.2357))
assert_test("Alexandria outside bounds rejected", not is_within_el_minya(31.2001, 29.9187))
assert_test("Luxor outside bounds rejected", not is_within_el_minya(25.6872, 32.6396))

# 3. Pin Tolerance
print("\n--- 3. Pin Tolerance Checks (<= 0.001 deg) ---")
assert_test("0.0005 deg offset accepted", is_within_tolerance(28.109885, 30.750301, 28.110385, 30.750801))
assert_test("0.0010 deg offset accepted", is_within_tolerance(28.109885, 30.750301, 28.110885, 30.750301))
assert_test("0.0050 deg offset rejected", not is_within_tolerance(28.109885, 30.750301, 28.114885, 30.750301))

# 4. Form Validators
print("\n--- 4. Form Input Validators ---")
assert_test("Description < 20 chars rejected", not validate_description("تسريب مياه قصير"))
assert_test("Description >= 20 chars accepted", validate_description("رصد تسريب مياه كبير في الشارع العمومي بحي غرب"))
assert_test("Egyptian phone 01012345678 accepted", validate_egyptian_phone("01012345678"))
assert_test("Egyptian phone +201123456789 accepted", validate_egyptian_phone("+201123456789"))
assert_test("Invalid prefix 01312345678 rejected", not validate_egyptian_phone("01312345678"))

# 5. Offline Freshness
print("\n--- 5. Offline Draft Freshness Checks ---")
now_utc = datetime.now(timezone.utc)
fresh_iso = (now_utc).isoformat()
expired_iso = (now_utc.replace(year=now_utc.year - 1)).isoformat()
assert_test("Current draft fresh (< 10 mins)", is_timestamp_fresh(fresh_iso))
assert_test("Old draft expired (> 10 mins)", not is_timestamp_fresh(expired_iso))

print("\n===============================================================")
print(f"VERIFICATION SUMMARY: {passed_tests}/{total_tests} tests passed")
print("===============================================================")

if passed_tests != total_tests:
    exit(1)
