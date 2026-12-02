import 'package:flutter/foundation.dart';

/// API configuration and endpoints matching backend routes.
class ApiConfig {
  ApiConfig._();

  static String get baseUrl {
    const fromEnv = String.fromEnvironment('API_BASE_URL');
    if (fromEnv.isNotEmpty) return fromEnv;

    // On Web (Chrome) and Windows, localhost points directly to the running backend
    if (kIsWeb || defaultTargetPlatform == TargetPlatform.windows) {
      return 'http://localhost:8000/api/v1';
    }

    // Android emulator uses 10.0.2.2 to access host PC's localhost
    return 'http://10.0.2.2:8000/api/v1';
  }

  static String formatPhotoUrl(String? url) {
    if (url == null || url.isEmpty) return '';
    if (url.startsWith('http://') || url.startsWith('https://')) return url;
    final base = baseUrl.replaceAll('/api/v1', '');
    return '$base${url.startsWith('/') ? '' : '/'}$url';
  }

  static const Duration connectTimeout = Duration(seconds: 15);
  static const Duration receiveTimeout = Duration(seconds: 30);
  static const Duration sendTimeout = Duration(seconds: 60);

  // Authentication endpoints
  static const String requestOtp = '/auth/request-otp';
  static const String verifyOtp = '/auth/verify-otp';
  static const String refreshToken = '/auth/refresh';
  static const String logout = '/auth/logout';

  // User endpoints
  static const String userProfile = '/users/me';

  // Reports endpoints
  static const String reports = '/reports';
  static String reportDetail(String id) => '/reports/$id';
  static String reportUpvote(String id) => '/reports/$id/upvote';
  static const String publicMap = '/reports/map';

  // Categories endpoints
  static const String categories = '/categories';

  // Notifications endpoints
  static const String notifications = '/notifications';
  static String markNotificationRead(String id) => '/notifications/$id/read';
}
