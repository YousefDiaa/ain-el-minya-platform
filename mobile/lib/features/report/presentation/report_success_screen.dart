import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/widgets/category_icon.dart';
import '../../../core/widgets/status_badge.dart';
import '../data/models/report_model.dart';

class ReportSuccessScreen extends StatelessWidget {
  final ReportModel report;

  const ReportSuccessScreen({super.key, required this.report});

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Spacer(),
              // Success Icon
              Container(
                width: 90,
                height: 90,
                decoration: BoxDecoration(
                  color: AppTheme.civicGreen.withValues(alpha: 0.12),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.check_circle_rounded,
                  color: AppTheme.civicGreen,
                  size: 64,
                ),
              ),
              const SizedBox(height: 24),

              Text(
                l10n.reportSuccessTitle,
                textAlign: TextAlign.center,
                style: const TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.bold,
                  color: AppTheme.civicGreen,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                l10n.reportSuccessSubtitle,
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 14, color: Colors.grey[600]),
              ),
              const SizedBox(height: 32),

              // Report summary card
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            l10n.reportNumber,
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                          Text(
                            report.reportNumber,
                            style: const TextStyle(
                              fontWeight: FontWeight.bold,
                              fontSize: 16,
                              color: AppTheme.civicGreen,
                            ),
                          ),
                        ],
                      ),
                      const Divider(height: 24),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Row(
                            children: [
                              CategoryIcon(category: report.category, size: 32),
                              const SizedBox(width: 8),
                              Text(
                                CategoryIcon.getCategoryConfig(report.category).labelAr,
                                style: const TextStyle(fontWeight: FontWeight.w600),
                              ),
                            ],
                          ),
                          StatusBadge(status: report.status),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const Spacer(),

              // Action buttons
              ElevatedButton.icon(
                onPressed: () {
                  context.go(RoutePaths.reportDetail(report.id));
                },
                icon: const Icon(Icons.track_changes_rounded),
                label: Text(l10n.trackReport),
              ),
              const SizedBox(height: 12),
              OutlinedButton(
                onPressed: () {
                  context.go(RoutePaths.map);
                },
                child: Text(l10n.backToHome),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
