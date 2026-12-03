import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/widgets/category_icon.dart';
import '../../../core/widgets/ds.dart';
import '../../../core/widgets/status_badge.dart';
import '../providers/my_reports_provider.dart';
import 'widgets/report_timeline.dart';

class ReportDetailScreen extends ConsumerWidget {
  final String reportId;

  const ReportDetailScreen({super.key, required this.reportId});

  String _getFriendlyErrorMessage(Object err) {
    if (err is DioException) {
      if (err.response != null) {
        final data = err.response!.data;
        if (data is Map && data['detail'] is Map) {
          final detail = data['detail'] as Map;
          if (detail['message_ar'] != null) {
            return detail['message_ar'].toString();
          }
        }
        if (err.response!.statusCode == 404) {
          return 'عذراً، لم يتم العثور على هذا البلاغ في النظام.';
        }
        if (err.response!.statusCode == 403) {
          return 'غير مصرح بالوصول إلى تفاصيل هذا البلاغ.';
        }
      }
      if (err.type == DioExceptionType.connectionTimeout ||
          err.type == DioExceptionType.connectionError) {
        return 'تعذر الاتصال بالخادم، يرجى التأكد من تشغيل الخادم والاتصال بالإنترنت.';
      }
    }
    return 'تعذر تحميل بيانات البلاغ، يرجى التحقق من الاتصال والمحاولة مرة أخرى.';
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final detailAsync = ref.watch(reportDetailProvider(reportId));

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          tooltip: l10n.backToHome,
          onPressed: () {
            if (context.canPop()) {
              context.pop();
            } else {
              context.go(RoutePaths.map);
            }
          },
        ),
        title: Text(l10n.trackReport),
      ),
      body: detailAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (err, stack) => DsEmptyState(
          icon: Icons.cloud_off_rounded,
          title: 'تعذر تحميل البلاغ',
          body: _getFriendlyErrorMessage(err),
          action: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              DsPrimaryButton(
                label: l10n.retry,
                icon: Icons.refresh_rounded,
                expanded: false,
                onPressed: () => ref.refresh(reportDetailProvider(reportId)),
              ),
              const SizedBox(width: AppSpacing.sm),
              TextButton.icon(
                onPressed: () => context.go(RoutePaths.map),
                icon: const Icon(Icons.home_outlined, size: 18),
                label: Text(l10n.backToHome),
              ),
            ],
          ),
        ),
        data: (detail) {
          final report = detail.report;
          final theme = Theme.of(context);
          final scheme = theme.colorScheme;
          final category = CategoryIcon.getCategoryConfig(report.category);
          final hasResolution = detail.resolvedAt != null || detail.resolutionNote != null;

          return SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(
              AppSpacing.page,
              AppSpacing.sm,
              AppSpacing.page,
              AppSpacing.section,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // 1. Identity card.
                DsCard(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Container(
                            width: 44,
                            height: 44,
                            decoration: BoxDecoration(
                              color: category.color.withValues(alpha: 0.12),
                              shape: BoxShape.circle,
                            ),
                            child: Icon(category.icon, size: 22, color: category.color),
                          ),
                          const SizedBox(width: AppSpacing.md),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(category.labelAr, style: theme.textTheme.titleMedium),
                                const SizedBox(height: 2),
                                Text(
                                  report.reportNumber,
                                  textDirection: TextDirection.ltr,
                                  style: TextStyle(
                                    fontFamily: AppTheme.monoFamily,
                                    fontSize: 12,
                                    color: scheme.onSurfaceVariant,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          StatusBadge(status: report.status),
                        ],
                      ),
                      const SizedBox(height: AppSpacing.lg),
                      Divider(height: 1, color: scheme.outlineVariant.withValues(alpha: 0.4)),
                      const SizedBox(height: AppSpacing.lg),
                      Text(
                        report.description,
                        style: theme.textTheme.bodyMedium?.copyWith(height: 1.6),
                      ),
                      const SizedBox(height: AppSpacing.md),
                      Row(
                        children: [
                          Icon(Icons.schedule_rounded, size: 15, color: scheme.onSurfaceVariant),
                          const SizedBox(width: AppSpacing.xs),
                          Expanded(
                            child: Text(
                              Formatters.formatDateTime(report.createdAt),
                              style: theme.textTheme.labelMedium?.copyWith(
                                color: scheme.onSurfaceVariant,
                              ),
                            ),
                          ),
                          if (report.upvoteCount > 0) ...[
                            Icon(Icons.thumb_up_alt_outlined, size: 15, color: scheme.primary),
                            const SizedBox(width: AppSpacing.xs),
                            Text(
                              '${report.upvoteCount} تأييد',
                              style: theme.textTheme.labelMedium?.copyWith(
                                color: scheme.primary,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ],
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: AppSpacing.lg),

                // 2. Evidence photo.
                if (report.fullPhotoUrl.isNotEmpty)
                  DsCard(
                    padding: EdgeInsets.zero,
                    radius: 20,
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(20),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Image.network(
                            report.fullPhotoUrl,
                            height: 220,
                            width: double.infinity,
                            fit: BoxFit.cover,
                            errorBuilder: (ctx, err, stack) => Container(
                              height: 140,
                              color: scheme.surfaceContainerLow,
                              child: Center(
                                child: Icon(Icons.image_not_supported_outlined,
                                    color: scheme.onSurfaceVariant),
                              ),
                            ),
                          ),
                          Padding(
                            padding: const EdgeInsets.all(AppSpacing.md),
                            child: Row(
                              children: [
                                Icon(Icons.place_outlined, size: 15, color: scheme.onSurfaceVariant),
                                const SizedBox(width: AppSpacing.xs),
                                Text(
                                  Formatters.formatCoordinates(report.lat, report.lng),
                                  textDirection: TextDirection.ltr,
                                  style: TextStyle(
                                    fontFamily: AppTheme.monoFamily,
                                    fontSize: 11.5,
                                    color: scheme.onSurfaceVariant,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                if (report.fullPhotoUrl.isNotEmpty) const SizedBox(height: AppSpacing.lg),

                // 3. Resolution.
                if (hasResolution)
                  DsCard(
                    padding: const EdgeInsets.all(AppSpacing.lg),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Container(
                              width: 32,
                              height: 32,
                              decoration: BoxDecoration(
                                color: AppColors.successBg(theme.brightness),
                                shape: BoxShape.circle,
                              ),
                              child: Icon(Icons.check_rounded,
                                  size: 18, color: AppColors.successFg(theme.brightness)),
                            ),
                            const SizedBox(width: AppSpacing.sm),
                            Expanded(
                              child: Text(
                                'تم حل ومعالجة البلاغ',
                                style: theme.textTheme.titleSmall?.copyWith(
                                  color: AppColors.successFg(theme.brightness),
                                ),
                              ),
                            ),
                          ],
                        ),
                        if (detail.resolutionNote != null) ...[
                          const SizedBox(height: AppSpacing.md),
                          Text(detail.resolutionNote!, style: theme.textTheme.bodyMedium),
                        ],
                        if (detail.fullResolutionPhotoUrl != null) ...[
                          const SizedBox(height: AppSpacing.md),
                          ClipRRect(
                            borderRadius: BorderRadius.circular(12),
                            child: Image.network(
                              detail.fullResolutionPhotoUrl!,
                              height: 170,
                              width: double.infinity,
                              fit: BoxFit.cover,
                              errorBuilder: (ctx, err, stack) => const SizedBox(),
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                if (hasResolution) const SizedBox(height: AppSpacing.xl),

                // 4. Follow-up history.
                Text('سجل المتابعة والتنفيذ', style: theme.textTheme.titleMedium),
                const SizedBox(height: AppSpacing.md),
                ReportTimeline(history: detail.history),
              ],
            ),
          );
        },
      ),
    );
  }
}
