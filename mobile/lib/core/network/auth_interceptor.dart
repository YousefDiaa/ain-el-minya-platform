import 'package:dio/dio.dart';
import '../storage/secure_storage_service.dart';
import '../config/api_config.dart';

/// Interceptor that attaches JWT Bearer token and automatically refreshes on 401.
class AuthInterceptor extends QueuedInterceptor {
  final SecureStorageService _storage;
  final Dio _dio;

  AuthInterceptor(this._storage, this._dio);

  @override
  Future<void> onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    final token = await _storage.getAccessToken();
    if (token != null && token.isNotEmpty) {
      options.headers['Authorization'] = 'Bearer $token';
    }
    options.headers['Accept'] = 'application/json';
    return handler.next(options);
  }

  @override
  Future<void> onError(
    DioException err,
    ErrorInterceptorHandler handler,
  ) async {
    if (err.response?.statusCode == 401 &&
        !err.requestOptions.path.contains(ApiConfig.refreshToken) &&
        !err.requestOptions.path.contains(ApiConfig.verifyOtp)) {
      final refreshToken = await _storage.getRefreshToken();
      if (refreshToken != null && refreshToken.isNotEmpty) {
        try {
          final refreshDio = Dio(
            BaseOptions(
              baseUrl: ApiConfig.baseUrl,
              connectTimeout: ApiConfig.connectTimeout,
              receiveTimeout: ApiConfig.receiveTimeout,
            ),
          );
          final response = await refreshDio.post(
            ApiConfig.refreshToken,
            data: {'refresh_token': refreshToken},
          );

          if (response.statusCode == 200 && response.data != null) {
            final data = response.data as Map<String, dynamic>;
            final newAccess = data['access_token'] as String;
            final newRefresh = (data['refresh_token'] as String?) ?? refreshToken;

            await _storage.saveTokens(
              accessToken: newAccess,
              refreshToken: newRefresh,
            );

            // Replay original request
            final options = err.requestOptions;
            options.headers['Authorization'] = 'Bearer $newAccess';

            final retryResponse = await _dio.fetch(options);
            return handler.resolve(retryResponse);
          }
        } catch (_) {
          await _storage.clearTokens();
        }
      }
    }
    return handler.next(err);
  }
}
