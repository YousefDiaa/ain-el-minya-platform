import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'core/config/theme.dart';
import 'core/l10n/app_localizations.dart';
import 'core/l10n/l10n_provider.dart';
import 'core/router/app_router.dart';
import 'features/report/data/offline_queue_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Initialize offline storage vault
  await Hive.initFlutter();

  final container = ProviderContainer();
  // Initialize offline queue background service
  await container.read(offlineQueueServiceProvider).init();

  runApp(
    UncontrolledProviderScope(
      container: container,
      child: const AinElMinyaApp(),
    ),
  );
}

class AinElMinyaApp extends ConsumerWidget {
  const AinElMinyaApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);
    final locale = ref.watch(localeProvider);

    return MaterialApp.router(
      title: 'عين المنيا',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: ThemeMode.system,
      locale: locale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      routerConfig: router,
    );
  }
}
