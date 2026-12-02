import 'package:ain_el_minya_mobile/core/utils/validators.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Form Input Validators Tests', () {
    test('Description validator strictly enforces 20-character minimum', () {
      expect(Validators.validateDescription(null), isNotNull);
      expect(Validators.validateDescription(''), isNotNull);
      expect(Validators.validateDescription('           '), isNotNull);
      expect(Validators.validateDescription('تسريب مياه'), isNotNull); // 10 chars
      expect(Validators.validateDescription('1234567890123456789'), isNotNull); // 19 chars

      // Exactly 20 characters
      expect(Validators.validateDescription('12345678901234567890'), isNull);

      // Realistic description >= 20 characters
      expect(
        Validators.validateDescription('وجود هبوط أسفلتي خطير أمام مجمع المحاكم بالمنيا'),
        isNull,
      );
    });

    test('Category validator validates against 5 active backend categories', () {
      // 5 canonical categories
      expect(Validators.validateCategory('garbage'), isNull);
      expect(Validators.validateCategory('road'), isNull);
      expect(Validators.validateCategory('lighting'), isNull);
      expect(Validators.validateCategory('water'), isNull);
      expect(Validators.validateCategory('other'), isNull);

      // Case insensitive
      expect(Validators.validateCategory('GARBAGE'), isNull);
      expect(Validators.validateCategory('Water'), isNull);

      // Invalid categories
      expect(Validators.validateCategory('electricity'), isNotNull);
      expect(Validators.validateCategory('pothole'), isNotNull);
      expect(Validators.validateCategory(''), isNotNull);
      expect(Validators.validateCategory(null), isNotNull);
    });

    test('Egyptian phone validator accepts valid Egyptian mobile prefixes', () {
      // Vodafone 010
      expect(Validators.validateEgyptianPhone('01012345678'), isNull);
      // Etisalat 011
      expect(Validators.validateEgyptianPhone('01123456789'), isNull);
      // Orange 012
      expect(Validators.validateEgyptianPhone('01234567890'), isNull);
      // WE 015
      expect(Validators.validateEgyptianPhone('01545678901'), isNull);

      // International format +20 and 0020
      expect(Validators.validateEgyptianPhone('+201012345678'), isNull);
      expect(Validators.validateEgyptianPhone('00201123456789'), isNull);

      // With spaces
      expect(Validators.validateEgyptianPhone('010 1234 5678'), isNull);

      // Invalid formats
      expect(Validators.validateEgyptianPhone('01312345678'), isNotNull); // Invalid prefix 013
      expect(Validators.validateEgyptianPhone('01412345678'), isNotNull); // Invalid prefix 014
      expect(Validators.validateEgyptianPhone('0101234567'), isNotNull);  // Too short
      expect(Validators.validateEgyptianPhone('010123456789'), isNotNull); // Too long
      expect(Validators.validateEgyptianPhone('0101234abcd'), isNotNull); // Letters
      expect(Validators.validateEgyptianPhone(''), isNotNull);
      expect(Validators.validateEgyptianPhone(null), isNotNull);
    });

    test('OTP validator enforces 6 numeric digits', () {
      expect(Validators.validateOtp('123456'), isNull);
      expect(Validators.validateOtp('000000'), isNull);
      expect(Validators.validateOtp('999999'), isNull);

      // Invalid lengths
      expect(Validators.validateOtp('12345'), isNotNull);
      expect(Validators.validateOtp('1234567'), isNotNull);
      expect(Validators.validateOtp(''), isNotNull);
      expect(Validators.validateOtp(null), isNotNull);

      // Non-numeric characters
      expect(Validators.validateOtp('12345a'), isNotNull);
      expect(Validators.validateOtp('abcdef'), isNotNull);
    });
  });
}
