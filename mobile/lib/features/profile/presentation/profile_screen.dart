import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/l10n/l10n_provider.dart';
import '../../../core/widgets/ds.dart';
import '../../auth/providers/auth_provider.dart';
import '../../map/providers/map_provider.dart';
import '../../my_reports/providers/my_reports_provider.dart';
import '../../report/data/models/offline_report_draft.dart';
import '../../report/data/offline_queue_service.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  bool _syncing = false;

  /// Uploads every draft on the phone and reports what really happened.
  Future<void> _syncNow(OfflineQueueService service) async {
    setState(() => _syncing = true);
    final result = await service.syncPendingDrafts();
    if (!mounted) return;
    setState(() => _syncing = false);

    ref.read(mapStateProvider.notifier).fetchMapReports();
    ref.read(myReportsProvider.notifier).fetchReports();

    final l10n = AppLocalizations.of(context);
    final message = result.total == 0
        ? l10n.offlineSyncEmpty
        : l10n.offlineSyncSummary(result.uploaded, result.failed, result.waiting);
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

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
  Widget build(BuildContext context) {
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
                          icon: Icons.info_outline_rounded,
                          title: 'إصدار التطبيق',
                          subtitle: AppConstants.appVersion,
                        ),
                      ],
                    ),
                  ),
                  if (offlineDrafts.isNotEmpty) ...[
                    const SizedBox(height: AppSpacing.md),
                    DsCard(
                      padding: const EdgeInsets.all(AppSpacing.lg),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Icon(Icons.cloud_queue_rounded, size: 20, color: scheme.primary),
                              const SizedBox(width: AppSpacing.sm),
                              Expanded(
                                child: Text(
                                  '${l10n.offlineQueueTitle} (${offlineDrafts.length})',
                                  style: theme.textTheme.titleMedium,
                                ),
                              ),
                              TextButton.icon(
                                onPressed: _syncing ? null : () => _syncNow(offlineService),
                                icon: _syncing
                                    ? const SizedBox(
                                        width: 16,
                                        height: 16,
                                        child: CircularProgressIndicator(strokeWidth: 2),
                                      )
                                    : const Icon(Icons.sync_rounded, size: 18),
                                label: Text(l10n.offlineSyncNow),
                              ),
                            ],
                          ),
                          const SizedBox(height: AppSpacing.xs),
                          Text(
                            l10n.offlineQueueHint,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: scheme.onSurfaceVariant,
                            ),
                          ),
                          const SizedBox(height: AppSpacing.sm),
                          ...offlineDrafts.map(
                            (draft) => _DraftTile(
                              draft: draft,
                              onRetry: _syncing ? null : () => _syncNow(offlineService),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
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


class _DraftTile extends StatelessWidget {
  final OfflineReportDraft draft;
  final VoidCallback? onRetry;

  const _DraftTile({required this.draft, this.onRetry});

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;

    late final String statusLabel;
    late final Color statusColor;
    switch (draft.status) {
      case 'failed':
        statusLabel = l10n.offlineDraftFailed;
        statusColor = scheme.error;
        break;
      case 'syncing':
        statusLabel = l10n.offlineDraftSyncing;
        statusColor = scheme.primary;
        break;
      default:
        statusLabel = l10n.offlineDraftPending;
        statusColor = scheme.onSurfaceVariant;
    }

    return Container(
      margin: const EdgeInsets.only(top: AppSpacing.sm),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerHighest.withValues(alpha: 0.4),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              DsStatusPill(
                label: statusLabel,
                background: statusColor.withValues(alpha: 0.14),
                foreground: statusColor,
              ),
              const Spacer(),
              if (draft.isFailed && onRetry != null)
                TextButton(
                  onPressed: onRetry,
                  child: Text(l10n.offlineRetry),
                ),
            ],
          ),
          const SizedBox(height: AppSpacing.xs),
          Text(
            draft.description,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: theme.textTheme.bodyMedium,
          ),
          if (draft.lastError != null && draft.lastError!.isNotEmpty) ...[
            const SizedBox(height: AppSpacing.xs),
            Text(
              draft.lastError!,
              style: theme.textTheme.bodySmall?.copyWith(color: scheme.error),
            ),
          ],
        ],
      ),
    );
  }
}
