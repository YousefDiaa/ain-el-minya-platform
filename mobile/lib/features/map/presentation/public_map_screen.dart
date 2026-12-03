import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/widgets/category_icon.dart';
import '../../report/data/models/report_model.dart';
import '../providers/map_provider.dart';
import 'widgets/map_filter_drawer.dart';
import 'widgets/report_summary_sheet.dart';

/// Public incident map: full-bleed OpenStreetMap canvas with the civic design
/// system's floating glass chrome on top (title pill, filter action, category
/// chip and recenter button) instead of a solid app bar.
class PublicMapScreen extends ConsumerStatefulWidget {
  const PublicMapScreen({super.key});

  @override
  ConsumerState<PublicMapScreen> createState() => _PublicMapScreenState();
}

class _PublicMapScreenState extends ConsumerState<PublicMapScreen> {
  late final MapController _mapController;
  final GlobalKey<ScaffoldState> _scaffoldKey = GlobalKey<ScaffoldState>();

  @override
  void initState() {
    super.initState();
    _mapController = MapController();
  }

  void _onFeatureTap(MapReportFeature feature) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) => ReportSummarySheet(
        feature: feature,
        onViewDetails: () {
          Navigator.of(ctx).pop();
          context.push(RoutePaths.reportDetail(feature.id));
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final mapState = ref.watch(mapStateProvider);
    final selected = mapState.selectedCategory;

    final markers = mapState.features.map((feature) {
      final config = CategoryIcon.getCategoryConfig(feature.category);

      return Marker(
        point: LatLng(feature.lat, feature.lng),
        width: 40,
        height: 40,
        child: GestureDetector(
          onTap: () => _onFeatureTap(feature),
          child: Container(
            decoration: BoxDecoration(
              color: config.color,
              shape: BoxShape.circle,
              border: Border.all(color: scheme.surfaceContainerLowest, width: 2.5),
              boxShadow: const [
                BoxShadow(color: Color(0x33000000), blurRadius: 8, offset: Offset(0, 3)),
              ],
            ),
            child: Icon(config.icon, color: Colors.white, size: 20),
          ),
        ),
      );
    }).toList();

    return Scaffold(
      key: _scaffoldKey,
      endDrawer: MapFilterDrawer(
        selectedCategory: selected,
        onSelectCategory: (cat) {
          ref.read(mapStateProvider.notifier).filterCategory(cat);
        },
      ),
      body: Stack(
        children: [
          FlutterMap(
            mapController: _mapController,
            options: MapOptions(
              initialCenter: const LatLng(AppConstants.defaultLat, AppConstants.defaultLng),
              initialZoom: AppConstants.defaultZoom,
              minZoom: 9.0,
              maxZoom: 18.0,
            ),
            children: [
              TileLayer(
                urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                userAgentPackageName: 'eg.gov.elminya.ain_el_minya',
              ),
              MarkerLayer(markers: markers),
            ],
          ),

          // Floating top chrome.
          SafeArea(
            bottom: false,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                AppSpacing.md,
                AppSpacing.page,
                0,
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      _GlassPill(
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(Icons.remove_red_eye_outlined, size: 18, color: scheme.primary),
                            const SizedBox(width: AppSpacing.sm),
                            Text(
                              l10n.appName,
                              style: theme.textTheme.titleMedium,
                            ),
                          ],
                        ),
                      ),
                      const Spacer(),
                      _GlassIconButton(
                        tooltip: 'تصفية الخريطة',
                        onTap: () => _scaffoldKey.currentState?.openEndDrawer(),
                        icon: Icons.tune_rounded,
                        badge: selected != null,
                      ),
                      const SizedBox(width: AppSpacing.sm),
                      _GlassIconButton(
                        tooltip: l10n.retry,
                        onTap: () => ref
                            .read(mapStateProvider.notifier)
                            .fetchMapReports(category: selected),
                        icon: Icons.refresh_rounded,
                      ),
                    ],
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  if (selected != null)
                    _ActiveCategoryChip(
                      category: selected,
                      onClear: () => ref.read(mapStateProvider.notifier).filterCategory(null),
                    ),
                  if (mapState.isLoading) ...[
                    const SizedBox(height: AppSpacing.sm),
                    _GlassPill(
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          SizedBox(
                            width: 14,
                            height: 14,
                            child: CircularProgressIndicator(strokeWidth: 2, color: scheme.primary),
                          ),
                          const SizedBox(width: AppSpacing.sm),
                          Text('جاري تحديث البلاغات...', style: theme.textTheme.labelMedium),
                        ],
                      ),
                    ),
                  ],
                  if (mapState.errorMessage != null) ...[
                    const SizedBox(height: AppSpacing.sm),
                    _GlassPill(
                      tone: scheme.errorContainer,
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.cloud_off_rounded, size: 16, color: scheme.onErrorContainer),
                          const SizedBox(width: AppSpacing.sm),
                          Flexible(
                            child: Text(
                              mapState.errorMessage!,
                              style: theme.textTheme.labelMedium?.copyWith(
                                color: scheme.onErrorContainer,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),

          // Recenter control, clear of the floating navigation dock.
          Positioned(
            bottom: AppSpacing.dockClearance + AppSpacing.sm,
            left: AppSpacing.page,
            child: _GlassIconButton(
              tooltip: 'العودة إلى مركز المنيا',
              onTap: () => _mapController.move(
                const LatLng(AppConstants.defaultLat, AppConstants.defaultLng),
                AppConstants.defaultZoom,
              ),
              icon: Icons.my_location_rounded,
              size: 48,
            ),
          ),
        ],
      ),
    );
  }
}

