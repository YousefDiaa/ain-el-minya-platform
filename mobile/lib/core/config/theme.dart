import 'package:flutter/material.dart';

/// عين المنيا — Civic Design System.
///
/// Implements the Stitch design system supplied for the app: Nile Teal civic
/// palette, IBM Plex Sans Arabic typography, soft neutral surfaces, 16-20px
/// rounded cards, a frosted floating navigation dock and full light/dark
/// support. Colours and metrics below are taken from design_system.md.
class AppColors {
  AppColors._();

  // --- Accents (shared) -------------------------------------------------
  static const accent = Color(0xFF0F5E63);
  static const success = Color(0xFF166534);
  static const onSuccess = Color(0xFFFFFFFF);
  static const successContainer = Color(0xFFDCFCE7);
  static const onSuccessContainer = Color(0xFF14532D);
  static const warning = Color(0xFF9A3412);
  static const onWarning = Color(0xFFFFFFFF);
  static const warningContainer = Color(0xFFFFEDD5);
  static const onWarningContainer = Color(0xFF7C2D12);
  static const info = Color(0xFF075985);
  static const onInfo = Color(0xFFFFFFFF);
  static const infoContainer = Color(0xFFE0F2FE);
  static const onInfoContainer = Color(0xFF0C4A6E);
  static const amber = Color(0xFF92400E);
  static const onAmber = Color(0xFFFFFFFF);
  static const amberContainer = Color(0xFFFEF3C7);
  static const onAmberContainer = Color(0xFF78350F);

  // --- Light scheme -----------------------------------------------------
  static const lPrimary = Color(0xFF004549);
  static const lOnPrimary = Color(0xFFFFFFFF);
  static const lPrimaryContainer = Color(0xFF0F5E63);
  static const lOnPrimaryContainer = Color(0xFF92D5DA);
  static const lSecondary = Color(0xFF4B6364);
  static const lSecondaryContainer = Color(0xFFCAE5E7);
  static const lBackground = Color(0xFFF8FAF9);
  static const lOnBackground = Color(0xFF191C1C);
  static const lSurfaceLowest = Color(0xFFFFFFFF);
  static const lSurfaceLow = Color(0xFFF2F4F4);
  static const lSurfaceContainer = Color(0xFFECEEEE);
  static const lSurfaceHigh = Color(0xFFE6E8E8);
  static const lSurfaceHighest = Color(0xFFE1E3E3);
  static const lSurfaceVariant = Color(0xFFDBE4E5);
  static const lOnSurfaceVariant = Color(0xFF3F4849);
  static const lOutline = Color(0xFF6F7979);
  static const lOutlineVariant = Color(0xFFBFC8C9);
  static const lError = Color(0xFFBA1A1A);

  // --- Dark scheme ------------------------------------------------------
  static const dPrimary = Color(0xFF8FD2D7);
  static const dOnPrimary = Color(0xFF00363A);
  static const dPrimaryContainer = Color(0xFF0F5E63);
  static const dOnPrimaryContainer = Color(0xFF92D5DA);
  static const dSecondary = Color(0xFFB2CBCD);
  static const dSecondaryContainer = Color(0xFF334B4D);
  static const dBackground = Color(0xFF111414);
  static const dOnBackground = Color(0xFFE1E3E3);
  static const dSurfaceLowest = Color(0xFF0B0F0F);
  static const dSurfaceLow = Color(0xFF191C1C);
  static const dSurfaceContainer = Color(0xFF1D2020);
  static const dSurfaceHigh = Color(0xFF272B2B);
  static const dSurfaceHighest = Color(0xFF323536);
  static const dSurfaceVariant = Color(0xFF3F4849);
  static const dOnSurfaceVariant = Color(0xFFBFC8C9);
  static const dOutline = Color(0xFF899393);
  static const dOutlineVariant = Color(0xFF3F4849);
  static const dError = Color(0xFFFFB4AB);

  // --- Status pairs, resolved per brightness ----------------------------
  static Color successFg(Brightness b) => b == Brightness.dark ? successContainer : onSuccessContainer;
  static Color successBg(Brightness b) => b == Brightness.dark ? onSuccessContainer : successContainer;
  static Color warningFg(Brightness b) => b == Brightness.dark ? warningContainer : onWarningContainer;
  static Color warningBg(Brightness b) => b == Brightness.dark ? onWarningContainer : warningContainer;
  static Color infoFg(Brightness b) => b == Brightness.dark ? infoContainer : onInfoContainer;
  static Color infoBg(Brightness b) => b == Brightness.dark ? onInfoContainer : infoContainer;
  static Color amberFg(Brightness b) => b == Brightness.dark ? amberContainer : onAmberContainer;
  static Color amberBg(Brightness b) => b == Brightness.dark ? onAmberContainer : amberContainer;
}

/// Spacing scale from the design system (`spacing:` block).
class AppSpacing {
  AppSpacing._();
  static const double xs = 4;
  static const double sm = 8;
  static const double md = 12;
  static const double lg = 16;
  static const double xl = 24;
  static const double section = 32;
  static const double page = 20;
  /// Clearance for the floating navigation dock on root tab screens.
  static const double dockClearance = 104;
}

