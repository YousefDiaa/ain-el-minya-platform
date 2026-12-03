import 'dart:typed_data';

import 'package:ain_el_minya_mobile/features/report/data/models/offline_report_draft.dart';
import 'package:flutter_test/flutter_test.dart';

Uint8List _fakePhoto() => Uint8List.fromList(List<int>.filled(2048, 7));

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
        photoBytes: _fakePhoto(),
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
      expect(restoredDraft.photoBytes, originalDraft.photoBytes);
      expect(restoredDraft.hasPhoto, isTrue);
      expect(restoredDraft.photoSignature, originalDraft.photoSignature);
      expect(restoredDraft.status, 'pending');
      expect(restoredDraft.retryCount, 0);
    });

    test('A draft has no expiry: a week-old draft is still queued', () {
      final now = DateTime.now().toUtc();
      final oldDraft = OfflineReportDraft(
        id: 'draft-old',
        userId: 'user-1',
        category: 'water',
        description: 'كسر ماسورة مياه رئيسية في منطقة أبو هلال',
        lat: 28.109885,
        lng: 30.750301,
        photoBytes: _fakePhoto(),
        photoMetadata: {
          'captured_at':
              now.subtract(const Duration(days: 7)).toIso8601String(),
        },
        photoSignature: 'sig',
        createdAt: now.subtract(const Duration(days: 7)).toIso8601String(),
      );

      // Nothing on the client marks a draft as expired any more.
      expect(oldDraft.status, 'pending');
      expect(oldDraft.hasPhoto, isTrue);
      expect(oldDraft.isFailed, isFalse);
    });

    test('Draft copyWith updates status, retry count and can clear the error', () {
      final draft = OfflineReportDraft(
        id: 'draft-1',
        userId: 'u1',
        category: 'road',
        description: 'وصف المشكلة بالتفصيل لأكثر من 20 حرفاً',
        lat: 28.1,
        lng: 30.7,
        photoBytes: _fakePhoto(),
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

      final retried = failedDraft.copyWith(status: 'pending', clearError: true);
      expect(retried.status, 'pending');
      expect(retried.lastError, isNull);
    });
  });
}
