import 'dart:async';
import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';
import '../../../core/config/app_constants.dart';
import '../../../core/network/api_service.dart';
import '../../../core/utils/watermark_service.dart';
import 'models/offline_report_draft.dart';

final offlineQueueServiceProvider = Provider<OfflineQueueService>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return OfflineQueueService(apiService);
});

class OfflineQueueService {
  final ApiService _apiService;
  Box<dynamic>? _box;
  StreamSubscription<List<ConnectivityResult>>? _connectivitySubscription;

  OfflineQueueService(this._apiService);

  Future<void> init() async {
    if (!Hive.isBoxOpen(AppConstants.offlineDraftsBox)) {
      _box = await Hive.openBox(AppConstants.offlineDraftsBox);
    } else {
      _box = Hive.box(AppConstants.offlineDraftsBox);
    }

    _listenConnectivity();
  }

  Box<dynamic> get _safeBox {
    if (_box == null || !_box!.isOpen) {
      return Hive.box(AppConstants.offlineDraftsBox);
    }
    return _box!;
  }

  void _listenConnectivity() {
    _connectivitySubscription?.cancel();
    _connectivitySubscription = Connectivity().onConnectivityChanged.listen((results) {
      final isOnline = results.any((r) => r != ConnectivityResult.none);
      if (isOnline) {
        syncPendingDrafts();
      }
    });
  }

  Future<void> saveDraft(OfflineReportDraft draft) async {
    await _safeBox.put(draft.id, draft.toMap());
  }

  List<OfflineReportDraft> getAllDrafts() {
    final list = <OfflineReportDraft>[];
    for (final key in _safeBox.keys) {
      final val = _safeBox.get(key);
      if (val is Map) {
        list.add(OfflineReportDraft.fromMap(val));
      }
    }
    return list;
  }

  Future<void> deleteDraft(String id) async {
    await _safeBox.delete(id);
  }

  Future<void> clearAllDrafts() async {
    await _safeBox.clear();
  }

  /// Iterates over pending drafts and uploads those that are still fresh (<10 min).
  /// Expired drafts are marked as 'expired'.
  Future<int> syncPendingDrafts() async {
    final drafts = getAllDrafts();
    int syncedCount = 0;

    for (final draft in drafts) {
      if (draft.status == 'syncing') continue;

      // Check 10-minute watermark freshness
      if (draft.isExpired) {
        final expiredDraft = draft.copyWith(
          status: 'expired',
          lastError: 'انتهت صلاحية البصمة الرقمية للتقرير (تجاوزت 10 دقائق). يرجى إعادة التصوير.',
        );
        await saveDraft(expiredDraft);
        continue;
      }

      try {
        await saveDraft(draft.copyWith(status: 'syncing'));

        final formData = FormData.fromMap({
          'description': draft.description,
          'category': draft.category,
          'lat': draft.lat,
          'lng': draft.lng,
          if (draft.address != null) 'address': draft.address,
          if (draft.district != null) 'district': draft.district,
          'photo_metadata': WatermarkService.canonicalJson(draft.photoMetadata),
          'photo_signature': draft.photoSignature,
          'photo': await MultipartFile.fromFile(
            draft.photoPath,
            filename: 'offline_report_${draft.id}.jpg',
          ),
        });

        final response = await _apiService.submitReport(formData);
        if (response.statusCode == 200 || response.statusCode == 201) {
          await deleteDraft(draft.id);
          syncedCount++;
        }
      } catch (e) {
        final failedDraft = draft.copyWith(
          status: 'failed',
          lastError: e.toString(),
          retryCount: draft.retryCount + 1,
        );
        await saveDraft(failedDraft);
      }
    }

    return syncedCount;
  }

  void dispose() {
    _connectivitySubscription?.cancel();
  }
}
