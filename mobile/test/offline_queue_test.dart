import 'package:ain_el_minya_mobile/features/report/data/models/offline_report_draft.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Offline Vault Draft Queue Tests', () {
    test('Serializes and deserializes OfflineReportDraft with complete fidelity', () {
      final originalDraft = OfflineReportDraft(
        id: 'draft-abc-123',
        userId: 'c2ca2bd9-3609-4f1a-ae2c-bb274123a54f',
        category: 'garbage',
        description: 'تراكم كبير للقمامة في الشارع العمومي بجوار مستشفى المنيا العام',
        lat: 28.109885,
        lng: 30.750301,
        address: 'أمام مستشفى المنيا العام',
        district: 'حي جنوب',
        photoPath: '/data/user/0/app/cache/photo_test.jpg',
        photoMetadata: {
          'app_version': '1.0.0',
          'captured_at': '2026-11-20T10:00:00Z',
          'lat': '28.109885',
          'lng': '30.750301',
          'nonce': 'a1b2c3d4e5f60718',
          'user_id': 'c2ca2bd9-3609-4f1a-ae2c-bb274123a54f',
        },
        photoSignature: 'eb5ef71914a9504b1cc50a92de5706b850e34f195670b3da6a13a0d96d400c4d',
        createdAt: '2026-11-20T10:00:00Z',
        status: 'pending',
        retryCount: 0,
      );

      final map = originalDraft.toMap();
      final restoredDraft = OfflineReportDraft.fromMap(map);

      expect(restoredDraft.id, originalDraft.id);
      expect(restoredDraft.userId, originalDraft.userId);
      expect(restoredDraft.category, 'garbage');
      expect(restoredDraft.description, originalDraft.description);
      expect(restoredDraft.lat, 28.109885);
      expect(restoredDraft.lng, 30.750301);
      expect(restoredDraft.address, 'أمام مستشفى المنيا العام');
      expect(restoredDraft.district, 'حي جنوب');
      expect(restoredDraft.photoPath, originalDraft.photoPath);
      expect(restoredDraft.photoSignature, originalDraft.photoSignature);
      expect(restoredDraft.status, 'pending');
      expect(restoredDraft.retryCount, 0);
    });

    test('Detects watermark freshness (<10 mins fresh, >10 mins expired)', () {
      final now = DateTime.now().toUtc();

      // Fresh draft (3 minutes ago)
      final freshDraft = OfflineReportDraft(
        id: 'draft-fresh',
        userId: 'user-1',
        category: 'road',
        description: 'هبوط أرضي خطير في شارع كورنيش النيل بالمنيا',
        lat: 28.109885,
        lng: 30.750301,
        photoPath: '/cache/photo.jpg',
        photoMetadata: {
          'captured_at': now.subtract(const Duration(minutes: 3)).toIso8601String(),
        },
        photoSignature: 'sig',
        createdAt: now.toIso8601String(),
      );

      // Expired draft (20 minutes ago)
      final expiredDraft = OfflineReportDraft(
        id: 'draft-expired',
        userId: 'user-1',
        category: 'water',
        description: 'كسر ماسورة مياه رئيسية في منطقة أبو هلال',
        lat: 28.109885,
        lng: 30.750301,
        photoPath: '/cache/photo.jpg',
        photoMetadata: {
          'captured_at': now.subtract(const Duration(minutes: 20)).toIso8601String(),
        },
        photoSignature: 'sig',
        createdAt: now.subtract(const Duration(minutes: 20)).toIso8601String(),
      );

      expect(freshDraft.isExpired, isFalse);
      expect(expiredDraft.isExpired, isTrue);
    });

    test('Draft copyWith updates status and retry count safely', () {
      final draft = OfflineReportDraft(
        id: 'draft-1',
        userId: 'u1',
        category: 'road',
        description: 'وصف المشكلة بالتفصيل لأكثر من 20 حرفاً',
        lat: 28.1,
        lng: 30.7,
        photoPath: '/p.jpg',
        photoMetadata: {},
        photoSignature: 'sig',
        createdAt: '2026-11-20T10:00:00Z',
        status: 'pending',
        retryCount: 0,
      );

      final syncingDraft = draft.copyWith(status: 'syncing');
      expect(syncingDraft.status, 'syncing');

      final failedDraft = syncingDraft.copyWith(
        status: 'failed',
        lastError: 'Network Timeout',
        retryCount: 1,
      );
      expect(failedDraft.status, 'failed');
      expect(failedDraft.lastError, 'Network Timeout');
      expect(failedDraft.retryCount, 1);
    });
  });
}
