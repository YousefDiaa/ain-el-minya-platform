import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../providers/my_reports_provider.dart';
import 'widgets/report_card.dart';

class MyReportsScreen extends ConsumerStatefulWidget {
  const MyReportsScreen({super.key});

  @override
  ConsumerState<MyReportsScreen> createState() => _MyReportsScreenState();
}

class _MyReportsScreenState extends ConsumerState<MyReportsScreen> {
  final List<String?> _filterStatuses = [
    null,
    'submitted',
    'in_progress',
    'resolved',
    'rejected',
  ];

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final state = ref.watch(myReportsProvider);

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.navMyReports),
      ),
      body: Column(
        children: [
          // Filter Chips
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Row(
              children: _filterStatuses.map((status) {
                final isSelected = state.selectedStatus == status;
                final label = status == null
                    ? 'الكل'
                    : _getStatusFilterLabel(status, l10n);

                return Padding(
                  padding: const EdgeInsets.only(left: 8),
                  child: FilterChip(
                    label: Text(label),
                    selected: isSelected,
                    selectedColor: AppTheme.civicGreen.withValues(alpha: 0.2),
                    checkmarkColor: AppTheme.civicGreen,
                    onSelected: (selected) {
                      ref.read(myReportsProvider.notifier).filterByStatus(
                            selected ? status : null,
                          );
                    },
                  ),
                );
              }).toList(),
            ),
          ),

          // Content
          Expanded(
            child: state.isLoading
                ? const Center(child: CircularProgressIndicator())
                : state.errorMessage != null
                    ? Center(
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(Icons.cloud_off_rounded, size: 48, color: Colors.grey),
                            const SizedBox(height: 12),
                            Text(state.errorMessage!),
                            const SizedBox(height: 12),
                            ElevatedButton(
                              onPressed: () => ref.read(myReportsProvider.notifier).fetchReports(),
                              child: Text(l10n.retry),
                            ),
                          ],
                        ),
                      )
                    : state.reports.isEmpty
                        ? Center(
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                const Icon(Icons.assignment_outlined, size: 64, color: Colors.grey),
                                const SizedBox(height: 16),
                                const Text(
                                  'لا توجد بلاغات مسجلة حالياً',
                                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                                ),
                                const SizedBox(height: 16),
                                ElevatedButton.icon(
                                  onPressed: () => context.push(RoutePaths.reportCamera),
                                  icon: const Icon(Icons.add_a_photo_rounded),
                                  label: Text(l10n.navNewReport),
                                ),
                              ],
                            ),
                          )
                        : RefreshIndicator(
                            onRefresh: () => ref.read(myReportsProvider.notifier).fetchReports(status: state.selectedStatus),
                            child: ListView.builder(
                              itemCount: state.reports.length,
                              itemBuilder: (context, index) {
                                final report = state.reports[index];
                                return ReportCard(
                                  report: report,
                                  onTap: () {
                                    context.push(RoutePaths.reportDetail(report.id));
                                  },
                                );
                              },
                            ),
                          ),
          ),
        ],
      ),
    );
  }

  String _getStatusFilterLabel(String status, AppLocalizations l10n) {
    switch (status) {
      case 'submitted':
        return l10n.statusSubmitted;
      case 'in_progress':
        return l10n.statusInProgress;
      case 'resolved':
        return l10n.statusResolved;
      case 'rejected':
        return l10n.statusRejected;
      default:
        return status;
    }
  }
}
