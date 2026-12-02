import 'dart:collection';
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';
import 'package:crypto/crypto.dart';
import 'package:image/image.dart' as img;
import '../config/app_constants.dart';

/// Container holding processed watermarked photo bytes and security metadata.
class WatermarkedPhoto {
  final Uint8List imageBytes;
  final Map<String, dynamic> metadata;
  final String signature;
  final String capturedAt;
  final double latitude;
  final double longitude;
  final String nonce;
  final String? localFilePath;

  WatermarkedPhoto({
    required this.imageBytes,
    required this.metadata,
    required this.signature,
    required this.capturedAt,
    required this.latitude,
    required this.longitude,
    required this.nonce,
    this.localFilePath,
  });
}

/// Cryptographic HMAC-SHA256 Watermark Engine for Ain El Minya.
/// Ensures 100% cryptographic parity with backend verification service.
class WatermarkService {
  WatermarkService._();

  /// Generates a cryptographically secure 16-byte random hex string (32 characters).
  static String generateSecureNonce() {
    final random = Random.secure();
    final bytes = List<int>.generate(16, (_) => random.nextInt(256));
    return bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
  }

  /// Formats metadata into canonically sorted compact JSON matching backend:
  /// `json.dumps(metadata, sort_keys=True, separators=(",", ":"))`
  static String canonicalJson(Map<String, dynamic> metadata) {
    final sorted = SplayTreeMap<String, dynamic>.from(metadata);
    return jsonEncode(sorted);
  }

  /// Computes HMAC-SHA256 signature over sorted JSON payload.
  static String computeSignature(Map<String, dynamic> metadata, [String? secret]) {
    final key = utf8.encode(secret ?? AppConstants.watermarkSecret);
    final payload = utf8.encode(canonicalJson(metadata));
    final hmac = Hmac(sha256, key);
    return hmac.convert(payload).toString(); // lowercase hex
  }

  /// Overlays a semi-transparent bottom bar with civic metadata.
  /// Text: `"Ain El Minya | {captured_at} | {lat},{lng} | {nonce[:8]}"`
  static Uint8List drawWatermarkOverlay({
    required Uint8List photoBytes,
    required String capturedAt,
    required double lat,
    required double lng,
    required String nonce,
  }) {
    try {
      final image = img.decodeImage(photoBytes);
      if (image == null) return photoBytes;

      final width = image.width;
      final height = image.height;
      final barHeight = (height * 0.06).clamp(40, 100).toInt();
      final barY = height - barHeight;

      // 1. Draw semi-transparent dark bottom bar
      img.fillRect(
        image,
        x1: 0,
        y1: barY,
        x2: width,
        y2: height,
        color: img.ColorRgba8(0, 0, 0, 180),
      );

      // 2. Format watermark text with Egypt local time
      final shortNonce = nonce.length >= 8 ? nonce.substring(0, 8) : nonce;
      final latStr = lat.toStringAsFixed(4);
      final lngStr = lng.toStringAsFixed(4);
      final localNow = DateTime.tryParse(capturedAt)?.toLocal() ?? DateTime.now();
      final timeStr = '${localNow.year}-${localNow.month.toString().padLeft(2, '0')}-${localNow.day.toString().padLeft(2, '0')} ${localNow.hour.toString().padLeft(2, '0')}:${localNow.minute.toString().padLeft(2, '0')}';
      final text = 'Ain El Minya | $timeStr | $latStr,$lngStr | $shortNonce';

      // 3. Draw text banner
      img.drawString(
        image,
        text,
        font: img.arial24,
        x: 20,
        y: barY + (barHeight ~/ 4),
        color: img.ColorRgb8(255, 255, 255),
      );

      return Uint8List.fromList(img.encodeJpg(image, quality: 80));
    } catch (_) {
      // Gracefully fall back to original raw bytes if decoding/drawing fails on platform
      return photoBytes;
    }
  }

  /// Full pipeline: processes raw photo, attaches GPS, builds metadata, signs, and overlays.
  static Future<WatermarkedPhoto> processPhoto({
    required Uint8List rawBytes,
    required double latitude,
    required double longitude,
    required String userId,
    String? appVersion,
    String? localFilePath,
  }) async {
    final nonce = generateSecureNonce();
    final capturedAt = DateTime.now().toUtc().toIso8601String();
    final version = appVersion ?? AppConstants.appVersion;

    // 1. Build canonical metadata bundle
    final metadata = <String, dynamic>{
      'app_version': version,
      'captured_at': capturedAt,
      'lat': latitude.toStringAsFixed(6),
      'lng': longitude.toStringAsFixed(6),
      'nonce': nonce,
      'user_id': userId,
    };

    // 2. Sign with HMAC-SHA256
    final signature = computeSignature(metadata);

    // 3. Overlay visible watermark with safety fallback
    Uint8List watermarkedBytes = rawBytes;
    try {
      watermarkedBytes = drawWatermarkOverlay(
        photoBytes: rawBytes,
        capturedAt: capturedAt,
        lat: latitude,
        lng: longitude,
        nonce: nonce,
      );
    } catch (_) {
      watermarkedBytes = rawBytes;
    }

    return WatermarkedPhoto(
      imageBytes: watermarkedBytes,
      metadata: metadata,
      signature: signature,
      capturedAt: capturedAt,
      latitude: latitude,
      longitude: longitude,
      nonce: nonce,
      localFilePath: localFilePath,
    );
  }

  /// Checks if a draft's watermark timestamp is still within freshness tolerance (10 mins).
  static bool isTimestampFresh(String capturedAtIso, {int maxAgeMinutes = AppConstants.watermarkMaxAgeMinutes}) {
    try {
      final captured = DateTime.parse(capturedAtIso).toUtc();
      final now = DateTime.now().toUtc();
      final diff = now.difference(captured);
      // Backend allows max 10 mins old and 30s in future
      return diff.inSeconds >= -30 && diff.inMinutes < maxAgeMinutes;
    } catch (_) {
      return false;
    }
  }
}
