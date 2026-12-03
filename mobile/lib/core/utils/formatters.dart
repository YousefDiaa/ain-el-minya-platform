import 'package:intl/intl.dart';

/// Formatting utilities for phone numbers, dates, and geographic coordinates.
class Formatters {
  Formatters._();

  /// Normalizes an Egyptian phone number to E.164 standard (+201xxxxxxxxx).
  static String normalizePhone(String input) {
    String clean = input.replaceAll(RegExp(r'[\s\-\(\)]'), '');
    if (clean.startsWith('0020')) {
      clean = '+20${clean.substring(4)}';
    } else if (clean.startsWith('01')) {
      clean = '+20${clean.substring(1)}';
    } else if (clean.startsWith('20') && !clean.startsWith('+20')) {
      clean = '+$clean';
    }
    return clean;
  }

  /// Formats date and time into a readable localized format in local device time.
  static String formatDateTime(String? isoString, {bool isArabic = true}) {
    if (isoString == null || isoString.isEmpty) return '';
    try {
      String clean = isoString.trim();
      // If no timezone offset is present, treat as UTC so .toLocal() adds local offset (+2/+3 Egypt)
      if (!clean.endsWith('Z') && !clean.contains('+') && !RegExp(r'-\d{2}:\d{2}$').hasMatch(clean)) {
        clean = '${clean}Z';
      }
      final date = DateTime.parse(clean).toLocal();
      final formatter = DateFormat(
        'yyyy/MM/dd - hh:mm a',
        isArabic ? 'ar' : 'en',
      );
      return formatter.format(date);
    } catch (_) {
      return isoString;
    }
  }

  /// Formats date only (yyyy/MM/dd) in local device time.
  static String formatDate(String? isoString, {bool isArabic = true}) {
    if (isoString == null || isoString.isEmpty) return '';
    try {
      String clean = isoString.trim();
      if (!clean.endsWith('Z') && !clean.contains('+') && !RegExp(r'-\d{2}:\d{2}$').hasMatch(clean)) {
        clean = '${clean}Z';
      }
      final date = DateTime.parse(clean).toLocal();
      final formatter = DateFormat('yyyy/MM/dd', isArabic ? 'ar' : 'en');
      return formatter.format(date);
    } catch (_) {
      return isoString;
    }
  }


  /// Arabic date label in the design's voice: "٢ ديسمبر ٢٠٢٦".
  static String formatArabicDate(String? isoString) {
    if (isoString == null || isoString.isEmpty) return '';
    try {
      String clean = isoString.trim();
      if (!clean.endsWith('Z') && !clean.contains('+') && !RegExp(r'-\d{2}:\d{2}$').hasMatch(clean)) {
        clean = '${clean}Z';
      }
      final date = DateTime.parse(clean).toLocal();
      return DateFormat('d MMMM yyyy', 'ar').format(date);
    } catch (_) {
      return isoString;
    }
  }

  /// Formats geographic coordinates to 4 decimal places for UI display.
  static String formatCoordinates(double lat, double lng) {
    return '${lat.toStringAsFixed(4)}, ${lng.toStringAsFixed(4)}';
  }
}
