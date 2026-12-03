import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/utils/geo_bounds_validator.dart';
import '../../../core/utils/validators.dart';
import '../../../core/widgets/ds.dart';
import 'controllers/report_submission_controller.dart';

/// Pin correction screen: tap the map to move the report pin, with a live
/// distance check against the photo's own GPS fix.
class LocationPickerScreen extends ConsumerStatefulWidget {
  const LocationPickerScreen({super.key});

  @override
  ConsumerState<LocationPickerScreen> createState() => _LocationPickerScreenState();
}

class _LocationPickerScreenState extends ConsumerState<LocationPickerScreen> {
  late MapController _mapController;
  late LatLng _currentPin;
  late LatLng _photoLocation;

  @override
  void initState() {
    super.initState();
    _mapController = MapController();
    final submissionState = ref.read(reportSubmissionControllerProvider);
    final photo = submissionState.watermarkedPhoto;

    _photoLocation = LatLng(
      photo?.latitude ?? submissionState.confirmedLat,
      photo?.longitude ?? submissionState.confirmedLng,
    );
    _currentPin = LatLng(submissionState.confirmedLat, submissionState.confirmedLng);
  }

  void _onTapMap(TapPosition tapPos, LatLng point) {
    if (!GeoBoundsValidator.isWithinElMinya(point.latitude, point.longitude)) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: const Text('الموقع المختار خارج النطاق الجغرافي لمحافظة المنيا'),
          backgroundColor: Theme.of(context).colorScheme.error,
        ),
      );
      return;
    }

    setState(() {
      _currentPin = point;
    });
  }

  void _resetToPhotoLocation() {
    setState(() {
      _currentPin = _photoLocation;
    });
    _mapController.move(_photoLocation, 16);
  }

  void _confirmLocation() {
    ref.read(reportSubmissionControllerProvider.notifier).setLocation(
          _currentPin.latitude,
          _currentPin.longitude,
        );
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final isWithinTolerance = Validators.isCoordinateWithinTolerance(
      _photoLocation.latitude,
      _photoLocation.longitude,
      _currentPin.latitude,
      _currentPin.longitude,
    );

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.locationConfirm),
        actions: [
          IconButton(
            icon: const Icon(Icons.my_location_rounded),
            tooltip: l10n.resetToPhotoLocation,
            onPressed: _resetToPhotoLocation,
          ),
        ],
      ),
      body: Stack(
        children: [
          FlutterMap(
            mapController: _mapController,
            options: MapOptions(
              initialCenter: _currentPin,
              initialZoom: 16.0,
              minZoom: 10.0,
              maxZoom: 18.0,
              onTap: _onTapMap,
            ),
            children: [
              TileLayer(
                urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                userAgentPackageName: 'eg.gov.elminya.ain_el_minya',
              ),
              MarkerLayer(
                markers: [
                  Marker(
                    point: _photoLocation,
                    width: 40,
                    height: 40,
                    child: Container(
                      decoration: BoxDecoration(
                        color: scheme.surfaceContainerLowest,
                        shape: BoxShape.circle,
                        boxShadow: AppTheme.softShadow(theme.brightness),
                      ),
                      child: Icon(Icons.photo_camera_rounded, size: 20, color: scheme.primary),
                    ),
                  ),
                  Marker(
                    point: _currentPin,
                    width: 56,
                    height: 56,
                    child: Icon(
                      Icons.location_on_rounded,
                      color: isWithinTolerance ? scheme.primary : scheme.error,
                      size: 52,
                      shadows: const [
                        Shadow(color: Color(0x40000000), blurRadius: 8, offset: Offset(0, 3)),
                      ],
                    ),
                  ),
                ],
              ),
            ],
          ),
          if (!isWithinTolerance)
            PositionedDirectional(
              top: AppSpacing.md,
              start: AppSpacing.page,
              end: AppSpacing.page,
              child: Container(
                padding: const EdgeInsets.all(AppSpacing.md),
                decoration: BoxDecoration(
                  color: scheme.surfaceContainerLowest,
                  borderRadius: const BorderRadius.all(AppRadius.md),
                  border: Border.all(color: AppColors.amber.withValues(alpha: 0.4)),
                  boxShadow: AppTheme.softShadow(theme.brightness),
                ),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.warning_amber_rounded, size: 20, color: AppColors.amber),
                        const SizedBox(width: AppSpacing.sm),
                        Expanded(
                          child: Text(
                            l10n.pinWarningTolerance,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: scheme.onSurface,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.sm),
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: TextButton.icon(
                        onPressed: _resetToPhotoLocation,
                        icon: const Icon(Icons.restore_rounded, size: 18),
                        label: Text(l10n.resetToPhotoLocation),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          Align(
            alignment: Alignment.bottomCenter,
            child: Container(
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                AppSpacing.lg,
                AppSpacing.page,
                AppSpacing.lg,
              ),
              decoration: BoxDecoration(
                color: scheme.surfaceContainerLowest,
                borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
                border: Border(
                  top: BorderSide(color: scheme.outlineVariant.withValues(alpha: 0.4)),
                ),
                boxShadow: const [
                  BoxShadow(color: Color(0x14001C1E), blurRadius: 24, offset: Offset(0, -4)),
                ],
              ),
              child: SafeArea(
                top: false,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.place_outlined, size: 16, color: scheme.onSurfaceVariant),
                        const SizedBox(width: AppSpacing.xs),
                        Text(
                          Formatters.formatCoordinates(_currentPin.latitude, _currentPin.longitude),
                          textDirection: TextDirection.ltr,
                          style: TextStyle(
                            fontFamily: AppTheme.monoFamily,
                            fontSize: 13,
                            fontWeight: FontWeight.w500,
                            color: scheme.onSurface,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.md),
                    DsPrimaryButton(
                      label: l10n.confirm,
                      onPressed: isWithinTolerance ? _confirmLocation : null,
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
