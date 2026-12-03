import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/network/api_service.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/widgets/ds.dart';
import '../models/notification_model.dart';

final notificationsProvider = FutureProvider.autoDispose<List<NotificationModel>>((ref) async {
  final api = ref.watch(apiServiceProvider);
  final response = await api.getNotifications();
  if (response.statusCode == 200 && response.data != null) {
    return (response.data as List<dynamic>)
        .map((e) => NotificationModel.fromJson(e as Map<String, dynamic>))
        .toList();
  }
  return [];
});

class NotificationsScreen extends ConsumerWidget {
  const NotificationsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final asyncNotifications = ref.watch(notificationsProvider);

    return Scaffold(
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            DsPageHeader(title: l10n.navNotifications),
            Expanded(
              child: asyncNotifications.when(
                loading: () => const Center(child: CircularProgressIndicator()),
                error: (err, stack) => Center(
                  child: Padding(
                    padding: const EdgeInsets.all(AppSpacing.page),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(Icons.error_outline_rounded,
                            size: 40, color: Theme.of(context).colorScheme.onSurfaceVariant),
                        const SizedBox(height: AppSpacing.md),
                        Text('حدث خطأ أثناء تحميل الإشعارات', textAlign: TextAlign.center),
                        const SizedBox(height: AppSpacing.md),
                        SizedBox(
                          width: 160,
                          child: DsPrimaryButton(
                            label: l10n.retry,
                            onPressed: () => ref.refresh(notificationsProvider),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                data: (notifications) {
                  if (notifications.isEmpty) {
                    return const DsEmptyState(
                      icon: Icons.notifications_none_rounded,
                      title: 'لا توجد إشعارات بعد',
                      body: 'ستصلك هنا تحديثات حالة بلاغاتك لحظة بلحظة.',
                    );
                  }
                  return RefreshIndicator(
                    onRefresh: () async => ref.refresh(notificationsProvider),
                    child: ListView.separated(
                      padding: const EdgeInsets.fromLTRB(
                        AppSpacing.page,
                        0,
                        AppSpacing.page,
                        AppSpacing.dockClearance,
                      ),
                      itemCount: notifications.length,
                      separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.md),
                      itemBuilder: (context, index) =>
                          _NotificationCard(notification: notifications[index]),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NotificationCard extends StatelessWidget {
  final NotificationModel notification;

  const _NotificationCard({required this.notification});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final unread = !notification.isRead;

    return DsCard(
      onTap: () {
        if (notification.reportId != null && notification.reportId!.isNotEmpty) {
          context.push(RoutePaths.reportDetail(notification.reportId!));
        }
      },
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              color: unread
                  ? scheme.secondaryContainer.withValues(alpha: 0.6)
                  : scheme.surfaceContainerHigh,
              shape: BoxShape.circle,
            ),
            child: Icon(
              Icons.notifications_rounded,
              size: 20,
              color: unread ? scheme.primary : scheme.onSurfaceVariant,
            ),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  notification.title,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: unread ? FontWeight.w600 : FontWeight.w500,
                  ),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  notification.body,
                  style: theme.textTheme.bodyMedium?.copyWith(color: scheme.onSurfaceVariant),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  Formatters.formatArabicDate(notification.createdAt),
                  style: theme.textTheme.labelMedium?.copyWith(color: scheme.onSurfaceVariant),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
