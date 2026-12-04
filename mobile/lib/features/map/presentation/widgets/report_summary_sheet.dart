import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../../core/config/theme.dart';
import '../../../../core/l10n/app_localizations.dart';
import '../../../../core/widgets/category_icon.dart';
import '../../../../core/widgets/status_badge.dart';
import '../../../report/data/models/report_model.dart';
import '../../providers/map_provider.dart';

/// Bottom sheet shown when a map pin is tapped: report identity, place, civic
/// support count and the two actions (support / track).
class ReportSummarySheet extends ConsumerWidget {
  final MapReportFeature feature;
  final VoidCallback? onViewDetails;

  const ReportSummarySheet({
    super.key,
    required this.feature,
    this.onViewDetails,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final categoryConfig = CategoryIcon.getCategoryConfig(feature.category);
    final hasDistrict = feature.district != null && feature.district!.trim().isNotEmpty;

    return Container(
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLowest,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
      ),
      child: SafeArea(
        top: false,
        // The navigation dock floats above this sheet (it lives in the shell),
        // so the actions need to clear its full height plus the device inset.
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(
            AppSpacing.page,
            AppSpacing.md,
            AppSpacing.page,
            AppSpacing.lg + AppSpacing.dockClearance,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Center(
                child: Container(
                  width: 44,
                  height: 4,
                  margin: const EdgeInsets.only(bottom: AppSpacing.lg),
                  decoration: BoxDecoration(
                    color: scheme.outlineVariant,
                    borderRadius: BorderRadius.circular(2),
                  ),
                ),
              ),
              Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: categoryConfig.color.withValues(alpha: 0.12),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(categoryConfig.icon, size: 24, color: categoryConfig.color),
                  ),
                  const SizedBox(width: AppSpacing.md),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          categoryConfig.labelAr,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: theme.textTheme.titleMedium,
                        ),
                        const SizedBox(height: 2),
                        Text(
                          feature.reportNumber,
                          textDirection: TextDirection.ltr,
                          style: TextStyle(
                            fontFamily: AppTheme.monoFamily,
                            fontSize: 13,
                            fontWeight: FontWeight.w500,
                            color: scheme.onSurfaceVariant,
                          ),
                        ),
                      ],
                    ),
                  ),
                  StatusBadge(status: feature.status),
                ],
              ),
              const SizedBox(height: AppSpacing.lg),
              Container(
                padding: const EdgeInsets.all(AppSpacing.md),
                decoration: BoxDecoration(
                  color: scheme.surfaceContainerLow,
                  borderRadius: const BorderRadius.all(AppRadius.md),
                ),
                child: Column(
                  children: [
                    if (hasDistrict) ...[
                      _InfoRow(
                        icon: Icons.location_city_rounded,
                        text: 'المركز / الحي: ${feature.district}',
                      ),
                      const SizedBox(height: AppSpacing.sm),
                    ],
                    _InfoRow(
                      icon: Icons.thumb_up_alt_outlined,
                      text: '${feature.upvoteCount} مواطن أيدوا هذا البلاغ',
                      emphasis: true,
                    ),
                  ],
                ),
              ),
              const SizedBox(height: AppSpacing.lg),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () async {
                        final messenger = ScaffoldMessenger.of(context);
                        final outcome = await ref
                            .read(mapStateProvider.notifier)
                            .upvoteReport(feature.id);
                        if (!context.mounted) return;
                        Navigator.of(context).pop();
                        final message = switch (outcome) {
                          UpvoteOutcome.success => 'تم تأييد البلاغ بنجاح',
                          UpvoteOutcome.alreadyUpvoted => 'لقد قمت بتأييد هذا البلاغ مسبقاً',
                          UpvoteOutcome.failed => 'تعذر تأييد البلاغ، تحقق من اتصالك بالإنترنت',
                        };
                        messenger.showSnackBar(SnackBar(content: Text(message)));
                      },
                      icon: const Icon(Icons.thumb_up_alt_outlined, size: 18),
                      label: Text(l10n.upvote),
                      style: OutlinedButton.styleFrom(
                        minimumSize: const Size.fromHeight(52),
                        foregroundColor: scheme.primary,
                        side: BorderSide(color: scheme.outlineVariant),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(16),
                        ),
                      ),
                    ),
                  ),
                  if (onViewDetails != null) ...[
                    const SizedBox(width: AppSpacing.md),
                    Expanded(
                      child: FilledButton(
                        onPressed: onViewDetails,
                        child: Text(l10n.trackReport),
                      ),
                    ),
                  ],
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final IconData icon;
  final String text;
  final bool emphasis;

  const _InfoRow({required this.icon, required this.text, this.emphasis = false});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    return Row(
      children: [
        Icon(icon, size: 17, color: emphasis ? scheme.primary : scheme.onSurfaceVariant),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Text(
            text,
            style: theme.textTheme.bodyMedium?.copyWith(
              color: emphasis ? scheme.onSurface : scheme.onSurfaceVariant,
              fontWeight: emphasis ? FontWeight.w600 : FontWeight.w400,
            ),
          ),
        ),
      ],
    );
  }
}
