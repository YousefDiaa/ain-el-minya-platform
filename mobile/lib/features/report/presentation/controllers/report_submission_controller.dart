import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:uuid/uuid.dart';
import '../../../../core/network/api_service.dart';
import '../../../../core/utils/watermark_service.dart';
import '../../../../core/utils/validators.dart';
import '../../data/models/offline_report_draft.dart';
import '../../data/models/report_model.dart';
import '../../data/offline_queue_service.dart';

/// What happened to one submission attempt.
enum SubmitOutcome {
  /// The server accepted the report.
  success,

  /// No connection (or the session was being restored): the report is stored on
  /// the phone and will upload by itself when a connection comes back.
  queuedOffline,

  /// The server answered and refused the report. Nothing was stored.
  rejected,

  /// The form itself was not valid, so nothing was sent.
  invalid,
}

class ReportSubmissionState {
  final WatermarkedPhoto? watermarkedPhoto;
  final String category;
  final String description;
  final double confirmedLat;
  final double confirmedLng;
  final String? address;
  final String? district;
  final bool isSubmitting;
  final bool isOfflineSaved;
  final String? errorMessage;
  final ReportModel? submittedReport;

  const ReportSubmissionState({
    this.watermarkedPhoto,
    this.category = 'garbage',
    this.description = '',
    this.confirmedLat = 28.109883,
    this.confirmedLng = 30.750301,
    this.address,
    this.district,
    this.isSubmitting = false,
    this.isOfflineSaved = false,
    this.errorMessage,
    this.submittedReport,
  });

  ReportSubmissionState copyWith({
    WatermarkedPhoto? watermarkedPhoto,
    String? category,
    String? description,
    double? confirmedLat,
    double? confirmedLng,
    String? address,
    String? district,
    bool? isSubmitting,
    bool? isOfflineSaved,
    String? errorMessage,
    ReportModel? submittedReport,
  }) {
    return ReportSubmissionState(
      watermarkedPhoto: watermarkedPhoto ?? this.watermarkedPhoto,
      category: category ?? this.category,
      description: description ?? this.description,
      confirmedLat: confirmedLat ?? this.confirmedLat,
      confirmedLng: confirmedLng ?? this.confirmedLng,
      address: address ?? this.address,
      district: district ?? this.district,
      isSubmitting: isSubmitting ?? this.isSubmitting,
      isOfflineSaved: isOfflineSaved ?? this.isOfflineSaved,
      errorMessage: errorMessage,
      submittedReport: submittedReport ?? this.submittedReport,
    );
  }
}

final reportSubmissionControllerProvider = StateNotifierProvider<
    ReportSubmissionController, ReportSubmissionState>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  final offlineService = ref.watch(offlineQueueServiceProvider);
  return ReportSubmissionController(apiService, offlineService);
});

class ReportSubmissionController extends StateNotifier<ReportSubmissionState> {
  final ApiService _apiService;
  final OfflineQueueService _offlineService;

  ReportSubmissionController(this._apiService, this._offlineService)
      : super(const ReportSubmissionState());

  void reset() {
    state = const ReportSubmissionState();
  }

  void setPhoto(WatermarkedPhoto photo) {
    state = state.copyWith(
      watermarkedPhoto: photo,
      confirmedLat: photo.latitude,
      confirmedLng: photo.longitude,
    );
  }

  void setCategory(String category) {
    state = state.copyWith(category: category);
  }

  void setDescription(String description) {
    state = state.copyWith(description: description);
  }

  void setLocation(double lat, double lng) {
    state = state.copyWith(confirmedLat: lat, confirmedLng: lng);
  }

  void resetToPhotoLocation() {
    if (state.watermarkedPhoto != null) {
      state = state.copyWith(
        confirmedLat: state.watermarkedPhoto!.latitude,
        confirmedLng: state.watermarkedPhoto!.longitude,
      );
    }
  }

  void setAddressDetails({String? address, String? district}) {
    state = state.copyWith(address: address, district: district);
  }

