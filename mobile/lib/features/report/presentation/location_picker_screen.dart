import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/utils/geo_bounds_validator.dart';
import '../../../core/utils/validators.dart';
import 'controllers/report_submission_controller.dart';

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
        const SnackBar(
          content: Text('الموقع المختار خارج النطاق الجغرافي لمحافظة المنيا'),
          backgroundColor: Colors.red,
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
          // 1. FlutterMap OpenStreetMap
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
                  // Photo original capture location anchor
                  Marker(
                    point: _photoLocation,
                    width: 40,
                    height: 40,
                    child: const Icon(
                      Icons.camera_alt_rounded,
                      color: Colors.blueAccent,
                      size: 28,
                    ),
                  ),
                  // Draggable/Selectable Pin
                  Marker(
                    point: _currentPin,
                    width: 50,
                    height: 50,
                    child: Icon(
                      Icons.location_on,
                      color: isWithinTolerance ? AppTheme.civicGreen : Colors.red,
                      size: 48,
                    ),
                  ),
                ],
              ),
            ],
          ),

          // 2. Tolerance Warning Banner
          if (!isWithinTolerance)
            Positioned(
              top: 12,
              left: 12,
              right: 12,
              child: Card(
                color: Colors.amber.shade100,
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.warning_amber_rounded, color: Colors.orange, size: 24),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              l10n.pinWarningTolerance,
                              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      TextButton.icon(
                        onPressed: _resetToPhotoLocation,
                        icon: const Icon(Icons.restore_rounded),
                        label: Text(l10n.resetToPhotoLocation),
                      ),
                    ],
                  ),
                ),
              ),
            ),

          // 3. Bottom Confirmation Bar
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.all(16),
              decoration: const BoxDecoration(
                color: Colors.white,
                boxShadow: [
                  BoxShadow(
                    color: Colors.black12,
                    blurRadius: 10,
                    offset: Offset(0, -3),
                  ),
                ],
              ),
              child: SafeArea(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      Formatters.formatCoordinates(_currentPin.latitude, _currentPin.longitude),
                      style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                    ),
                    const SizedBox(height: 12),
                    ElevatedButton(
                      onPressed: isWithinTolerance ? _confirmLocation : null,
                      child: Text(l10n.confirm),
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
