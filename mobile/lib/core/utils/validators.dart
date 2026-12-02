import '../config/app_constants.dart';
import 'geo_bounds_validator.dart';

/// Form and data validation rules for Ain El Minya mobile app.
class Validators {
  Validators._();

  static const double minLat = AppConstants.minLat;
  static const double maxLat = AppConstants.maxLat;
  static const double minLng = AppConstants.minLng;
  static const double maxLng = AppConstants.maxLng;
  static const double coordinateTolerance = AppConstants.coordinateTolerance;

  static const List<String> validCategories = AppConstants.allCategories;

  static bool isWithinElMinya(double lat, double lng) {
    return GeoBoundsValidator.isWithinElMinya(lat, lng);
  }

  static bool isCoordinateWithinTolerance(
    double photoLat,
    double photoLng,
    double pinLat,
    double pinLng,
  ) {
    const double epsilon = 1e-6;
    return (photoLat - pinLat).abs() <= (coordinateTolerance + epsilon) &&
        (photoLng - pinLng).abs() <= (coordinateTolerance + epsilon);
  }

  static String? validateDescription(String? value, {bool isArabic = true}) {
    if (value == null || value.trim().isEmpty) {
      return isArabic ? 'يرجى كتابة وصف المشكلة' : 'Please provide an issue description';
    }
    final trimmedLength = value.trim().length;
    if (trimmedLength < AppConstants.minDescriptionLength) {
      final remaining = AppConstants.minDescriptionLength - trimmedLength;
      return isArabic
          ? 'يجب ألا يقل الوصف عن 20 حرفاً (المتبقي: $remaining)'
          : 'Description must be at least 20 characters ($remaining remaining)';
    }
    return null;
  }

  static String? validateCategory(String? value, {bool isArabic = true}) {
    if (value == null || !validCategories.contains(value.trim().toLowerCase())) {
      return isArabic ? 'يرجى اختيار فئة صالحة للبلاغ' : 'Please select a valid report category';
    }
    return null;
  }

  static String? validateEgyptianPhone(String? value, {bool isArabic = true}) {
    if (value == null || value.trim().isEmpty) {
      return isArabic ? 'يرجى إدخال رقم الهاتف المحمول' : 'Please enter your mobile phone number';
    }
    final clean = value.trim().replaceAll(' ', '');
    // Supports 010..., 011..., 012..., 015..., +201..., 00201...
    final regex = RegExp(r'^(?:\+20|0020|0)?1[0125]\d{8}$');
    if (!regex.hasMatch(clean)) {
      return isArabic
          ? 'رقم هاتف غير صالح (مثال: 01012345678)'
          : 'Invalid Egyptian phone number (e.g. 01012345678)';
    }
    return null;
  }

  static String? validateOtp(String? value, {bool isArabic = true}) {
    if (value == null ||
        value.trim().length != AppConstants.otpLength ||
        int.tryParse(value.trim()) == null) {
      return isArabic
          ? 'رمز التحقق يجب أن يتكون من 6 أرقام'
          : 'Verification code must be 6 numeric digits';
    }
    return null;
  }
}