  Future<SubmitOutcome> submit({required String userId}) async {
    final photo = state.watermarkedPhoto;
    if (photo == null) {
      state = state.copyWith(errorMessage: 'يرجى التقاط صورة المشكلة أولاً');
      return SubmitOutcome.invalid;
    }

    final descError = Validators.validateDescription(state.description);
    if (descError != null) {
      state = state.copyWith(errorMessage: descError);
      return SubmitOutcome.invalid;
    }

    // Verify distance tolerance between photo and confirmed pin (0.001 deg)
    if (!Validators.isCoordinateWithinTolerance(
      photo.latitude,
      photo.longitude,
      state.confirmedLat,
      state.confirmedLng,
    )) {
      state = state.copyWith(
        errorMessage: 'لا يمكن تحريك الدبوس لأكثر من 100 متر عن موقع التقاط الصورة',
      );
      return SubmitOutcome.invalid;
    }

    state = state.copyWith(isSubmitting: true, errorMessage: null);

    final sortedMetadata = WatermarkService.canonicalJson(photo.metadata);

    final formData = FormData.fromMap({
      'description': state.description.trim(),
      'category': state.category.trim().toLowerCase(),
      'lat': state.confirmedLat,
      'lng': state.confirmedLng,
      if (state.address != null && state.address!.isNotEmpty)
        'address': state.address,
      if (state.district != null && state.district!.isNotEmpty)
        'district': state.district,
      'photo_metadata': sortedMetadata,
      'photo_signature': photo.signature,
      'photo': MultipartFile.fromBytes(
        photo.imageBytes,
        filename: 'report_${DateTime.now().millisecondsSinceEpoch}.jpg',
      ),
    });

    try {
      final response = await _apiService.submitReport(formData);
      if (response.statusCode == 200 || response.statusCode == 201) {
        final report = ReportModel.fromJson(response.data as Map<String, dynamic>);
        state = state.copyWith(
          isSubmitting: false,
          submittedReport: report,
        );
        return SubmitOutcome.success;
      }

      // A non-2xx answer without an exception still means the server refused it.
      state = state.copyWith(
        isSubmitting: false,
        errorMessage: 'رفض الخادم البلاغ (رمز ${response.statusCode})',
      );
      return SubmitOutcome.rejected;
    } on DioException catch (e) {
      if (isRetryableFailure(e)) {
        // No connection: keep the report on the phone, photo bytes included.
        return _queueOffline(photo: photo, userId: userId);
      }

      // The server answered and refused it. Show its reason; never pretend the
      // report was saved when it was actually rejected.
      state = state.copyWith(
        isSubmitting: false,
        errorMessage: describeServerRejection(e),
      );
      return SubmitOutcome.rejected;
    } catch (e) {
      state = state.copyWith(
        isSubmitting: false,
        errorMessage: 'فشل إرسال البلاغ: $e',
      );
      return SubmitOutcome.rejected;
    }
  }

  /// Stores the report on the phone so it uploads when a connection returns.
  Future<SubmitOutcome> _queueOffline({
    required WatermarkedPhoto photo,
    required String userId,
  }) async {
    try {
      final draft = OfflineReportDraft(
        id: const Uuid().v4(),
        userId: userId,
        category: state.category.trim().toLowerCase(),
        description: state.description.trim(),
        lat: state.confirmedLat,
        lng: state.confirmedLng,
        address: state.address,
        district: state.district,
        photoBytes: photo.imageBytes,
        photoMetadata: photo.metadata,
        photoSignature: photo.signature,
        createdAt: DateTime.now().toUtc().toIso8601String(),
      );

      await _offlineService.saveDraft(draft);

      state = state.copyWith(
        isSubmitting: false,
        isOfflineSaved: true,
        errorMessage: null,
      );
      return SubmitOutcome.queuedOffline;
    } catch (vaultError) {
      state = state.copyWith(
        isSubmitting: false,
        errorMessage: 'فشل إرسال البلاغ وفشل الحفظ دون اتصال: $vaultError',
      );
      return SubmitOutcome.rejected;
    }
  }
}
