/**
 * Automated Verification Script for Ain El Minya Mobile Application
 * Verifies:
 * 1. Cryptographic HMAC-SHA256 test vectors & canonical JSON serialization parity with backend
 * 2. El Minya Governorate geographic bounds validation (27.5-29.0 lat, 30.0-31.5 lng)
 * 3. Pin-to-photo coordinate tolerance check (<= 0.001 deg)
 * 4. Form input validations (description min 20 chars, phone regex, 5 categories)
 * 5. Offline vault draft 10-minute expiry detection
 */

const crypto = require('crypto');

const WATERMARK_SECRET = 'ain_el_minya_watermark_secret_32char_key!';

function canonicalJson(metadata) {
  const sortedKeys = Object.keys(metadata).sort();
  const sortedObj = {};
  for (const key of sortedKeys) {
    sortedObj[key] = metadata[key];
  }
  return JSON.stringify(sortedObj);
}

function computeHmacSha256(payload, secret) {
  return crypto.createHmac('sha256', secret).update(payload, 'utf8').digest('hex');
}

function isWithinElMinya(lat, lng) {
  return lat >= 27.5 && lat <= 29.0 && lng >= 30.0 && lng <= 31.5;
}

function isWithinTolerance(lat1, lng1, lat2, lng2, tolerance = 0.001) {
  const eps = 1e-7;
  return Math.abs(lat1 - lat2) <= (tolerance + eps) && Math.abs(lng1 - lng2) <= (tolerance + eps);
}

function validateDescription(desc) {
  if (!desc || desc.trim().length < 20) return false;
  return true;
}

function validateEgyptianPhone(phone) {
  if (!phone) return false;
  const clean = phone.trim().replace(/\s+/g, '');
  const regex = /^(?:\+20|0020|0)?1[0125]\d{8}$/;
  return regex.test(clean);
}

function isTimestampFresh(isoTimestamp, maxAgeMinutes = 10) {
  const captured = new Date(isoTimestamp).getTime();
  const now = Date.now();
  const diffMinutes = (now - captured) / (1000 * 60);
  return diffMinutes >= -0.5 && diffMinutes < maxAgeMinutes;
}

// ---------------------- TEST SUITE ----------------------

console.log('===============================================================');
console.log('   AIN EL MINYA MOBILE - AUTOMATED VERIFICATION SUITE   ');
console.log('===============================================================\n');

let totalTests = 0;
let passedTests = 0;

function assert(description, condition) {
  totalTests++;
  if (condition) {
    passedTests++;
    console.log(`[PASS] ${description}`);
  } else {
    console.error(`[FAIL] ${description}`);
    process.exitCode = 1;
  }
}

// 1. Watermark HMAC Parity
console.log('--- 1. Cryptographic HMAC-SHA256 Parity ---');
const metadata = {
  app_version: '1.0.0',
  captured_at: '2026-11-20T10:00:00Z',
  lat: '28.109885',
  lng: '30.750301',
  nonce: 'a1b2c3d4e5f60718',
  user_id: 'd3b07384-d113-4c9f-8611-a83d735049b1',
};

const expectedCanonical = '{"app_version":"1.0.0","captured_at":"2026-11-20T10:00:00Z","lat":"28.109885","lng":"30.750301","nonce":"a1b2c3d4e5f60718","user_id":"d3b07384-d113-4c9f-8611-a83d735049b1"}';
const expectedSig = 'eb5ef71914a9504b1cc50a92de5706b850e34f195670b3da6a13a0d96d400c4d';

const payload = canonicalJson(metadata);
assert('Canonical JSON sorts keys alphabetically and matches expected string', payload === expectedCanonical);

const signature = computeHmacSha256(payload, WATERMARK_SECRET);
assert(`HMAC-SHA256 matches backend test vector (${expectedSig})`, signature === expectedSig);

const tamperedMetadata = { ...metadata, lat: '28.109999' };
const tamperedSig = computeHmacSha256(canonicalJson(tamperedMetadata), WATERMARK_SECRET);
assert('Altering coordinate changes HMAC signature completely', tamperedSig !== signature);

// 2. Geographic Bounds Validation
console.log('\n--- 2. El Minya Geographic Bounds Validation ---');
assert('El Minya City Center (28.109883, 30.750301) is within bounds', isWithinElMinya(28.109883, 30.750301));
assert('Mallawi (27.7314, 30.8417) is within bounds', isWithinElMinya(27.7314, 30.8417));
assert('Samalut (28.3122, 30.7103) is within bounds', isWithinElMinya(28.3122, 30.7103));
assert('Beni Mazar (28.4961, 30.8003) is within bounds', isWithinElMinya(28.4961, 30.8003));
assert('Governorate Corner (27.5, 30.0) is within bounds', isWithinElMinya(27.5, 30.0));
assert('Governorate Corner (29.0, 31.5) is within bounds', isWithinElMinya(29.0, 31.5));
assert('Cairo (30.0444, 31.2357) is rejected as outside bounds', !isWithinElMinya(30.0444, 31.2357));
assert('Alexandria (31.2001, 29.9187) is rejected as outside bounds', !isWithinElMinya(31.2001, 29.9187));
assert('Luxor (25.6872, 32.6396) is rejected as outside bounds', !isWithinElMinya(25.6872, 32.6396));

// 3. Pin-to-Photo Coordinate Tolerance
console.log('\n--- 3. Pin-to-Photo Coordinate Tolerance (<= 0.001 deg) ---');
assert('Pin offset by 0.0005 deg passes tolerance check', isWithinTolerance(28.109885, 30.750301, 28.110385, 30.750801));
assert('Pin offset by 0.0010 deg passes tolerance check', isWithinTolerance(28.109885, 30.750301, 28.110885, 30.750301));
assert('Pin offset by 0.0050 deg fails tolerance check', !isWithinTolerance(28.109885, 30.750301, 28.114885, 30.750301));

// 4. Form Input Validators
console.log('\n--- 4. Form Input Validators ---');
assert('Description < 20 chars fails validation', !validateDescription('تسريب مياه قصير'));
assert('Description >= 20 chars passes validation', validateDescription('رصد تسريب مياه كبير في الشارع العمومي بحي غرب'));
assert('Valid Egyptian phone 01012345678 passes', validateEgyptianPhone('01012345678'));
assert('Valid Egyptian phone +201123456789 passes', validateEgyptianPhone('+201123456789'));
assert('Invalid phone prefix 01312345678 fails', !validateEgyptianPhone('01312345678'));
assert('Invalid phone length 010123456 fails', !validateEgyptianPhone('010123456'));

// 5. Offline Draft Freshness
console.log('\n--- 5. Offline Draft 10-Minute Freshness Check ---');
const now = Date.now();
const freshIso = new Date(now - 3 * 60 * 1000).toISOString();
const expiredIso = new Date(now - 15 * 60 * 1000).toISOString();
assert('Draft captured 3 minutes ago is fresh (< 10 mins)', isTimestampFresh(freshIso));
assert('Draft captured 15 minutes ago is expired (> 10 mins)', !isTimestampFresh(expiredIso));

console.log('\n===============================================================');
console.log(`VERIFICATION SUMMARY: ${passedTests}/${totalTests} tests passed`);
console.log('===============================================================');
