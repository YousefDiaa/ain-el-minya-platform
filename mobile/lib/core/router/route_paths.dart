/// Route path definitions for Ain El Minya.
class RoutePaths {
  RoutePaths._();

  static const String login = '/login';
  static const String otp = '/otp';
  static const String signup = '/signup';

  // Main shell tabs
  static const String map = '/map';
  static const String myReports = '/my-reports';
  static const String notifications = '/notifications';
  static const String profile = '/profile';

  // Report submission flow
  static const String reportCamera = '/report/camera';
  static const String reportForm = '/report/form';
  static const String reportLocation = '/report/location';
  static const String reportSuccess = '/report/success';

  // Parameterized routes
  static String reportDetail(String id) => '/my-reports/$id';
}
