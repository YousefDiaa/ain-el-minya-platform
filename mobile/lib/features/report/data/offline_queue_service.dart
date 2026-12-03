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

/// Result of one pass over the drafts stored on the phone.
class OfflineSyncResult {
  /// Reports the server accepted.
  final int uploaded;

  /// Reports the server refused; they stay listed with the reason it gave.
  final int failed;

  /// Reports still waiting for a connection (or for the session to be restored).
  final int waiting;

  const OfflineSyncResult({this.uploaded = 0, this.failed = 0, this.waiting = 0});

  int get total => uploaded + failed + waiting;
}

/// True when the request never reached the API, or the session/rate limit got in
/// the way, so the report should stay queued and be retried later. A refusal by
/// the server (422, 500, ...) is not retryable and must be shown to the user.
bool isRetryableFailure(DioException e) {
  switch (e.type) {
    case DioExceptionType.connectionTimeout:
    case DioExceptionType.sendTimeout:
    case DioExceptionType.receiveTimeout:
    case DioExceptionType.connectionError:
    case DioExceptionType.unknown:
      return true;
    case DioExceptionType.cancel:
    case DioExceptionType.badCertificate:
    case DioExceptionType.transformTimeout:
      return false;
    case DioExceptionType.badResponse:
      final code = e.response?.statusCode ?? 0;
      return code == 401 || code == 408 || code == 429;
  }
}

/// The server's own reason for refusing a report, in Arabic when it gives one.
String describeServerRejection(DioException e) {
  final data = e.response?.data;
  if (data is Map) {
    final detail = data['detail'];
    if (detail is Map) {
      final ar = detail['message_ar'];
      if (ar is String && ar.trim().isNotEmpty) return ar;
      final en = detail['message_en'];
      if (en is String && en.trim().isNotEmpty) return en;
      final code = detail['code'];
      if (code is String && code.isNotEmpty) return 'رفض الخادم البلاغ ($code)';
    }
    if (detail is String && detail.trim().isNotEmpty) return detail;
    final message = data['message'];
    if (message is String && message.trim().isNotEmpty) return message;
  }
  final code = e.response?.statusCode;
  return code == null
      ? 'رفض الخادم البلاغ دون إيضاح السبب'
      : 'رفض الخادم البلاغ (رمز $code)';
}

class OfflineQueueService {
  final ApiService _apiService;
  Box<dynamic>? _box;
  StreamSubscription<List<ConnectivityResult>>? _connectivitySubscription;
  bool _syncing = false;

  OfflineQueueService(this._apiService);

  Future<void> init() async {
    if (!Hive.isBoxOpen(AppConstants.offlineDraftsBox)) {
      _box = await Hive.openBox(AppConstants.offlineDraftsBox);
    } else {
      _box = Hive.box(AppConstants.offlineDraftsBox);
    }

    _listenConnectivity();

    // The app may have been closed when the connection came back, so try once
    // at startup. Failures here are silent: the drafts stay listed either way.
    try {
      final results = await Connectivity().checkConnectivity();
      if (results.any((r) => r != ConnectivityResult.none)) {
        unawaited(syncPendingDrafts());
      }
    } catch (_) {
      // Connectivity plugin unavailable: the listener and manual button remain.
    }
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
    list.sort((a, b) => a.createdAt.compareTo(b.createdAt));
    return list;
  }

  int get pendingCount => getAllDrafts().length;

  Future<void> deleteDraft(String id) async {
    await _safeBox.delete(id);
  }

  Future<void> clearAllDrafts() async {
    await _safeBox.clear();
  }

  /// Uploads every draft on the phone. Drafts are never dropped for age: one
  /// waits as long as it takes for a connection to come back.
  Future<OfflineSyncResult> syncPendingDrafts() async {
    if (_syncing) return const OfflineSyncResult();
    _syncing = true;

    var uploaded = 0;
    var failed = 0;
    var waiting = 0;

    try {
      final drafts = getAllDrafts();

      for (final draft in drafts) {
        if (!draft.hasPhoto) {
          await saveDraft(draft.copyWith(
            status: 'failed',
            lastError: 'الصورة المحفوظة غير متوفرة. يرجى إعادة التصوير.',
            retryCount: draft.retryCount + 1,
          ));
          failed++;
          continue;
        }

        try {
          await saveDraft(draft.copyWith(status: 'syncing', clearError: true));

          final formData = FormData.fromMap({
            'description': draft.description,
            'category': draft.category,
            'lat': draft.lat,
            'lng': draft.lng,
            if (draft.address != null && draft.address!.isNotEmpty) 'address': draft.address,
            if (draft.district != null && draft.district!.isNotEmpty) 'district': draft.district,
            'photo_metadata': WatermarkService.canonicalJson(draft.photoMetadata),
            'photo_signature': draft.photoSignature,
            'photo': MultipartFile.fromBytes(
              draft.photoBytes!,
              filename: 'offline_report_${draft.id}.jpg',
            ),
          });

          final response = await _apiService.submitReport(formData);
          if (response.statusCode == 200 || response.statusCode == 201) {
            await deleteDraft(draft.id);
            uploaded++;
          } else {
            await saveDraft(draft.copyWith(
              status: 'failed',
              lastError: 'رفض الخادم البلاغ (رمز ${response.statusCode})',
              retryCount: draft.retryCount + 1,
            ));
            failed++;
          }
        } on DioException catch (e) {
          if (isRetryableFailure(e)) {
            await saveDraft(draft.copyWith(status: 'pending', clearError: true));
            waiting++;
          } else {
            await saveDraft(draft.copyWith(
              status: 'failed',
              lastError: describeServerRejection(e),
              retryCount: draft.retryCount + 1,
            ));
            failed++;
          }
        } catch (e) {
          await saveDraft(draft.copyWith(
            status: 'failed',
            lastError: e.toString(),
            retryCount: draft.retryCount + 1,
          ));
          failed++;
        }
      }
    } finally {
      _syncing = false;
    }

    return OfflineSyncResult(uploaded: uploaded, failed: failed, waiting: waiting);
  }

  void dispose() {
    _connectivitySubscription?.cancel();
  }
}
