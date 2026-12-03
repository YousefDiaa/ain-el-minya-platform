import 'package:flutter/material.dart';

import '../../../../core/config/theme.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/category_icon.dart';
import '../../../../core/widgets/ds.dart';
import '../../../../core/widgets/status_badge.dart';
import '../../../report/data/models/report_model.dart';

/// Report row card: 80x80 thumbnail, category title, status pill, place and
/// Arabic date, as specified by the civic design system.
class ReportCard extends StatelessWidget {
  final ReportModel report;
  final VoidCallback onTap;

  const ReportCard({
    super.key,
    required this.report,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final category = CategoryIcon.getCategoryConfig(report.category);
    final place = (report.address?.trim().isNotEmpty ?? false)
        ? report.address!.trim()
        : (report.district?.trim().isNotEmpty ?? false)
            ? report.district!.trim()
            : 'محافظة المنيا';

    return DsCard(
      onTap: onTap,
      padding: const EdgeInsets.all(AppSpacing.md),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(12),
            child: SizedBox(
              width: 80,
              height: 80,
              child: report.photoUrl != null && report.photoUrl!.isNotEmpty
                  ? Image.network(
                      report.fullPhotoUrl,
                      fit: BoxFit.cover,
                      errorBuilder: (_, __, ___) => _placeholder(context, category),
                    )
                  : _placeholder(context, category),
            ),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        category.labelAr,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: theme.textTheme.titleMedium,
                      ),
                    ),
                    const SizedBox(width: AppSpacing.xs),
                    StatusBadge(status: report.status),
                  ],
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  place,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: theme.textTheme.bodyMedium?.copyWith(color: scheme.onSurfaceVariant),
                ),
                const SizedBox(height: 2),
                Text(
                  Formatters.formatArabicDate(report.createdAt),
                  style: theme.textTheme.labelMedium?.copyWith(color: scheme.onSurfaceVariant),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _placeholder(BuildContext context, CategoryConfig category) {
    final scheme = Theme.of(context).colorScheme;
    return ColoredBox(
      color: scheme.secondaryContainer.withValues(alpha: 0.5),
      child: Icon(category.icon, size: 32, color: scheme.primary),
    );
  }
}
