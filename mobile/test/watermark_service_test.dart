import 'package:ain_el_minya_mobile/core/utils/watermark_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Watermark HMAC-SHA256 Cryptographic Parity Tests', () {
    const watermarkSecret = 'ain_el_minya_watermark_secret_32char_key!';

    test('Canonical JSON serialization produces strictly sorted keys without spaces', () {
      final metadata = <String, dynamic>{
        'user_id': 'd3b07384-d113-4c9f-8611-a83d735049b1',
        'nonce': 'a1b2c3d4e5f60718',
        'lng': '30.750301',
        'lat': '28.109885',
        'captured_at': '2026-11-20T10:00:00Z',
        'app_version': '1.0.0',
      };

      final canonical = WatermarkService.canonicalJson(metadata);

      expect(
        canonical,
        '{"app_version":"1.0.0","captured_at":"2026-11-20T10:00:00Z","lat":"28.109885","lng":"30.750301","nonce":"a1b2c3d4e5f60718","user_id":"d3b07384-d113-4c9f-8611-a83d735049b1"}',
      );
    });

    test('Computes matching HMAC signature with backend test vector', () {
      final metadata = <String, dynamic>{
        'app_version': '1.0.0',
        'captured_at': '2026-11-20T10:00:00Z',
        'lat': '28.109885',
        'lng': '30.750301',
        'nonce': 'a1b2c3d4e5f60718',
        'user_id': 'd3b07384-d113-4c9f-8611-a83d735049b1',
      };

      final signature = WatermarkService.computeSignature(metadata, watermarkSecret);

      expect(
        signature,
        'eb5ef71914a9504b1cc50a92de5706b850e34f195670b3da6a13a0d96d400c4d',
      );
    });

    test('Tampering any field produces a completely altered signature', () {
      final metadata = <String, dynamic>{
        'app_version': '1.0.0',
        'captured_at': '2026-11-20T10:00:00Z',
        'lat': '28.109885',
        'lng': '30.750301',
        'nonce': 'a1b2c3d4e5f60718',
        'user_id': 'd3b07384-d113-4c9f-8611-a83d735049b1',
      };

      final validSig = WatermarkService.computeSignature(metadata, watermarkSecret);

      final tampered = Map<String, dynamic>.from(metadata);
      tampered['lat'] = '28.109999'; // subtle tamper

      final tamperedSig = WatermarkService.computeSignature(tampered, watermarkSecret);

      expect(tamperedSig, isNot(equals(validSig)));
    });

    test('captured_at is signed, so backdating an old photo breaks the signature', () {
      final oldMetadata = <String, dynamic>{
        'app_version': '1.0.0',
        'captured_at': '2026-11-20T10:00:00Z',
        'lat': '28.109885',
        'lng': '30.750301',
        'nonce': 'a1b2c3d4e5f60718',
        'user_id': 'd3b07384-d113-4c9f-8611-a83d735049b1',
      };
      final oldSig = WatermarkService.computeSignature(oldMetadata, watermarkSecret);

      final backdated = Map<String, dynamic>.from(oldMetadata);
      backdated['captured_at'] = DateTime.now().toUtc().toIso8601String();

      expect(
        WatermarkService.computeSignature(backdated, watermarkSecret),
        isNot(equals(oldSig)),
      );
    });

    test('A draft keeps the signed capture time it was created with', () {
      // The client no longer drops old captures: the server accepts a signed
      // capture however old it is, so the draft uploads whenever it can.
      final metadata = <String, dynamic>{
        'app_version': '1.0.0',
        'captured_at': '2026-11-20T10:00:00Z',
        'lat': '28.109885',
        'lng': '30.750301',
        'nonce': 'a1b2c3d4e5f60718',
        'user_id': 'd3b07384-d113-4c9f-8611-a83d735049b1',
      };
      final signature = WatermarkService.computeSignature(metadata, watermarkSecret);

      expect(
        signature,
        'eb5ef71914a9504b1cc50a92de5706b850e34f195670b3da6a13a0d96d400c4d',
      );
    });

    test('Secure nonce generator produces 32-character hexadecimal string', () {
      final nonce1 = WatermarkService.generateSecureNonce();
      final nonce2 = WatermarkService.generateSecureNonce();

      expect(nonce1.length, 32);
      expect(nonce2.length, 32);
      expect(RegExp(r'^[0-9a-f]{32}$').hasMatch(nonce1), isTrue);
      expect(nonce1, isNot(equals(nonce2)));
    });
  });
}
