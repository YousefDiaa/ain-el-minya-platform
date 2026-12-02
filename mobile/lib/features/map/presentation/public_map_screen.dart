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

class PublicMapScreen extends ConsumerStatefulWidget {
  const PublicMapScreen({super.key});

  @override
  ConsumerState<PublicMapScreen> createState() => _PublicMapScreenState();
}

class _PublicMapScreenState extends ConsumerState<PublicMapScreen> {
  late final MapController _mapController;

  @override
  void initState() {
    super.initState();
    _mapController = MapController();
  }

  void _onFeatureTap(MapReportFeature feature) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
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
    final mapState = ref.watch(mapStateProvider);

    // Build markers from features
    final markers = mapState.features.map((feature) {
      final config = CategoryIcon.getCategoryConfig(feature.category);

      return Marker(
        point: LatLng(feature.lat, feature.lng),
        width: 38,
        height: 38,
        child: GestureDetector(
          onTap: () => _onFeatureTap(feature),
          child: Container(
            decoration: BoxDecoration(
              color: config.color,
              shape: BoxShape.circle,
              border: Border.all(color: Colors.white, width: 2),
              boxShadow: const [
                BoxShadow(
                  color: Colors.black26,
                  blurRadius: 4,
                  offset: Offset(0, 2),
                ),
              ],
            ),
            child: Icon(
              config.icon,
              color: Colors.white,
              size: 20,
            ),
          ),
        ),
      );
    }).toList();

    return Scaffold(
      endDrawer: MapFilterDrawer(
        selectedCategory: mapState.selectedCategory,
        onSelectCategory: (cat) {
          ref.read(mapStateProvider.notifier).filterCategory(cat);
        },
      ),
      appBar: AppBar(
        title: Text(l10n.appName),
        actions: [
          Builder(
            builder: (ctx) => IconButton(
              icon: Badge(
                isLabelVisible: mapState.selectedCategory != null,
                child: const Icon(Icons.filter_alt_outlined),
              ),
              tooltip: 'تصفية الفئات',
              onPressed: () => Scaffold.of(ctx).openEndDrawer(),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            tooltip: l10n.retry,
            onPressed: () => ref.read(mapStateProvider.notifier).fetchMapReports(
                  category: mapState.selectedCategory,
                ),
          ),
        ],
      ),
      body: Stack(
        children: [
          // 1. FlutterMap OpenStreetMap
          FlutterMap(
            mapController: _mapController,
            options: MapOptions(
              initialCenter: const LatLng(
                AppConstants.defaultLat,
                AppConstants.defaultLng,
              ),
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

          // 2. Loading overlay
          if (mapState.isLoading)
            Positioned(
              top: 12,
              right: 12,
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: Colors.black87,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    SizedBox(
                      width: 14,
                      height: 14,
                      child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                    ),
                    SizedBox(width: 8),
                    Text('جاري التحديث...', style: TextStyle(color: Colors.white, fontSize: 12)),
                  ],
                ),
              ),
            ),

          // 3. Active filter chip
          if (mapState.selectedCategory != null)
            Positioned(
              top: 12,
              left: 12,
              child: Chip(
                avatar: Icon(
                  CategoryIcon.getCategoryConfig(mapState.selectedCategory!).icon,
                  size: 16,
                  color: Colors.white,
                ),
                label: Text(
                  CategoryIcon.getCategoryConfig(mapState.selectedCategory!).labelAr,
                  style: const TextStyle(color: Colors.white, fontSize: 12),
                ),
                backgroundColor: CategoryIcon.getCategoryConfig(mapState.selectedCategory!).color,
                deleteIconColor: Colors.white,
                onDeleted: () {
                  ref.read(mapStateProvider.notifier).filterCategory(null);
                },
              ),
            ),

          // 4. Center GPS reset button
          Positioned(
            bottom: 24,
            left: 16,
            child: FloatingActionButton.small(
              heroTag: 'recenter_map',
              backgroundColor: Colors.white,
              foregroundColor: AppTheme.civicGreen,
              onPressed: () {
                _mapController.move(
                  const LatLng(AppConstants.defaultLat, AppConstants.defaultLng),
                  AppConstants.defaultZoom,
                );
              },
              child: const Icon(Icons.my_location_rounded),
            ),
          ),
        ],
      ),
    );
  }
}
