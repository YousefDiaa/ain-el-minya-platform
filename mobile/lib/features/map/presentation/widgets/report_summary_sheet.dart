import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../../core/config/theme.dart';
import '../../../../core/l10n/app_localizations.dart';
import '../../../../core/widgets/category_icon.dart';
import '../../../../core/widgets/status_badge.dart';
import '../../../report/data/models/report_model.dart';
import '../../providers/map_provider.dart';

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
    final categoryConfig = CategoryIcon.getCategoryConfig(feature.category);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: const BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Drag handle
            Center(
              child: Container(
                width: 40,
                height: 4,
                margin: const EdgeInsets.only(bottom: 16),
                decoration: BoxDecoration(
                  color: Colors.grey.shade300,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ),

            // Header
            Row(
              children: [
                CategoryIcon(category: feature.category, size: 40),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        feature.reportNumber,
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: AppTheme.civicGreen,
                        ),
                      ),
                      Text(
                        categoryConfig.labelAr,
                        style: TextStyle(fontSize: 13, color: Colors.grey[600]),
                      ),
                    ],
                  ),
                ),
                StatusBadge(status: feature.status),
              ],
            ),
            const Divider(height: 24),

            // Details
            if (feature.district != null && feature.district!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(bottom: 8.0),
                child: Row(
                  children: [
                    const Icon(Icons.location_city_rounded, size: 16, color: Colors.grey),
                    const SizedBox(width: 6),
                    Text(
                      'المركز / الحي: ${feature.district}',
                      style: const TextStyle(fontSize: 13),
                    ),
                  ],
                ),
              ),

            Row(
              children: [
                const Icon(Icons.thumb_up_alt_outlined, size: 16, color: AppTheme.civicGreen),
                const SizedBox(width: 6),
                Text(
                  '${feature.upvoteCount} مواطن أيدوا هذا البلاغ',
                  style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                ),
              ],
            ),
            const SizedBox(height: 20),

            // Actions
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () async {
                      final success = await ref
                          .read(mapStateProvider.notifier)
                          .upvoteReport(feature.id);
                      if (context.mounted) {
                        Navigator.of(context).pop();
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text(
                              success ? 'تم تأييد البلاغ بنجاح' : 'سبق لك تأييد هذا البلاغ أو حدث خطأ',
                            ),
                          ),
                        );
                      }
                    },
                    icon: const Icon(Icons.thumb_up_alt_outlined),
                    label: Text(l10n.upvote),
                  ),
                ),
                if (onViewDetails != null) ...[
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton(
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
    );
  }
}
