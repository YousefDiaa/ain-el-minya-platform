import 'package:flutter/material.dart';
import '../../../../core/config/theme.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/status_badge.dart';
import '../../../report/data/models/report_model.dart';

/// Vertical audit trail of status changes, styled with the civic design
/// system's connector, tinted nodes and soft note blocks.
class ReportTimeline extends StatelessWidget {
  final List<ReportStatusHistoryItem> history;

  const ReportTimeline({super.key, required this.history});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;

    if (history.isEmpty) {
      return DsNote(
        icon: Icons.history_rounded,
        text: 'لا يوجد سجل حركات مسجل بعد.',
      );
    }

    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      padding: EdgeInsets.zero,
      itemCount: history.length,
      itemBuilder: (context, index) {
        final item = history[index];
        final isLast = index == history.length - 1;
        final isLatest = index == 0;

        return IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Column(
                children: [
                  Container(
                    width: 14,
                    height: 14,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: isLatest ? scheme.primary : scheme.outlineVariant,
                      border: Border.all(color: scheme.surface, width: 2.5),
                    ),
                  ),
                  if (!isLast)
                    Expanded(
                      child: Container(
                        width: 2,
                        color: scheme.outlineVariant.withValues(alpha: 0.6),
                      ),
                    ),
                ],
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.only(bottom: AppSpacing.lg),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          StatusBadge(status: item.status),
                          const Spacer(),
                          Text(
                            Formatters.formatDateTime(item.createdAt),
                            style: theme.textTheme.labelSmall?.copyWith(
                              color: scheme.onSurfaceVariant,
                            ),
                          ),
                        ],
                      ),
                      if (item.note != null && item.note!.isNotEmpty) ...[
                        const SizedBox(height: AppSpacing.sm),
                        Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(AppSpacing.md),
                          decoration: BoxDecoration(
                            color: scheme.surfaceContainerLow,
                            borderRadius: const BorderRadius.all(AppRadius.base),
                          ),
                          child: Text(item.note!, style: theme.textTheme.bodySmall?.copyWith(
                            color: scheme.onSurface,
                          )),
                        ),
                      ],
                      if (item.createdByName != null && item.createdByName!.isNotEmpty) ...[
                        const SizedBox(height: AppSpacing.xs),
                        Text(
                          'بواسطة: ${item.createdByName}',
                          style: theme.textTheme.labelSmall?.copyWith(
                            color: scheme.onSurfaceVariant,
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

/// Small inline note block used when a list section has nothing to show.
class DsNote extends StatelessWidget {
  final IconData icon;
  final String text;

  const DsNote({super.key, required this.icon, required this.text});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: const BorderRadius.all(AppRadius.md),
      ),
      child: Row(
        children: [
          Icon(icon, size: 18, color: scheme.onSurfaceVariant),
          const SizedBox(width: AppSpacing.sm),
          Expanded(
            child: Text(
              text,
              style: theme.textTheme.bodySmall?.copyWith(color: scheme.onSurfaceVariant),
            ),
          ),
        ],
      ),
    );
  }
}
