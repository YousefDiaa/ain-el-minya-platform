import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/l10n/l10n_provider.dart';
import '../../../core/widgets/ds.dart';
import '../../auth/providers/auth_provider.dart';
import '../../report/data/offline_queue_service.dart';

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  /// Falls back to a friendly label when the backend has no real name and
  /// echoes the phone number back as the display name.
  static String _displayName(String? raw) {
    final name = (raw ?? '').trim();
    final withoutPhoneChars = name.replaceAll(RegExp(r'[+\-\s\d]'), '');
    if (name.isEmpty || withoutPhoneChars.isEmpty) return 'مواطن المنيا';
    return name;
  }

  static String _roleLabel(String? role) {
    switch ((role ?? '').toLowerCase()) {
      case 'citizen':
        return 'مواطن';
      case 'admin':
        return 'مسؤول';
      case 'super_admin':
        return 'مسؤول أعلى';
      case 'employee':
      case 'staff':
        return 'موظف';
      default:
        return 'مواطن';
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final authState = ref.watch(authStateProvider);
    final locale = ref.watch(localeProvider);
    final user = authState.user;
    final offlineService = ref.watch(offlineQueueServiceProvider);
    final offlineDrafts = offlineService.getAllDrafts();
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;

    return Scaffold(
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            DsPageHeader(title: l10n.navProfile),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(
                  AppSpacing.page,
                  0,
                  AppSpacing.page,
                  AppSpacing.dockClearance,
                ),
                children: [
                  DsCard(
                    padding: const EdgeInsets.all(AppSpacing.lg),
                    child: Row(
                      children: [
                        Container(
                          width: 72,
                          height: 72,
                          decoration: BoxDecoration(
                            color: scheme.secondaryContainer.withValues(alpha: 0.6),
                            shape: BoxShape.circle,
                          ),
                          child: Icon(Icons.person_rounded, size: 36, color: scheme.primary),
                        ),
                        const SizedBox(width: AppSpacing.lg),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(_displayName(user?.displayName), style: theme.textTheme.titleLarge),
                              const SizedBox(height: AppSpacing.xs),
                              Text(
                                user?.phone ?? '',
                                textDirection: TextDirection.ltr,
                                textAlign: TextAlign.start,
                                style: TextStyle(
                                  fontFamily: AppTheme.monoFamily,
                                  fontSize: 14,
                                  fontWeight: FontWeight.w500,
                                  color: scheme.onSurfaceVariant,
                                ),
                              ),
                              const SizedBox(height: AppSpacing.sm),
                              DsStatusPill(
                                label: _roleLabel(user?.role),
                                background: scheme.secondaryContainer.withValues(alpha: 0.7),
                                foreground: scheme.primary,
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: AppSpacing.md),
                  DsCard(
                    padding: EdgeInsets.zero,
                    child: Column(
                      children: [
                        _Row(
                          icon: Icons.language_rounded,
                          title: l10n.language,
                          subtitle: locale.languageCode == 'ar' ? l10n.langArabic : l10n.langEnglish,
                          trailing: Switch(
                            value: locale.languageCode == 'en',
                            onChanged: (_) => ref.read(localeProvider.notifier).toggleLocale(),
                          ),
                        ),
                        const _RowDivider(),
                        _Row(
                          icon: Icons.cloud_queue_rounded,
                          title: l10n.offlineQueueTitle,
                          subtitle: '${offlineDrafts.length} مسودة محفوظة محلياً',
                          trailing: offlineDrafts.isNotEmpty
                              ? TextButton(
                                  onPressed: () async {
                                    final count = await offlineService.syncPendingDrafts();
                                    if (context.mounted) {
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        SnackBar(content: Text('تمت مزامنة $count بلاغ بنجاح')),
                                      );
                                    }
                                  },
                                  child: const Text('مزامنة الآن'),
                                )
                              : null,
                        ),
                        const _RowDivider(),
                        _Row(
                          icon: Icons.info_outline_rounded,
                          title: 'إصدار التطبيق',
                          subtitle: AppConstants.appVersion,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: AppSpacing.lg),
                  OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size.fromHeight(52),
                      foregroundColor: scheme.error,
                      side: BorderSide(color: scheme.error.withValues(alpha: 0.4)),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                    ),
                    onPressed: () => _confirmLogout(context, ref, l10n),
                    icon: const Icon(Icons.logout_rounded, size: 20),
                    label: Text(l10n.logout),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _confirmLogout(BuildContext context, WidgetRef ref, AppLocalizations l10n) {
    showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(l10n.logout),
        content: Text(l10n.logoutConfirm),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: Text(l10n.cancel),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: Theme.of(ctx).colorScheme.error,
              foregroundColor: Theme.of(ctx).colorScheme.onError,
            ),
            onPressed: () {
              Navigator.of(ctx).pop();
              ref.read(authStateProvider.notifier).logout();
            },
            child: Text(l10n.logout),
          ),
        ],
      ),
    );
  }
}

class _Row extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final Widget? trailing;

  const _Row({required this.icon, required this.title, required this.subtitle, this.trailing});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    return Padding(
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.lg,
        vertical: AppSpacing.md,
      ),
      child: Row(
        children: [
          Icon(icon, size: 22, color: scheme.primary),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title, style: theme.textTheme.titleMedium),
                const SizedBox(height: 2),
                Text(
                  subtitle,
                  style: theme.textTheme.bodySmall?.copyWith(color: scheme.onSurfaceVariant),
                ),
              ],
            ),
          ),
          if (trailing != null) trailing!,
        ],
      ),
    );
  }
}

class _RowDivider extends StatelessWidget {
  const _RowDivider();

  @override
  Widget build(BuildContext context) {
    return Divider(
      height: 1,
      thickness: 1,
      indent: AppSpacing.lg,
      endIndent: AppSpacing.lg,
      color: Theme.of(context).colorScheme.outlineVariant.withValues(alpha: 0.4),
    );
  }
}
