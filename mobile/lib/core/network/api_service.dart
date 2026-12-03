import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../config/api_config.dart';
import 'dio_client.dart';

final apiServiceProvider = Provider<ApiService>((ref) {
  final dio = ref.watch(dioClientProvider);
  return ApiService(dio);
});

class ApiService {
  final Dio _dio;

  ApiService(this._dio);

  // Authentication
  Future<Response<dynamic>> requestOtp(String phone) async {
    return _dio.post(ApiConfig.requestOtp, data: {'phone': phone});
  }

  Future<Response<dynamic>> verifyOtp(String phone, String code) async {
    return _dio.post(
      ApiConfig.verifyOtp,
      data: {'phone': phone, 'code': code},
    );
  }

  Future<Response<dynamic>> register({
    required String registrationToken,
    required String nameAr,
    String? email,
  }) async {
    return _dio.post(
      ApiConfig.register,
      data: {
        'registration_token': registrationToken,
        'name_ar': nameAr,
        if (email != null && email.trim().isNotEmpty) 'email': email.trim(),
      },
    );
  }

  Future<Response<dynamic>> logout() async {
    return _dio.delete(ApiConfig.logout);
  }

  // Profile
  Future<Response<dynamic>> getCurrentUser() async {
    return _dio.get(ApiConfig.userProfile);
  }

  // Reports
  Future<Response<dynamic>> submitReport(FormData formData) async {
    return _dio.post(
      ApiConfig.reports,
      data: formData,
      options: Options(contentType: 'multipart/form-data'),
    );
  }

  Future<Response<dynamic>> getMyReports({
    String? status,
    String? category,
    int limit = 50,
    int offset = 0,
  }) async {
    final query = <String, dynamic>{
      'limit': limit,
      'offset': offset,
    };
    if (status != null && status.isNotEmpty) query['status'] = status;
    if (category != null && category.isNotEmpty) query['category'] = category;

    return _dio.get(ApiConfig.reports, queryParameters: query);
  }

  Future<Response<dynamic>> getReportDetail(String id) async {
    return _dio.get(ApiConfig.reportDetail(id));
  }

  Future<Response<dynamic>> upvoteReport(String id) async {
    return _dio.post(ApiConfig.reportUpvote(id));
  }

  // Public Map GeoJSON
  Future<Response<dynamic>> getPublicMapReports({
    String? category,
    String? status,
  }) async {
    final query = <String, dynamic>{};
    if (category != null && category.isNotEmpty) query['category'] = category;
    if (status != null && status.isNotEmpty) query['status'] = status;

    return _dio.get(ApiConfig.publicMap, queryParameters: query);
  }

  // Categories
  Future<Response<dynamic>> getCategories() async {
    return _dio.get(ApiConfig.categories);
  }

  // Notifications
  Future<Response<dynamic>> getNotifications() async {
    return _dio.get(ApiConfig.notifications);
  }

  Future<Response<dynamic>> markNotificationRead(String id) async {
    return _dio.patch(ApiConfig.markNotificationRead(id));
  }
}
