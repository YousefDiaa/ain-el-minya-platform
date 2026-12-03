import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/widgets/category_icon.dart';
import '../../../core/widgets/ds.dart';
import '../../../core/widgets/status_badge.dart';
import '../data/models/report_model.dart';

/// Confirmation screen after a report is accepted: success medallion, the
/// issued report number in mono type and the two ways forward.
class ReportSuccessScreen extends StatelessWidget {
  final ReportModel report;

  const ReportSuccessScreen({super.key, required this.report});

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final category = CategoryIcon.getCategoryConfig(report.category);

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.page,
            vertical: AppSpacing.lg,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Spacer(),
              Center(
                child: Container(
                  width: 96,
                  height: 96,
                  decoration: BoxDecoration(
                    color: scheme.secondaryContainer.withValues(alpha: 0.7),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(Icons.check_rounded, size: 46, color: scheme.primary),
                ),
              ),
              const SizedBox(height: AppSpacing.xl),
              Text(
                l10n.reportSuccessTitle,
                textAlign: TextAlign.center,
                style: theme.textTheme.headlineLarge,
              ),
              const SizedBox(height: AppSpacing.sm),
              Text(
                l10n.reportSuccessSubtitle,
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium?.copyWith(color: scheme.onSurfaceVariant),
              ),
              const SizedBox(height: AppSpacing.section),
              DsCard(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          l10n.reportNumber,
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: scheme.onSurfaceVariant,
                          ),
                        ),
                        Text(
                          report.reportNumber,
                          textDirection: TextDirection.ltr,
                          style: TextStyle(
                            fontFamily: AppTheme.monoFamily,
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                            color: scheme.primary,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.md),
                    Divider(height: 1, color: scheme.outlineVariant.withValues(alpha: 0.4)),
                    const SizedBox(height: AppSpacing.md),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Row(
                          children: [
                            Container(
                              width: 32,
                              height: 32,
                              decoration: BoxDecoration(
                                color: category.color.withValues(alpha: 0.12),
                                shape: BoxShape.circle,
                              ),
                              child: Icon(category.icon, size: 17, color: category.color),
                            ),
                            const SizedBox(width: AppSpacing.sm),
                            Text(category.labelAr, style: theme.textTheme.titleSmall),
                          ],
                        ),
                        StatusBadge(status: report.status),
                      ],
                    ),
                  ],
                ),
              ),
              const Spacer(),
              DsPrimaryButton(
                label: l10n.trackReport,
                icon: Icons.track_changes_rounded,
                onPressed: () => context.go(RoutePaths.reportDetail(report.id)),
              ),
              const SizedBox(height: AppSpacing.md),
              OutlinedButton(
                onPressed: () => context.go(RoutePaths.map),
                style: OutlinedButton.styleFrom(
                  minimumSize: const Size.fromHeight(52),
                  foregroundColor: scheme.primary,
                  side: BorderSide(color: scheme.outlineVariant),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                ),
                child: Text(l10n.backToHome),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
