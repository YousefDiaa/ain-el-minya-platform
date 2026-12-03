// Live end-to-end proof for the offline queue.
//
// Run manually against the hosted API:
//   flutter test test/live_offline_sync_test.dart
//
// It builds a draft the way the app does (signed watermark, watermarked JPEG
// bytes stored in the draft) with a capture time three hours old, then calls the
// real OfflineQueueService.syncPendingDrafts() against the live API. The token in
// /tmp/tok.json must belong to a citizen account.
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:ain_el_minya_mobile/core/network/api_service.dart';
import 'package:ain_el_minya_mobile/core/utils/watermark_service.dart';
import 'package:ain_el_minya_mobile/features/report/data/models/offline_report_draft.dart';
import 'package:ain_el_minya_mobile/features/report/data/offline_queue_service.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';

void main() {
  test('A draft captured hours ago uploads by itself through the real queue',
      () async {
    final tokenJson =
        jsonDecode(File('/tmp/tok.json').readAsStringSync()) as Map<String, dynamic>;
    final accessToken = tokenJson['access_token'] as String;
    final userId = (tokenJson['user'] as Map<String, dynamic>)['id'] as String;

    final dio = Dio(BaseOptions(
      baseUrl: 'https://ain-el-minya-api.onrender.com/api/v1',
      connectTimeout: const Duration(seconds: 60),
      receiveTimeout: const Duration(seconds: 60),
      headers: {
        'Authorization': 'Bearer $accessToken',
        'Accept': 'application/json',
      },
    ));

    final dir = Directory.systemTemp.createTempSync('hive_live_');
    Hive.init(dir.path);
    final box = await Hive.openBox('offline_reports_box');

    final service = OfflineQueueService(ApiService(dio));

    // A capture from three hours ago: well past the old 10 minute window.
    final capturedAt = DateTime.now()
        .toUtc()
        .subtract(const Duration(hours: 3))
        .toIso8601String();
    final metadata = <String, dynamic>{
      'app_version': '1.0.0',
      'captured_at': capturedAt,
      'lat': '28.109885',
      'lng': '30.750301',
      'nonce': WatermarkService.generateSecureNonce(),
      'user_id': userId,
    };
    final signature = WatermarkService.computeSignature(metadata);
    final photoBytes = Uint8List.fromList(File('/tmp/rep.jpg').readAsBytesSync());

    final draft = OfflineReportDraft(
      id: 'live-offline-test-${DateTime.now().millisecondsSinceEpoch}',
      userId: userId,
      category: 'water',
      description:
          'بلاغ تجريبي لاختبار رفع البلاغ المحفوظ على الهاتف بعد ساعات من التقاط الصورة',
      lat: 28.109885,
      lng: 30.750301,
      address: 'شارع كورنيش النيل، المنيا',
      district: 'حي جنوب',
      photoBytes: photoBytes,
      photoMetadata: metadata,
      photoSignature: signature,
      createdAt: capturedAt,
    );

    await service.saveDraft(draft);
    expect(service.getAllDrafts().length, 1);

    final result = await service.syncPendingDrafts();
    // ignore: avoid_print
    print('SYNC RESULT uploaded=${result.uploaded} failed=${result.failed} '
        'waiting=${result.waiting}');
    // ignore: avoid_print
    print('DRAFTS LEFT ${service.getAllDrafts().length}');

    for (final d in service.getAllDrafts()) {
      // ignore: avoid_print
      print('DRAFT ${d.status} :: ${d.lastError}');
    }

    expect(result.uploaded, 1, reason: 'the old capture must upload');
    expect(service.getAllDrafts(), isEmpty);

    await box.close();
  },
      skip: Platform.environment['LIVE_API_TEST'] == null
          ? 'Live API test. Run with LIVE_API_TEST=1 and --dart-define=WATERMARK_SECRET=...'
          : false,
      timeout: const Timeout(Duration(minutes: 5)));
}
