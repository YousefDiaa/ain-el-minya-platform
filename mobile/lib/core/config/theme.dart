import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// El Minya Civic Design System Theme.
/// Primary Color: iOS system blue (#0A84FF)
/// Accent Color: iOS orange (#FF9F0A)
class AppTheme {
  AppTheme._();

  // Civic Color Palette
  static const Color civicGreen = Color(0xFF0A84FF);
  static const Color civicGreenLight = Color(0xFF409CFF);
  static const Color civicGreenDark = Color(0xFF0060DF);
  static const Color amberAccent = Color(0xFFFF9F0A);
  static const Color nileBlue = Color(0xFF32ADE6);

  // Status colors
  static const Color statusSubmitted = Color(0xFF0A84FF); // Blue
  static const Color statusInReview = Color(0xFFFF9F0A);  // Orange
  static const Color statusRouted = Color(0xFFFF9500);    // Orange
  static const Color statusInProgress = Color(0xFFFFCC00);// Amber Yellow
  static const Color statusEscalated = Color(0xFFFF3B30); // Red
  static const Color statusResolved = Color(0xFF34C759);  // Green
  static const Color statusRejected = Color(0xFF8E8E93);  // Grey
  static const Color statusDuplicate = Color(0xFF546E7A); // Blue Grey

  // Category Colors
  static const Color catGarbage = Color(0xFF0A84FF);
  static const Color catRoad = Color(0xFFD84315);
  static const Color catLighting = Color(0xFFF9A825);
  static const Color catWater = Color(0xFF0288D1);
  static const Color catOther = Color(0xFF6A1B9A);

  static const Color groupedBg = Color(0xFFF2F2F7);
  static const Color label = Color(0xFF1C1C1E);
  static const Color separator = Color(0xFFE5E5EA);

  static ThemeData _build(Brightness b) {
    final dark = b == Brightness.dark;
    final bg = dark ? const Color(0xFF000000) : groupedBg;
    final card = dark ? const Color(0xFF1C1C1E) : Colors.white;
    final fg = dark ? Colors.white : label;
    final primary = dark ? civicGreenLight : civicGreen;
    final scheme = ColorScheme.fromSeed(
      seedColor: civicGreen,
      brightness: b,
      primary: primary,
      secondary: amberAccent,
      tertiary: nileBlue,
      surface: card,
    );
    final base = dark ? ThemeData.dark().textTheme : ThemeData.light().textTheme;
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: bg,
      dividerColor: dark ? const Color(0xFF38383A) : separator,
      textTheme: GoogleFonts.cairoTextTheme(base).apply(bodyColor: fg, displayColor: fg),
      pageTransitionsTheme: const PageTransitionsTheme(builders: {
        TargetPlatform.android: CupertinoPageTransitionsBuilder(),
        TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
      }),
      appBarTheme: AppBarTheme(
        backgroundColor: bg,
        foregroundColor: fg,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: true,
        titleTextStyle: GoogleFonts.cairo(fontSize: 17, fontWeight: FontWeight.w700, color: fg),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: primary,
          foregroundColor: Colors.white,
          elevation: 0,
          minimumSize: const Size.fromHeight(52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
          textStyle: GoogleFonts.cairo(fontWeight: FontWeight.w700, fontSize: 17),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size.fromHeight(52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: primary),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: dark ? const Color(0xFF2C2C2E) : Colors.white,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: primary, width: 1.5),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        color: card,
      ),
      listTileTheme: const ListTileThemeData(
        contentPadding: EdgeInsets.symmetric(horizontal: 16),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: dark ? const Color(0xFF1C1C1E) : Colors.white.withValues(alpha: 0.94),
        indicatorColor: primary.withValues(alpha: 0.14),
        elevation: 0,
        height: 64,
      ),
      chipTheme: ChipThemeData(
        shape: const StadiumBorder(),
        side: BorderSide.none,
        backgroundColor: dark ? const Color(0xFF2C2C2E) : const Color(0xFFE9E9EE),
      ),
      floatingActionButtonTheme: FloatingActionButtonThemeData(
        backgroundColor: primary,
        foregroundColor: Colors.white,
        elevation: 2,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      ),
      bottomSheetTheme: BottomSheetThemeData(
        backgroundColor: card,
        shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
        ),
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: card,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      ),
    );
  }

  static ThemeData get lightTheme => _build(Brightness.light);
  static ThemeData get darkTheme => _build(Brightness.dark);
}
