import '../config/app_constants.dart';

/// Geographic bounds validator strictly enforcing El Minya Governorate coordinates.
/// Latitude: 27.5 <= lat <= 29.0
/// Longitude: 30.0 <= lng <= 31.5
class GeoBoundsValidator {
  GeoBoundsValidator._();

  static const double minLat = AppConstants.minLat;
  static const double maxLat = AppConstants.maxLat;
  static const double minLng = AppConstants.minLng;
  static const double maxLng = AppConstants.maxLng;

  /// Returns true if coordinates are inside El Minya bounds.
  static bool isWithinElMinya(double lat, double lng) {
    return lat >= minLat && lat <= maxLat && lng >= minLng && lng <= maxLng;
  }

  /// Returns localized error message if outside bounds, or null if valid.
  static String? validate(double lat, double lng, {bool isArabic = true}) {
    if (!isWithinElMinya(lat, lng)) {
      return isArabic
          ? 'الموقع خارج النطاق الجغرافي لمحافظة المنيا (خط عرض $minLat - $maxLat، خط طول $minLng - $maxLng)'
          : 'Location is outside El Minya Governorate bounds (Lat $minLat - $maxLat, Lng $minLng - $maxLng)';
    }
    return null;
  }
}
