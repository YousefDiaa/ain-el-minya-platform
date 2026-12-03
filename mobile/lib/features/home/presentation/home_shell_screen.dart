import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/widgets/ds.dart';

/// Root shell: hosts the tab screens and the floating frosted navigation dock.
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

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final selectedIndex = _calculateSelectedIndex(context);

    return Scaffold(
      extendBody: true,
      body: Stack(
        children: [
          child,
          Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            child: DsDock(
              cameraLabel: l10n.submitReport,
              farLeft: DsDockItem(
                icon: Icons.map_outlined,
                activeIcon: Icons.map_rounded,
                label: l10n.navMap,
                selected: selectedIndex == 0,
                onTap: () => context.go(RoutePaths.map),
              ),
              left: DsDockItem(
                icon: Icons.assignment_outlined,
                activeIcon: Icons.assignment_rounded,
                label: l10n.navMyReports,
                selected: selectedIndex == 1,
                onTap: () => context.go(RoutePaths.myReports),
              ),
              onCamera: () => context.push(RoutePaths.reportCamera),
              right: DsDockItem(
                icon: Icons.notifications_outlined,
                activeIcon: Icons.notifications_rounded,
                label: l10n.navNotifications,
                selected: selectedIndex == 3,
                onTap: () => context.go(RoutePaths.notifications),
              ),
              farRight: DsDockItem(
                icon: Icons.person_outline_rounded,
                activeIcon: Icons.person_rounded,
                label: l10n.navProfile,
                selected: selectedIndex == 4,
                onTap: () => context.go(RoutePaths.profile),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
