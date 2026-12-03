import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../features/auth/presentation/otp_verify_screen.dart';
import '../../features/auth/presentation/phone_login_screen.dart';
import '../../features/auth/presentation/signup_details_screen.dart';
import '../../features/auth/providers/auth_provider.dart';
import '../../features/home/presentation/home_shell_screen.dart';
import '../../features/map/presentation/public_map_screen.dart';
import '../../features/my_reports/presentation/my_reports_screen.dart';
import '../../features/my_reports/presentation/report_detail_screen.dart';
import '../../features/notifications/presentation/notifications_screen.dart';
import '../../features/profile/presentation/profile_screen.dart';
import '../../features/report/data/models/report_model.dart';
import '../../features/report/presentation/camera_screen.dart';
import '../../features/report/presentation/location_picker_screen.dart';
import '../../features/report/presentation/report_form_screen.dart';
import '../../features/report/presentation/report_success_screen.dart';
import '../utils/watermark_service.dart';
import 'route_paths.dart';

/// Stable router notifier that only triggers redirect when auth state actually changes
class RouterNotifier extends ChangeNotifier {
  final Ref _ref;

  RouterNotifier(this._ref) {
    _ref.listen<bool>(
      authStateProvider.select((s) => s.isAuthenticated),
      (_, __) => notifyListeners(),
    );
  }

  bool get isAuthenticated => _ref.read(authStateProvider).isAuthenticated;
}

final routerNotifierProvider = Provider<RouterNotifier>((ref) {
  return RouterNotifier(ref);
});

final routerProvider = Provider<GoRouter>((ref) {
  final notifier = ref.watch(routerNotifierProvider);

  return GoRouter(
    initialLocation: RoutePaths.map,
    refreshListenable: notifier,
    redirect: (context, state) {
      final isAuth = notifier.isAuthenticated;
      final currentLoc = state.matchedLocation;

      final isAuthRoute = currentLoc == RoutePaths.login ||
          currentLoc == RoutePaths.otp ||
          currentLoc == RoutePaths.signup;

      // Protected routes requiring authentication
      final isProtectedRoute = currentLoc.startsWith('/report') ||
          currentLoc.startsWith('/my-reports') ||
          currentLoc.startsWith('/notifications') ||
          currentLoc == RoutePaths.profile;

      if (!isAuth && isProtectedRoute) {
        return RoutePaths.login;
      }

      if (isAuth && isAuthRoute) {
        return RoutePaths.map;
      }

      return null;
    },
    routes: [
      GoRoute(
        path: RoutePaths.login,
        builder: (context, state) => const PhoneLoginScreen(),
      ),
      GoRoute(
        path: RoutePaths.signup,
        builder: (context, state) {
          final phone = (state.extra as String?) ??
              state.uri.queryParameters['phone'] ??
              '';
          return SignupDetailsScreen(phone: phone);
        },
      ),
      GoRoute(
        path: RoutePaths.otp,
        builder: (context, state) {
          final phone = (state.extra as String?) ??
              state.uri.queryParameters['phone'] ??
              '';
          return OtpVerifyScreen(phone: phone);
        },
      ),
      ShellRoute(
        builder: (context, state, child) => HomeShellScreen(child: child),
        routes: [
          GoRoute(
            path: RoutePaths.map,
            builder: (context, state) => const PublicMapScreen(),
          ),
          GoRoute(
            path: RoutePaths.myReports,
            builder: (context, state) => const MyReportsScreen(),
          ),
          GoRoute(
            path: RoutePaths.notifications,
            builder: (context, state) => const NotificationsScreen(),
          ),
          GoRoute(
            path: RoutePaths.profile,
            builder: (context, state) => const ProfileScreen(),
          ),
        ],
      ),
      GoRoute(
        path: RoutePaths.reportCamera,
        builder: (context, state) => const CameraScreen(),
      ),
      GoRoute(
        path: RoutePaths.reportForm,
        builder: (context, state) {
          final photo = state.extra as WatermarkedPhoto?;
          return ReportFormScreen(initialPhoto: photo);
        },
      ),
      GoRoute(
        path: RoutePaths.reportLocation,
        builder: (context, state) => const LocationPickerScreen(),
      ),
      GoRoute(
        path: RoutePaths.reportSuccess,
        builder: (context, state) {
          final report = state.extra as ReportModel? ??
              ReportModel(
                id: 'unknown',
                reportNumber: 'MNY-2026-00000',
                description: '',
                category: 'other',
                status: 'submitted',
                priority: 'medium',
                lat: 28.109883,
                lng: 30.750301,
                createdAt: DateTime.now().toIso8601String(),
              );
          return ReportSuccessScreen(report: report);
        },
      ),
      GoRoute(
        path: '/my-reports/:id',
        builder: (context, state) {
          final id = state.pathParameters['id'] ?? '';
          return ReportDetailScreen(reportId: id);
        },
      ),
    ],
  );
});
