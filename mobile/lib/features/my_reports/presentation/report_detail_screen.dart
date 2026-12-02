import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/widgets/category_icon.dart';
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
        error: (err, stack) => Center(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24.0),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.info_outline_rounded, size: 56, color: Colors.amber),
                const SizedBox(height: 16),
                Text(
                  _getFriendlyErrorMessage(err),
                  textAlign: TextAlign.center,
                  style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, height: 1.4),
                ),
                const SizedBox(height: 20),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    ElevatedButton.icon(
                      onPressed: () => ref.refresh(reportDetailProvider(reportId)),
                      icon: const Icon(Icons.refresh_rounded),
                      label: Text(l10n.retry),
                    ),
                    const SizedBox(width: 12),
                    OutlinedButton.icon(
                      onPressed: () => context.go(RoutePaths.map),
                      icon: const Icon(Icons.home_outlined),
                      label: Text(l10n.backToHome),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
        data: (detail) {
          final report = detail.report;

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // 1. Report Header Card
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              report.reportNumber,
                              style: const TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                                color: AppTheme.civicGreen,
                              ),
                            ),
                            StatusBadge(status: report.status),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            CategoryIcon(category: report.category, size: 36),
                            const SizedBox(width: 10),
                            Text(
                              CategoryIcon.getCategoryConfig(report.category).labelAr,
                              style: const TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ],
                        ),
                        const Divider(height: 24),
                        Text(
                          report.description,
                          style: const TextStyle(fontSize: 14, height: 1.5),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              'تاريخ التسجيل: ${Formatters.formatDateTime(report.createdAt)}',
                              style: TextStyle(fontSize: 12, color: Colors.grey[600]),
                            ),
                            if (report.upvoteCount > 0)
                              Text(
                                '${report.upvoteCount} تأييد',
                                style: const TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                  color: AppTheme.civicGreen,
                                ),
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),

                // 2. Incident Photo
                if (report.fullPhotoUrl.isNotEmpty)
                  Card(
                    clipBehavior: Clip.antiAlias,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Image.network(
                          report.fullPhotoUrl,
                          height: 220,
                          width: double.infinity,
                          fit: BoxFit.cover,
                          errorBuilder: (ctx, err, stack) => Container(
                            height: 120,
                            color: Colors.grey.shade200,
                            child: const Center(
                              child: Text('صورة البلاغ الموثقة', style: TextStyle(color: Colors.grey)),
                            ),
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.all(8.0),
                          child: Text(
                            'الموقع: ${Formatters.formatCoordinates(report.lat, report.lng)}',
                            style: TextStyle(fontSize: 11, color: Colors.grey[600]),
                          ),
                        ),
                      ],
                    ),
                  ),
                const SizedBox(height: 16),

                // 3. Resolution Section (if resolved)
                if (detail.resolvedAt != null || detail.resolutionNote != null)
                  Card(
                    color: Colors.green.shade50,
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Row(
                            children: [
                              Icon(Icons.check_circle_rounded, color: Colors.green),
                              SizedBox(width: 8),
                              Text(
                                'تم حل ومعالجة البلاغ',
                                style: TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.bold,
                                  color: Colors.green,
                                ),
                              ),
                            ],
                          ),
                          if (detail.resolutionNote != null) ...[
                            const SizedBox(height: 8),
                            Text(
                              detail.resolutionNote!,
                              style: const TextStyle(fontSize: 13),
                            ),
                          ],
                          if (detail.fullResolutionPhotoUrl != null) ...[
                            const SizedBox(height: 12),
                            ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: Image.network(
                                detail.fullResolutionPhotoUrl!,
                                height: 160,
                                width: double.infinity,
                                fit: BoxFit.cover,
                                errorBuilder: (ctx, err, stack) => const SizedBox(),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ),
                const SizedBox(height: 20),

                // 4. Audit History Timeline
                const Text(
                  'سجل المتابعة والتنفيذ',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                ReportTimeline(history: detail.history),
              ],
            ),
          );
        },
      ),
    );
  }
}
