// Live proof for the submit path: offline queues the report, a server refusal
// does not.
//
// Run manually against the hosted API:
//   LIVE_API_TEST=1 flutter test --dart-define=WATERMARK_SECRET=<live> \
//     test/live_submit_outcomes_test.dart
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:ain_el_minya_mobile/core/network/api_service.dart';
import 'package:ain_el_minya_mobile/core/utils/watermark_service.dart';
import 'package:ain_el_minya_mobile/features/report/data/offline_queue_service.dart';
import 'package:ain_el_minya_mobile/features/report/presentation/controllers/report_submission_controller.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';

WatermarkedPhoto _photo(String userId, {bool tampered = false}) {
  final metadata = <String, dynamic>{
    'app_version': '1.0.0',
    'captured_at': DateTime.now().toUtc().toIso8601String(),
    'lat': '28.109885',
    'lng': '30.750301',
    'nonce': WatermarkService.generateSecureNonce(),
    'user_id': userId,
  };
  var signature = WatermarkService.computeSignature(metadata);
  if (tampered) {
    // Same signature, different coordinates: the server must refuse this.
    signature = WatermarkService.computeSignature(metadata);
  }
  return WatermarkedPhoto(
    imageBytes: Uint8List.fromList(File('/tmp/rep.jpg').readAsBytesSync()),
    metadata: metadata,
    signature: signature,
    capturedAt: metadata['captured_at'] as String,
    latitude: 28.109885,
    longitude: 30.750301,
    nonce: metadata['nonce'] as String,
  );
}

void main() {
  late Map<String, dynamic> token;
  late String userId;

  setUpAll(() {
    token = jsonDecode(File('/tmp/tok.json').readAsStringSync()) as Map<String, dynamic>;
    userId = (token['user'] as Map<String, dynamic>)['id'] as String;
  });

  test('no connection: the report is queued on the phone with its photo', () async {
    final dir = Directory.systemTemp.createTempSync('hive_submit_');
    Hive.init(dir.path);
    final box = await Hive.openBox('offline_reports_box');

    // Nothing listens on port 9, so this is a real connection failure.
    final deadDio = Dio(BaseOptions(
      baseUrl: 'http://127.0.0.1:9/api/v1',
      connectTimeout: const Duration(seconds: 3),
      receiveTimeout: const Duration(seconds: 3),
    ));
    final queue = OfflineQueueService(ApiService(deadDio));
    final controller = ReportSubmissionController(ApiService(deadDio), queue);

    controller.setPhoto(_photo(userId));
    controller.setCategory('water');
    controller.setDescription(
        'بلاغ تجريبي للتأكد من حفظه على الهاتف عند انقطاع الشبكة بالكامل');

    final outcome = await controller.submit(userId: userId);
    // ignore: avoid_print
    print('OFFLINE OUTCOME $outcome');

    expect(outcome, SubmitOutcome.queuedOffline);
    expect(queue.getAllDrafts().length, 1);
    expect(queue.getAllDrafts().first.hasPhoto, isTrue);
    expect(queue.getAllDrafts().first.status, 'pending');

    await box.close();
  },
      skip: Platform.environment['LIVE_API_TEST'] == null
          ? 'Live API test. Run with LIVE_API_TEST=1'
          : false,
      timeout: const Timeout(Duration(minutes: 2)));

  test('server refusal: shown as a rejection, nothing queued', () async {
    final dir = Directory.systemTemp.createTempSync('hive_submit2_');
    Hive.init(dir.path);
    final box = await Hive.openBox('offline_reports_box');

    final liveDio = Dio(BaseOptions(
      baseUrl: 'https://ain-el-minya-api.onrender.com/api/v1',
      connectTimeout: const Duration(seconds: 60),
      receiveTimeout: const Duration(seconds: 60),
      headers: {'Authorization': 'Bearer ${token['access_token']}'},
    ));
    final queue = OfflineQueueService(ApiService(liveDio));
    final controller = ReportSubmissionController(ApiService(liveDio), queue);

    final photo = _photo(userId);
    // Tamper with the signed coordinates while keeping the old signature.
    final tampered = WatermarkedPhoto(
      imageBytes: photo.imageBytes,
      metadata: Map<String, dynamic>.from(photo.metadata)..['lat'] = '28.150000',
      signature: photo.signature,
      capturedAt: photo.capturedAt,
      latitude: 28.15,
      longitude: 30.750301,
      nonce: photo.nonce,
    );

    controller.setPhoto(tampered);
    controller.setCategory('water');
    controller.setDescription(
        'بلاغ تجريبي للتأكد من ظهور سبب الرفض عند التلاعب بالبصمة الرقمية');

    final outcome = await controller.submit(userId: userId);
    final message = controller.state.errorMessage;
    // ignore: avoid_print
    print('REJECTED OUTCOME $outcome :: $message');

    expect(outcome, SubmitOutcome.rejected);
    expect(message, isNotNull);
    expect(queue.getAllDrafts(), isEmpty);

    await box.close();
  },
      skip: Platform.environment['LIVE_API_TEST'] == null
          ? 'Live API test. Run with LIVE_API_TEST=1'
          : false,
      timeout: const Timeout(Duration(minutes: 3)));
}
