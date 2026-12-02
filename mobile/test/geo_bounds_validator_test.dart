import 'package:ain_el_minya_mobile/core/utils/geo_bounds_validator.dart';
import 'package:ain_el_minya_mobile/core/utils/validators.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Geographic Bounds Validator Tests (El Minya Governorate)', () {
    test('Accepts authentic El Minya centers and cities', () {
      // El Minya City Center
      expect(GeoBoundsValidator.isWithinElMinya(28.109883, 30.750301), isTrue);
      // Mallawi
      expect(GeoBoundsValidator.isWithinElMinya(27.7314, 30.8417), isTrue);
      // Samalut
      expect(GeoBoundsValidator.isWithinElMinya(28.3122, 30.7103), isTrue);
      // Beni Mazar
      expect(GeoBoundsValidator.isWithinElMinya(28.4961, 30.8003), isTrue);
      // Abu Qurqas
      expect(GeoBoundsValidator.isWithinElMinya(27.9300, 30.8386), isTrue);
      // Maghagha
      expect(GeoBoundsValidator.isWithinElMinya(28.6489, 30.8422), isTrue);
    });

    test('Accepts exact governorate boundary corners', () {
      expect(GeoBoundsValidator.isWithinElMinya(27.5, 30.0), isTrue);
      expect(GeoBoundsValidator.isWithinElMinya(29.0, 31.5), isTrue);
      expect(GeoBoundsValidator.isWithinElMinya(27.5, 31.5), isTrue);
      expect(GeoBoundsValidator.isWithinElMinya(29.0, 30.0), isTrue);
    });

    test('Rejects coordinates outside El Minya governorate', () {
      // Cairo
      expect(GeoBoundsValidator.isWithinElMinya(30.0444, 31.2357), isFalse);
      // Alexandria
      expect(GeoBoundsValidator.isWithinElMinya(31.2001, 29.9187), isFalse);
      // Aswan / Luxor
      expect(GeoBoundsValidator.isWithinElMinya(24.0889, 32.8998), isFalse);
      // Just north of max lat (29.001)
      expect(GeoBoundsValidator.isWithinElMinya(29.001, 30.75), isFalse);
      // Just south of min lat (27.499)
      expect(GeoBoundsValidator.isWithinElMinya(27.499, 30.75), isFalse);
      // Just west of min lng (29.999)
      expect(GeoBoundsValidator.isWithinElMinya(28.10, 29.999), isFalse);
      // Just east of max lng (31.501)
      expect(GeoBoundsValidator.isWithinElMinya(28.10, 31.501), isFalse);
      // Negative / South pole
      expect(GeoBoundsValidator.isWithinElMinya(-28.10, 30.75), isFalse);
    });

    test('Provides localized error messages', () {
      final errorAr = GeoBoundsValidator.validate(30.0, 31.0, isArabic: true);
      final errorEn = GeoBoundsValidator.validate(30.0, 31.0, isArabic: false);
      final valid = GeoBoundsValidator.validate(28.109883, 30.750301);

      expect(errorAr, contains('الموقع خارج النطاق الجغرافي'));
      expect(errorEn, contains('outside El Minya Governorate bounds'));
      expect(valid, isNull);
    });

    test('Enforces pin-to-photo coordinate tolerance of 0.001 degrees (~111m)', () {
      const photoLat = 28.109885;
      const photoLng = 30.750301;

      // Small nudge (< 0.001 deg)
      expect(
        Validators.isCoordinateWithinTolerance(photoLat, photoLng, 28.109985, 30.750401),
        isTrue,
      );

      // Boundary tolerance (exact 0.001000 deg)
      expect(
        Validators.isCoordinateWithinTolerance(photoLat, photoLng, 28.110885, 30.750301),
        isTrue,
      );

      // Beyond tolerance (0.001500 deg)
      expect(
        Validators.isCoordinateWithinTolerance(photoLat, photoLng, 28.111500, 30.750301),
        isFalse,
      );

      // Large dislocation (e.g. 5km away)
      expect(
        Validators.isCoordinateWithinTolerance(photoLat, photoLng, 28.150000, 30.800000),
        isFalse,
      );
    });
  });
}
