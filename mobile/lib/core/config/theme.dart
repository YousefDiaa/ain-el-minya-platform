import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// El Minya Civic Design System Theme.
/// Primary Color: El Minya Civic Green (#1B5E20)
/// Accent Color: Nile Valley Amber (#FFA000)
class AppTheme {
  AppTheme._();

  // Civic Color Palette
  static const Color civicGreen = Color(0xFF1B5E20);
  static const Color civicGreenLight = Color(0xFF2E7D32);
  static const Color civicGreenDark = Color(0xFF003300);
  static const Color amberAccent = Color(0xFFFFA000);
  static const Color nileBlue = Color(0xFF0288D1);

  // Status colors
  static const Color statusSubmitted = Color(0xFF1E88E5); // Blue
  static const Color statusInReview = Color(0xFFFFA000);  // Amber
  static const Color statusRouted = Color(0xFFFB8C00);    // Orange
  static const Color statusInProgress = Color(0xFFFBC02D);// Amber Yellow
  static const Color statusEscalated = Color(0xFFE53935); // Red
  static const Color statusResolved = Color(0xFF43A047);  // Green
  static const Color statusRejected = Color(0xFF757575);  // Grey
  static const Color statusDuplicate = Color(0xFF546E7A); // Blue Grey

  // Category Colors
  static const Color catGarbage = Color(0xFF2E7D32);
  static const Color catRoad = Color(0xFFD84315);
  static const Color catLighting = Color(0xFFF9A825);
  static const Color catWater = Color(0xFF0288D1);
  static const Color catOther = Color(0xFF6A1B9A);

  // Light Theme
  static ThemeData get lightTheme {
    final colorScheme = ColorScheme.fromSeed(
      seedColor: civicGreen,
      primary: civicGreen,
      secondary: amberAccent,
      tertiary: nileBlue,
      brightness: Brightness.light,
      surface: const Color(0xFFF9FBF9),
      surfaceContainerHighest: const Color(0xFFE8F5E9),
    );

    return ThemeData(
      useMaterial3: true,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: const Color(0xFFFAFAFA),
      textTheme: GoogleFonts.cairoTextTheme(ThemeData.light().textTheme),
      appBarTheme: const AppBarTheme(
        backgroundColor: civicGreen,
        foregroundColor: Colors.white,
        elevation: 0,
        centerTitle: true,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: civicGreen,
          foregroundColor: Colors.white,
          minimumSize: const Size.fromHeight(48),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
          textStyle: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Colors.white,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: Color(0xFFE0E0E0)),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: Color(0xFFE0E0E0)),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: civicGreen, width: 2),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      ),
      cardTheme: CardThemeData(
        elevation: 2,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        color: Colors.white,
      ),
    );
  }

  // Dark Theme
  static ThemeData get darkTheme {
    final colorScheme = ColorScheme.fromSeed(
      seedColor: civicGreen,
      primary: civicGreenLight,
      secondary: amberAccent,
      brightness: Brightness.dark,
      surface: const Color(0xFF1E1E1E),
    );

    return ThemeData(
      useMaterial3: true,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: const Color(0xFF121212),
      textTheme: GoogleFonts.cairoTextTheme(ThemeData.dark().textTheme),
      appBarTheme: const AppBarTheme(
        backgroundColor: Color(0xFF1E1E1E),
        foregroundColor: Colors.white,
        elevation: 0,
        centerTitle: true,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: civicGreenLight,
          foregroundColor: Colors.white,
          minimumSize: const Size.fromHeight(48),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: const Color(0xFF2A2A2A),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: Color(0xFF424242)),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: civicGreenLight, width: 2),
        ),
      ),
    );
  }
}
