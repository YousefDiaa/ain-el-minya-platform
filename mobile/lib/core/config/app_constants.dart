/// Core application constants for Ain El Minya mobile app.
class AppConstants {
  AppConstants._();

  static const String appNameAr = 'عين المنيا';
  static const String appNameEn = 'Ain El Minya';
  static const String appVersion = '1.0.0';

  // Shared secret for HMAC-SHA256 digital watermark signing. It must match the
  // backend's WATERMARK_SECRET. The deployed value is supplied at build time:
  //   flutter build apk --dart-define=WATERMARK_SECRET=<value>
  // The fallback below is the local development default, so a build without the
  // define only verifies against a backend that still uses that default.
  static const String _watermarkSecretDefault =
      'ain_el_minya_watermark_secret_32char_key!';
  static const String _watermarkSecretFromEnv =
      String.fromEnvironment('WATERMARK_SECRET');
  static const String watermarkSecret =
      _watermarkSecretFromEnv == '' ? _watermarkSecretDefault : _watermarkSecretFromEnv;
  // Offline reports may be uploaded long after capture, so there is no maximum
  // age on the client either. Only a future timestamp beyond clock tolerance is
  // treated as invalid.
  static const int watermarkFutureToleranceSeconds = 300;

  // El Minya Governorate Geographic Bounding Box
  static const double minLat = 27.5;
  static const double maxLat = 29.0;
  static const double minLng = 30.0;
  static const double maxLng = 31.5;

  // Pin-to-photo coordinate tolerance (~111m)
  static const double coordinateTolerance = 0.001;

  // Default Center Coordinate (El Minya City Center)
  static const double defaultLat = 28.109883;
  static const double defaultLng = 30.750301;
  static const double defaultZoom = 13.0;

  // Storage Box and Key Names
  static const String offlineDraftsBox = 'offline_reports_box';
  static const String secureTokenKey = 'access_token';
  static const String secureRefreshTokenKey = 'refresh_token';
  static const String userProfileKey = 'user_profile_data';

  // Validation rules
  static const int minDescriptionLength = 20;
  static const int otpLength = 6;
  static const int otpTimeoutSeconds = 300;

  // Categories Keys
  static const String categoryGarbage = 'garbage';
  static const String categoryRoad = 'road';
  static const String categoryLighting = 'lighting';
  static const String categoryWater = 'water';
  static const String categoryOther = 'other';

  static const List<String> allCategories = [
    categoryGarbage,
    categoryRoad,
    categoryLighting,
    categoryWater,
    categoryOther,
  ];
}
