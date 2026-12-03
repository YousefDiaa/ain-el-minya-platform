import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/widgets/ds.dart';
import '../../../core/widgets/status_badge.dart';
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
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            DsPageHeader(title: l10n.navMyReports),
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                0,
                AppSpacing.page,
                AppSpacing.lg,
              ),
              child: Row(
                children: _filterStatuses.map((status) {
                  final isSelected = state.selectedStatus == status;
                  final label = status == null ? 'الكل' : StatusBadge.labelFor(status);
                  return Padding(
                    padding: const EdgeInsetsDirectional.only(end: AppSpacing.sm),
                    child: DsFilterChip(
                      label: label,
                      selected: isSelected,
                      onTap: () => ref
                          .read(myReportsProvider.notifier)
                          .filterByStatus(isSelected ? null : status),
                    ),
                  );
                }).toList(),
              ),
            ),
            Expanded(child: _body(context, l10n, state)),
          ],
        ),
      ),
    );
  }

  Widget _body(BuildContext context, AppLocalizations l10n, MyReportsState state) {
    if (state.isLoading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (state.errorMessage != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.page),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.cloud_off_rounded, size: 40, color: Theme.of(context).colorScheme.onSurfaceVariant),
              const SizedBox(height: AppSpacing.md),
              Text(state.errorMessage!, textAlign: TextAlign.center),
              const SizedBox(height: AppSpacing.md),
              SizedBox(
                width: 160,
                child: DsPrimaryButton(
                  label: l10n.retry,
                  onPressed: () => ref.read(myReportsProvider.notifier).fetchReports(),
                ),
              ),
            ],
          ),
        ),
      );
    }
    if (state.reports.isEmpty) {
      return DsEmptyState(
        icon: Icons.assignment_turned_in_rounded,
        title: 'لا توجد بلاغات بعد',
        body: 'عندما ترسل بلاغاً عن مشكلة في حيّك، ستظهر هنا لمتابعة خطوات حلها أولاً بأول.',
        action: DsPrimaryButton(
          label: 'تقديم بلاغ جديد',
          icon: Icons.photo_camera_rounded,
          expanded: false,
          onPressed: () => context.push(RoutePaths.reportCamera),
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: () =>
          ref.read(myReportsProvider.notifier).fetchReports(status: state.selectedStatus),
      child: ListView.separated(
        padding: const EdgeInsets.fromLTRB(
          AppSpacing.page,
          0,
          AppSpacing.page,
          AppSpacing.dockClearance,
        ),
        itemCount: state.reports.length,
        separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.md),
        itemBuilder: (context, index) {
          final report = state.reports[index];
          return ReportCard(
            report: report,
            onTap: () => context.push(RoutePaths.reportDetail(report.id)),
          );
        },
      ),
    );
  }
}
