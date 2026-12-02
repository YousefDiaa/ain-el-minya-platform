import 'dart:ui';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';

class HomeShellScreen extends StatelessWidget {
  final Widget child;

  const HomeShellScreen({super.key, required this.child});

  int _calculateSelectedIndex(BuildContext context) {
    final location = GoRouterState.of(context).matchedLocation;
    if (location.startsWith(RoutePaths.map)) return 0;
    if (location.startsWith(RoutePaths.myReports)) return 1;
    if (location.startsWith(RoutePaths.notifications)) return 3;
    if (location.startsWith(RoutePaths.profile)) return 4;
    return 0;
  }

  void _onItemTapped(int index, BuildContext context) {
    switch (index) {
      case 0:
        context.go(RoutePaths.map);
        break;
      case 1:
        context.go(RoutePaths.myReports);
        break;
      case 2:
        context.push(RoutePaths.reportCamera);
        break;
      case 3:
        context.go(RoutePaths.notifications);
        break;
      case 4:
        context.go(RoutePaths.profile);
        break;
    }
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final selectedIndex = _calculateSelectedIndex(context);

    final dark = Theme.of(context).brightness == Brightness.dark;
    return Scaffold(
      extendBody: true,
      body: child,
      bottomNavigationBar: ClipRect(
        child: BackdropFilter(
          filter: ImageFilter.blur(sigmaX: 24, sigmaY: 24),
          child: Container(
            decoration: BoxDecoration(
              color: (dark ? const Color(0xFF1C1C1E) : Colors.white)
                  .withValues(alpha: 0.86),
              border: Border(
                top: BorderSide(
                  color: dark ? const Color(0xFF38383A) : AppTheme.separator,
                  width: 0.5,
                ),
              ),
            ),
            child: SafeArea(
              top: false,
              child: SizedBox(
                height: 62,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _buildNavItem(context,
                        index: 0,
                        icon: Icons.map_outlined,
                        activeIcon: Icons.map_rounded,
                        label: l10n.navMap,
                        isSelected: selectedIndex == 0),
                    _buildNavItem(context,
                        index: 1,
                        icon: Icons.assignment_outlined,
                        activeIcon: Icons.assignment_rounded,
                        label: l10n.navMyReports,
                        isSelected: selectedIndex == 1),
                    GestureDetector(
                      onTap: () => context.push(RoutePaths.reportCamera),
                      child: Container(
                        width: 52,
                        height: 52,
                        decoration: BoxDecoration(
                          color: AppTheme.civicGreen,
                          borderRadius: BorderRadius.circular(18),
                          boxShadow: [
                            BoxShadow(
                              color: AppTheme.civicGreen.withValues(alpha: 0.35),
                              blurRadius: 12,
                              offset: const Offset(0, 4),
                            ),
                          ],
                        ),
                        child: const Icon(Icons.add_a_photo_rounded,
                            color: Colors.white, size: 24),
                      ),
                    ),
                    _buildNavItem(context,
                        index: 3,
                        icon: Icons.notifications_outlined,
                        activeIcon: Icons.notifications_rounded,
                        label: l10n.navNotifications,
                        isSelected: selectedIndex == 3),
                    _buildNavItem(context,
                        index: 4,
                        icon: Icons.person_outline_rounded,
                        activeIcon: Icons.person_rounded,
                        label: l10n.navProfile,
                        isSelected: selectedIndex == 4),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildNavItem(
    BuildContext context, {
    required int index,
    required IconData icon,
    required IconData activeIcon,
    required String label,
    required bool isSelected,
  }) {
    final color = isSelected ? AppTheme.civicGreen : const Color(0xFF8E8E93);

    return InkWell(
      onTap: () => _onItemTapped(index, context),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(isSelected ? activeIcon : icon, color: color, size: 24),
          const SizedBox(height: 2),
          Text(
            label,
            style: TextStyle(
              fontSize: 10,
              fontWeight: isSelected ? FontWeight.w700 : FontWeight.w500,
              color: color,
            ),
          ),
        ],
      ),
    );
  }
}