/// Translucent rounded surface used by the map's floating controls.
class _GlassPill extends StatelessWidget {
  final Widget child;
  final Color? tone;

  const _GlassPill({required this.child, this.tone});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final dark = Theme.of(context).brightness == Brightness.dark;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.sm),
      decoration: BoxDecoration(
        color: tone ?? (dark ? AppColors.dSurfaceContainer : AppColors.lSurfaceLowest).withValues(alpha: 0.92),
        borderRadius: const BorderRadius.all(AppRadius.xl),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
        boxShadow: AppTheme.softShadow(Theme.of(context).brightness),
      ),
      child: child,
    );
  }
}

class _GlassIconButton extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;
  final String? tooltip;
  final bool badge;
  final double size;

  const _GlassIconButton({
    required this.icon,
    required this.onTap,
    this.tooltip,
    this.badge = false,
    this.size = 44,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final dark = Theme.of(context).brightness == Brightness.dark;
    final button = GestureDetector(
      onTap: onTap,
      child: Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          color: (dark ? AppColors.dSurfaceContainer : AppColors.lSurfaceLowest).withValues(alpha: 0.92),
          shape: BoxShape.circle,
          border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
          boxShadow: AppTheme.softShadow(Theme.of(context).brightness),
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            Icon(icon, size: size * 0.45, color: scheme.onSurface),
            if (badge)
              Positioned(
                top: 8,
                right: 9,
                child: Container(
                  width: 8,
                  height: 8,
                  decoration: BoxDecoration(color: scheme.primary, shape: BoxShape.circle),
                ),
              ),
          ],
        ),
      ),
    );
    return tooltip == null ? button : Tooltip(message: tooltip!, child: button);
  }
}

/// Active category filter, shown as a removable pill under the map title.
class _ActiveCategoryChip extends StatelessWidget {
  final String category;
  final VoidCallback onClear;

  const _ActiveCategoryChip({required this.category, required this.onClear});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final config = CategoryIcon.getCategoryConfig(category);
    return Container(
      padding: const EdgeInsetsDirectional.fromSTEB(
        AppSpacing.md,
        AppSpacing.sm,
        AppSpacing.sm,
        AppSpacing.sm,
      ),
      decoration: BoxDecoration(
        color: config.color,
        borderRadius: const BorderRadius.all(AppRadius.full),
        boxShadow: AppTheme.softShadow(theme.brightness),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(config.icon, size: 16, color: Colors.white),
          const SizedBox(width: AppSpacing.sm),
          Text(
            config.labelAr,
            style: theme.textTheme.labelMedium?.copyWith(color: Colors.white),
          ),
          const SizedBox(width: AppSpacing.xs),
          GestureDetector(
            onTap: onClear,
            child: const Padding(
              padding: EdgeInsets.all(2),
              child: Icon(Icons.close_rounded, size: 16, color: Colors.white),
            ),
          ),
        ],
      ),
    );
  }
}