/// Corner radii from the design system (`rounded:` block).
class AppRadius {
  AppRadius._();
  static const Radius sm = Radius.circular(8);
  static const Radius base = Radius.circular(12);
  static const Radius md = Radius.circular(16);
  static const Radius lg = Radius.circular(20);
  static const Radius xl = Radius.circular(24);
  static const Radius full = Radius.circular(999);
}

/// Motion tokens from the design system (`motion:` block).
class AppMotion {
  AppMotion._();
  static const stateChange = Duration(milliseconds: 120);
  static const surfaceEnter = Duration(milliseconds: 240);
  static const surfaceExit = Duration(milliseconds: 160);
  static const enterCurve = Cubic(0.2, 0, 0, 1);
  static const exitCurve = Cubic(0.3, 0, 1, 1);
}

class AppTheme {
  AppTheme._();

  static const String fontFamily = 'IBMPlexSansArabic';
  static const String monoFamily = 'IBMPlexMono';

  /// Kept for existing call sites: the civic accent is Nile Teal.
  static const Color civicGreen = AppColors.lPrimary;
  static const Color civicGreenLight = AppColors.lPrimaryContainer;
  static const Color civicGreenDark = AppColors.lPrimary;
  static const Color amberAccent = AppColors.amber;
  static const Color nileBlue = AppColors.accent;

  static const Color separator = AppColors.lOutlineVariant;
  static const Color label = AppColors.lOnBackground;
  static const Color groupedBg = AppColors.lBackground;

  // Category pin colours (design keeps categories distinguishable without noise).
  static const Color catGarbage = Color(0xFF0F5E63);
  static const Color catRoad = Color(0xFF9A3412);
  static const Color catLighting = Color(0xFF92400E);
  static const Color catWater = Color(0xFF075985);
  static const Color catOther = Color(0xFF4B6364);

  static TextTheme _textTheme(Color fg, Color muted) {
    // Sizes/weights/line-heights copied from the typography block.
    TextStyle s(double size, FontWeight w, double height, {Color? color, String? family}) =>
        TextStyle(fontFamily: family ?? fontFamily, fontSize: size, fontWeight: w, height: height / size, color: color ?? fg);
    return TextTheme(
      displayLarge: s(36, FontWeight.w700, 44),
      displayMedium: s(28, FontWeight.w700, 36),
      headlineLarge: s(24, FontWeight.w700, 32),
      headlineMedium: s(20, FontWeight.w600, 28),
      headlineSmall: s(18, FontWeight.w600, 26),
      titleLarge: s(18, FontWeight.w600, 26),
      titleMedium: s(16, FontWeight.w600, 24),
      titleSmall: s(14, FontWeight.w600, 20),
      bodyLarge: s(16, FontWeight.w400, 26),
      bodyMedium: s(14, FontWeight.w400, 22),
      bodySmall: s(12, FontWeight.w400, 18, color: muted),
      labelLarge: s(14, FontWeight.w600, 20),
      labelMedium: s(12, FontWeight.w500, 16),
      labelSmall: s(11, FontWeight.w500, 14),
    );
  }

