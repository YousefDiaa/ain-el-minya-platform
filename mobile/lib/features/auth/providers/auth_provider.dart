import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/network/api_service.dart';
import '../../../core/storage/secure_storage_service.dart';
import '../models/user_model.dart';

class AuthState {
  final bool isLoading;
  final bool isAuthenticated;
  final UserModel? user;
  final String? errorMessage;

  const AuthState({
    this.isLoading = false,
    this.isAuthenticated = false,
    this.user,
    this.errorMessage,
  });

  AuthState copyWith({
    bool? isLoading,
    bool? isAuthenticated,
    UserModel? user,
    String? errorMessage,
  }) {
    return AuthState(
      isLoading: isLoading ?? this.isLoading,
      isAuthenticated: isAuthenticated ?? this.isAuthenticated,
      user: user ?? this.user,
      errorMessage: errorMessage,
    );
  }
}

final authStateProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  final storageService = ref.watch(secureStorageServiceProvider);
  return AuthNotifier(apiService, storageService);
});

class AuthNotifier extends StateNotifier<AuthState> {
  final ApiService _apiService;
  final SecureStorageService _storageService;

  AuthNotifier(this._apiService, this._storageService) : super(const AuthState()) {
    checkInitialAuth();
  }

  Future<void> checkInitialAuth() async {
    final token = await _storageService.getAccessToken();
    if (token != null && token.isNotEmpty) {
      final savedUser = await _storageService.getUserProfile();
      if (savedUser != null) {
        state = state.copyWith(
          isAuthenticated: true,
          user: UserModel.fromJson(savedUser),
        );
      } else {
        await refreshCurrentUser();
      }
    }
  }

  Future<bool> requestOtp(String phone) async {
    state = state.copyWith(isLoading: true, errorMessage: null);
    try {
      final response = await _apiService.requestOtp(phone);
      state = state.copyWith(isLoading: false);
      return response.statusCode == 200;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: 'فشل إرسال رمز التحقق: $e',
      );
      return false;
    }
  }

  Future<bool> verifyOtp(String phone, String code) async {
    state = state.copyWith(isLoading: true, errorMessage: null);
    try {
      final response = await _apiService.verifyOtp(phone, code);
      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final access = data['access_token'] as String;
        final refresh = (data['refresh_token'] as String?) ?? '';
        final userJson = data['user'] as Map<String, dynamic>? ?? {};

        await _storageService.saveTokens(
          accessToken: access,
          refreshToken: refresh,
        );
        await _storageService.saveUserProfile(userJson);

        final userObj = UserModel.fromJson(userJson);
        state = state.copyWith(
          isLoading: false,
          isAuthenticated: true,
          user: userObj,
        );
        return true;
      }
      state = state.copyWith(
        isLoading: false,
        errorMessage: 'فشل التحقق من الرمز',
      );
      return false;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: 'خطأ أثناء التحقق: $e',
      );
      return false;
    }
  }

  Future<void> refreshCurrentUser() async {
    try {
      final response = await _apiService.getCurrentUser();
      if (response.statusCode == 200 && response.data != null) {
        final user = UserModel.fromJson(response.data as Map<String, dynamic>);
        await _storageService.saveUserProfile(user.toJson());
        state = state.copyWith(isAuthenticated: true, user: user);
      }
    } catch (_) {
      // Offline fallback: keep existing user if cached
    }
  }

  Future<void> logout() async {
    try {
      await _apiService.logout();
    } catch (_) {}
    await _storageService.clearAll();
    state = const AuthState();
  }
}
