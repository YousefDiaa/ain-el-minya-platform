import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/l10n/l10n_provider.dart';
import '../../auth/providers/auth_provider.dart';
import '../../report/data/offline_queue_service.dart';

class ProfileScreen extends ConsumerWidget {
  /// Falls back to a friendly label when the backend has no real name and
  /// echoes the phone number back as the display name.
  static String _displayName(String? raw) {
    final name = (raw ?? '').trim();
    final withoutPhoneChars = name.replaceAll(RegExp(r'[+\-\s\d]'), '');
    if (name.isEmpty || withoutPhoneChars.isEmpty) return 'مواطن المنيا';
    return name;
  }

  static String _roleLabel(String? role) {
    switch ((role ?? '').toLowerCase()) {
      case 'citizen':
        return 'مواطن';
      case 'admin':
        return 'مسؤول';
      case 'super_admin':
        return 'مسؤول أعلى';
      case 'employee':
      case 'staff':
        return 'موظف';
      default:
        return 'مواطن';
    }
  }

  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final authState = ref.watch(authStateProvider);
    final locale = ref.watch(localeProvider);
    final user = authState.user;
    final offlineService = ref.watch(offlineQueueServiceProvider);
    final offlineDrafts = offlineService.getAllDrafts();

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.navProfile),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            // User Avatar Card
            Card(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Row(
                  children: [
                    CircleAvatar(
                      radius: 36,
                      backgroundColor: AppTheme.civicGreen.withValues(alpha: 0.15),
                      child: const Icon(Icons.person, size: 40, color: AppTheme.civicGreen),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            _displayName(user?.displayName),
                            style: const TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            user?.phone ?? '',
                            style: TextStyle(
                              fontSize: 14,
                              color: Colors.grey[600],
                            ),
                            textDirection: TextDirection.ltr,
                          ),
                          const SizedBox(height: 6),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                            decoration: BoxDecoration(
                              color: AppTheme.civicGreen.withValues(alpha: 0.1),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(
                              'الدور: ${_roleLabel(user?.role)}',
                              style: const TextStyle(
                                fontSize: 11,
                                color: AppTheme.civicGreen,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),

            // Settings Group
            Card(
              child: Column(
                children: [
                  // Language Switcher
                  ListTile(
                    leading: const Icon(Icons.language_rounded, color: AppTheme.civicGreen),
                    title: Text(l10n.language),
                    subtitle: Text(locale.languageCode == 'ar' ? l10n.langArabic : l10n.langEnglish),
                    trailing: Switch(
                      value: locale.languageCode == 'en',
                      activeColor: AppTheme.civicGreen,
                      onChanged: (_) {
                        ref.read(localeProvider.notifier).toggleLocale();
                      },
                    ),
                  ),
                  const Divider(height: 1),

                  // Offline Drafts Count
                  ListTile(
                    leading: const Icon(Icons.cloud_queue_rounded, color: Colors.blueGrey),
                    title: Text(l10n.offlineQueueTitle),
                    subtitle: Text('${offlineDrafts.length} مسودة محفوظة محلياً'),
                    trailing: offlineDrafts.isNotEmpty
                        ? TextButton(
                            onPressed: () async {
                              final count = await offlineService.syncPendingDrafts();
                              if (context.mounted) {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  SnackBar(content: Text('تمت مزامنة $count بلاغ بنجاح')),
                                );
                              }
                            },
                            child: const Text('مزامنة الآن'),
                          )
                        : null,
                  ),
                  const Divider(height: 1),

                  // App Version
                  const ListTile(
                    leading: Icon(Icons.info_outline_rounded, color: Colors.grey),
                    title: Text('إصدار التطبيق'),
                    subtitle: Text(AppConstants.appVersion),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),

            // Logout Button
            ElevatedButton.styleFrom(
              backgroundColor: Colors.red.shade700,
              foregroundColor: Colors.white,
            ).let((style) => ElevatedButton.icon(
                  style: style,
                  onPressed: () {
                    showDialog(
                      context: context,
                      builder: (ctx) => AlertDialog(
                        title: Text(l10n.logout),
                        content: Text(l10n.logoutConfirm),
                        actions: [
                          TextButton(
                            onPressed: () => Navigator.of(ctx).pop(),
                            child: Text(l10n.cancel),
                          ),
                          ElevatedButton(
                            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
                            onPressed: () {
                              Navigator.of(ctx).pop();
                              ref.read(authStateProvider.notifier).logout();
                            },
                            child: Text(l10n.logout),
                          ),
                        ],
                      ),
                    );
                  },
                  icon: const Icon(Icons.logout_rounded),
                  label: Text(l10n.logout),
                )),
          ],
        ),
      ),
    );
  }
}

extension _LetExt<T> on T {
  R let<R>(R Function(T) op) => op(this);
}
