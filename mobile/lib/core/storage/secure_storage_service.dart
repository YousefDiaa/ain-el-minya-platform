import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../config/app_constants.dart';

final secureStorageServiceProvider = Provider<SecureStorageService>((ref) {
  return SecureStorageService(const FlutterSecureStorage());
});

class SecureStorageService {
  final FlutterSecureStorage _storage;

  SecureStorageService(this._storage);

  Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await _storage.write(key: AppConstants.secureTokenKey, value: accessToken);
    await _storage.write(key: AppConstants.secureRefreshTokenKey, value: refreshToken);
  }

  Future<String?> getAccessToken() async {
    return _storage.read(key: AppConstants.secureTokenKey);
  }

  Future<String?> getRefreshToken() async {
    return _storage.read(key: AppConstants.secureRefreshTokenKey);
  }

  Future<void> clearTokens() async {
    await _storage.delete(key: AppConstants.secureTokenKey);
    await _storage.delete(key: AppConstants.secureRefreshTokenKey);
  }

  Future<void> saveUserProfile(Map<String, dynamic> userJson) async {
    await _storage.write(
      key: AppConstants.userProfileKey,
      value: jsonEncode(userJson),
    );
  }

  Future<Map<String, dynamic>?> getUserProfile() async {
    final raw = await _storage.read(key: AppConstants.userProfileKey);
    if (raw == null || raw.isEmpty) return null;
    try {
      return jsonDecode(raw) as Map<String, dynamic>;
    } catch (_) {
      return null;
    }
  }

  Future<void> clearAll() async {
    await _storage.deleteAll();
  }
}