  static ThemeData _build(Brightness b) {
    final dark = b == Brightness.dark;
    final primary = dark ? AppColors.dPrimary : AppColors.lPrimary;
    final onPrimary = dark ? AppColors.dOnPrimary : AppColors.lOnPrimary;
    final bg = dark ? AppColors.dBackground : AppColors.lBackground;
    final fg = dark ? AppColors.dOnBackground : AppColors.lOnBackground;
    final muted = dark ? AppColors.dOnSurfaceVariant : AppColors.lOnSurfaceVariant;
    final card = dark ? AppColors.dSurfaceLow : AppColors.lSurfaceLowest;
    final outlineVariant = dark ? AppColors.dOutlineVariant : AppColors.lOutlineVariant;

    final scheme = ColorScheme(
      brightness: b,
      primary: primary,
      onPrimary: onPrimary,
      primaryContainer: dark ? AppColors.dPrimaryContainer : AppColors.lPrimaryContainer,
      onPrimaryContainer: dark ? AppColors.dOnPrimaryContainer : AppColors.lOnPrimaryContainer,
      secondary: dark ? AppColors.dSecondary : AppColors.lSecondary,
      onSecondary: dark ? const Color(0xFF1C3436) : Colors.white,
      secondaryContainer: dark ? AppColors.dSecondaryContainer : AppColors.lSecondaryContainer,
      onSecondaryContainer: dark ? const Color(0xFFA0BABC) : const Color(0xFF4F6769),
      tertiary: dark ? const Color(0xFFFBB88A) : const Color(0xFF5E330F),
      onTertiary: dark ? const Color(0xFF4E2603) : Colors.white,
      error: dark ? AppColors.dError : AppColors.lError,
      onError: dark ? const Color(0xFF690005) : Colors.white,
      surface: bg,
      onSurface: fg,
      surfaceContainerLowest: dark ? AppColors.dSurfaceLowest : AppColors.lSurfaceLowest,
      surfaceContainerLow: dark ? AppColors.dSurfaceLow : AppColors.lSurfaceLow,
      surfaceContainer: dark ? AppColors.dSurfaceContainer : AppColors.lSurfaceContainer,
      surfaceContainerHigh: dark ? AppColors.dSurfaceHigh : AppColors.lSurfaceHigh,
      surfaceContainerHighest: dark ? AppColors.dSurfaceHighest : AppColors.lSurfaceHighest,
      onSurfaceVariant: muted,
      surfaceVariant: dark ? AppColors.dSurfaceVariant : AppColors.lSurfaceVariant,
      outline: dark ? AppColors.dOutline : AppColors.lOutline,
      outlineVariant: outlineVariant,
      inverseSurface: dark ? const Color(0xFFE1E3E3) : const Color(0xFF2E3131),
      onInverseSurface: dark ? const Color(0xFF2E3131) : const Color(0xFFEFF1F1),
      inversePrimary: dark ? const Color(0xFF1F686D) : const Color(0xFF8FD2D7),
      shadow: Colors.black,
      scrim: Colors.black,
    );

    final text = _textTheme(fg, muted);

    return ThemeData(
      useMaterial3: true,
      brightness: b,
      colorScheme: scheme,
      fontFamily: fontFamily,
      scaffoldBackgroundColor: bg,
      canvasColor: bg,
      dividerColor: outlineVariant,
      textTheme: text,
      pageTransitionsTheme: const PageTransitionsTheme(builders: {
        TargetPlatform.android: CupertinoPageTransitionsBuilder(),
        TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
      }),
      appBarTheme: AppBarTheme(
        backgroundColor: bg,
        surfaceTintColor: Colors.transparent,
        foregroundColor: fg,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: TextStyle(
          fontFamily: fontFamily,
          fontSize: 24,
          fontWeight: FontWeight.w700,
          height: 32 / 24,
          color: fg,
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: primary,
          foregroundColor: onPrimary,
          elevation: 0,
          minimumSize: const Size.fromHeight(52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          textStyle: const TextStyle(fontFamily: fontFamily, fontWeight: FontWeight.w600, fontSize: 16),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: primary,
          foregroundColor: onPrimary,
          minimumSize: const Size.fromHeight(52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          textStyle: const TextStyle(fontFamily: fontFamily, fontWeight: FontWeight.w600, fontSize: 16),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          foregroundColor: primary,
          textStyle: const TextStyle(fontFamily: fontFamily, fontWeight: FontWeight.w600, fontSize: 14),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: dark ? AppColors.dSurfaceContainer : AppColors.lSurfaceLowest,
        hintStyle: TextStyle(color: muted, fontFamily: fontFamily),
        labelStyle: TextStyle(color: muted, fontFamily: fontFamily),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: outlineVariant, width: 1),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: outlineVariant, width: 1),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: primary, width: 1.5),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        margin: EdgeInsets.zero,
        color: card,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: BorderSide(color: outlineVariant.withValues(alpha: 0.4), width: 1),
        ),
      ),
      listTileTheme: const ListTileThemeData(contentPadding: EdgeInsets.symmetric(horizontal: 16)),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: card,
        indicatorColor: primary.withValues(alpha: 0.12),
        elevation: 0,
        height: 64,
      ),
      chipTheme: ChipThemeData(
        shape: const StadiumBorder(),
        side: BorderSide(color: outlineVariant.withValues(alpha: 0.6)),
        backgroundColor: card,
        labelStyle: TextStyle(fontFamily: fontFamily, fontSize: 12, fontWeight: FontWeight.w500, color: muted),
      ),
      floatingActionButtonTheme: FloatingActionButtonThemeData(
        backgroundColor: primary,
        foregroundColor: onPrimary,
        elevation: 0,
        shape: const CircleBorder(),
      ),
      bottomSheetTheme: BottomSheetThemeData(
        backgroundColor: card,
        surfaceTintColor: Colors.transparent,
        shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
        ),
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: card,
        surfaceTintColor: Colors.transparent,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        backgroundColor: dark ? AppColors.dSurfaceHigh : const Color(0xFF2E3131),
        contentTextStyle: const TextStyle(fontFamily: fontFamily, fontSize: 14, color: Colors.white),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),
    );
  }

  static ThemeData get lightTheme => _build(Brightness.light);
  static ThemeData get darkTheme => _build(Brightness.dark);

  /// Card shadow used by the design ("0 2px 16px rgba(0, 28, 30, 0.05)").
  static List<BoxShadow> softShadow(Brightness b) => b == Brightness.dark
      ? const []
      : const [BoxShadow(color: Color(0x0D001C1E), blurRadius: 16, offset: Offset(0, 2))];

  /// Dock shadow ("0 8px 32px rgba(0, 28, 30, 0.12)").
  static List<BoxShadow> dockShadow(Brightness b) => b == Brightness.dark
      ? const []
      : const [BoxShadow(color: Color(0x1F001C1E), blurRadius: 32, offset: Offset(0, 8))];
}
