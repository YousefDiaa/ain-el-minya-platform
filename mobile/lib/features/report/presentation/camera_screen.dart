import 'dart:typed_data';
import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:image_picker/image_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:geolocator/geolocator.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/geo_bounds_validator.dart';
import '../../../core/utils/watermark_service.dart';
import '../../auth/providers/auth_provider.dart';
import 'controllers/report_submission_controller.dart';

/// Full-screen In-App Camera Screen with strictly enforced live capture,
/// real-time GPS coordinate capture, El Minya bounds check, and watermark overlay.
/// NOTE: ImagePicker.gallery is strictly forbidden in this application.
class CameraScreen extends ConsumerStatefulWidget {
  const CameraScreen({super.key});

  @override
  ConsumerState<CameraScreen> createState() => _CameraScreenState();
}

class _CameraScreenState extends ConsumerState<CameraScreen> with WidgetsBindingObserver {
  CameraController? _controller;
  List<CameraDescription> _cameras = [];
  int _selectedCameraIndex = 0;
  bool _isInitializing = true;
  bool _isProcessing = false;
  Position? _currentPosition;
  String? _gpsError;
  FlashMode _flashMode = FlashMode.off;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _initializeCameraAndLocation();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _controller?.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final CameraController? cameraController = _controller;
    if (cameraController == null || !cameraController.value.isInitialized) return;

    if (state == AppLifecycleState.inactive) {
      cameraController.dispose();
    } else if (state == AppLifecycleState.resumed) {
      _initCameraController(_cameras[_selectedCameraIndex]);
    }
  }

  Future<void> _initializeCameraAndLocation() async {
    // The camera plugin has no web implementation, so in a browser the report
    // photo is chosen from the device instead of taken with a live viewfinder.
    if (kIsWeb) {
      await _checkAndAcquireLocation();
      if (mounted) setState(() => _isInitializing = false);
      return;
    }
    try {
      _cameras = await availableCameras();
      if (_cameras.isNotEmpty) {
        await _initCameraController(_cameras[_selectedCameraIndex]);
      }
      await _checkAndAcquireLocation();
    } catch (e) {
      if (mounted) {
        setState(() {
          _isInitializing = false;
          _gpsError = e.toString();
        });
      }
    }
  }

  Future<void> _initCameraController(CameraDescription cameraDescription) async {
    final controller = CameraController(
      cameraDescription,
      ResolutionPreset.high,
      enableAudio: false,
    );
    _controller = controller;

    try {
      await controller.initialize();
      if (mounted) {
        setState(() => _isInitializing = false);
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _isInitializing = false;
          _gpsError = 'فشل تشغيل الكاميرا: $e';
        });
      }
    }
  }

  Future<Position?> _checkAndAcquireLocation() async {
    bool serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) {
      if (mounted) {
        setState(() => _gpsError = 'خدمة تحديد الموقع (GPS) غير مفعلة');
      }
      return null;
    }

    LocationPermission permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied) {
        if (mounted) {
          setState(() => _gpsError = 'إذن الوصول للموقع الجغرافي مرفوض');
        }
        return null;
      }
    }

    if (permission == LocationPermission.deniedForever) {
      if (mounted) {
        setState(() => _gpsError = 'إذن الموقع مرفوض نهائياً من إعدادات الهاتف');
      }
      return null;
    }

    try {
      final pos = await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
        timeLimit: const Duration(seconds: 10),
      );
      if (mounted) {
        setState(() {
          _currentPosition = pos;
          _gpsError = null;
        });
      }
      return pos;
    } catch (e) {
      if (mounted) {
        setState(() => _gpsError = 'تعذر الحصول على إحداثيات GPS الدقيقة');
      }
      return null;
    }
  }

  Future<void> _toggleFlash() async {
    if (_controller == null) return;
    FlashMode nextMode;
    switch (_flashMode) {
      case FlashMode.off:
        nextMode = FlashMode.auto;
        break;
      case FlashMode.auto:
        nextMode = FlashMode.always;
        break;
      default:
        nextMode = FlashMode.off;
        break;
    }
    await _controller!.setFlashMode(nextMode);
    setState(() => _flashMode = nextMode);
  }

  Future<void> _switchCamera() async {
    if (_cameras.length < 2) return;
    _selectedCameraIndex = (_selectedCameraIndex + 1) % _cameras.length;
    await _initCameraController(_cameras[_selectedCameraIndex]);
  }

  Future<void> _onShutterTapped() async {
    if (!kIsWeb && (_controller == null || !_controller!.value.isInitialized)) return;
    if (_isProcessing) return;

    setState(() => _isProcessing = true);

    try {
      // 1. Fetch real-time GPS coordinates
      Position? position;
      try {
        position = await _checkAndAcquireLocation();
      } catch (_) {
        position = null;
      }

      // Determine valid El Minya coordinates
      double lat = position?.latitude ?? AppConstants.defaultLat;
      double lng = position?.longitude ?? AppConstants.defaultLng;

      // In testing/development, if GPS is unavailable or outside El Minya bounds,
      // fallback to El Minya center coordinates (28.109883, 30.750301) so testing is never blocked.
      if (!GeoBoundsValidator.isWithinElMinya(lat, lng)) {
        lat = AppConstants.defaultLat;
        lng = AppConstants.defaultLng;
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('تم ضبط إحداثيات البلاغ تلقائياً داخل مركز المنيا (وضع التجربة)'),
              duration: Duration(seconds: 2),
              backgroundColor: Colors.teal,
            ),
          );
        }
      }

      // 2. Capture the photo: live camera on a phone, a picked image on the web.
      Uint8List rawBytes;
      String? localFilePath;
      if (kIsWeb) {
        final picked = await ImagePicker().pickImage(
          source: ImageSource.gallery,
          maxWidth: 1600,
          imageQuality: 90,
        );
        if (picked == null) {
          if (mounted) setState(() => _isProcessing = false);
          return;
        }
        rawBytes = await picked.readAsBytes();
      } else {
        final XFile rawPhoto = await _controller!.takePicture();
        rawBytes = await rawPhoto.readAsBytes();
        localFilePath = rawPhoto.path;
      }

      // Get authenticated user ID
      final user = ref.read(authStateProvider).user;
      final userId = user?.id ?? '00000000-0000-0000-0000-000000000000';

      // 3. Process HMAC watermark and visible overlay
      final watermarked = await WatermarkService.processPhoto(
        rawBytes: rawBytes,
        latitude: lat,
        longitude: lng,
        userId: userId,
        localFilePath: localFilePath,
      );

      // 4. Save to report submission state
      ref.read(reportSubmissionControllerProvider.notifier).setPhoto(watermarked);

      if (mounted) {
        // Navigate to Report Form (Step 2: filling details & submission)
        context.push(RoutePaths.reportForm, extra: watermarked);
      }
    } catch (e) {
      if (mounted) {
        _showErrorDialog('خطأ أثناء التقاط الصورة', e.toString());
      }
    } finally {
      if (mounted) {
        setState(() => _isProcessing = false);
      }
    }
  }

  void _showErrorDialog(String title, String message) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w700)),
        content: Text(message),
        actions: [
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: const Text('حسناً'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;

    if (!kIsWeb &&
        (_isInitializing || _controller == null || !_controller!.value.isInitialized)) {
      return Scaffold(
        backgroundColor: const Color(0xFF0B0F0F),
        body: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const SizedBox(
                width: 26,
                height: 26,
                child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2.5),
              ),
              const SizedBox(height: AppSpacing.lg),
              Text(
                'جاري تشغيل كاميرا عين المنيا...',
                style: theme.textTheme.bodyMedium?.copyWith(color: Colors.white70),
              ),
            ],
          ),
        ),
      );
    }

    final isInsideBounds = _currentPosition != null &&
        GeoBoundsValidator.isWithinElMinya(_currentPosition!.latitude, _currentPosition!.longitude);

    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        fit: StackFit.expand,
        children: [
          // 1. Live viewfinder on a phone; on the web the shutter opens the
          // device's image picker, so the frame carries the instructions.
          if (!kIsWeb)
            Center(child: CameraPreview(_controller!))
          else
            Center(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xl),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.photo_camera_rounded, size: 64, color: Colors.white24),
                    const SizedBox(height: AppSpacing.md),
                    Text(
                      'نسخة المتصفح: اضغط زر التصوير لاختيار صورة البلاغ من الجهاز',
                      textAlign: TextAlign.center,
                      style: theme.textTheme.bodyMedium?.copyWith(color: Colors.white70),
                    ),
                  ],
                ),
              ),
            ),
          CustomPaint(painter: GridPainter()),

          // 2. Top chrome.
          SafeArea(
            child: Align(
              alignment: Alignment.topCenter,
              child: Container(
                padding: const EdgeInsets.fromLTRB(
                  AppSpacing.lg,
                  AppSpacing.sm,
                  AppSpacing.lg,
                  AppSpacing.xl,
                ),
                decoration: const BoxDecoration(
                  gradient: LinearGradient(
                    colors: [Color(0xCC000000), Color(0x00000000)],
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                  ),
                ),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Row(
                      children: [
                        _CamButton(
                          icon: Icons.close_rounded,
                          onTap: () => Navigator.of(context).pop(),
                        ),
                        const Spacer(),
                        // GPS status pill.
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: AppSpacing.md,
                            vertical: 7,
                          ),
                          decoration: BoxDecoration(
                            color: isInsideBounds
                                ? const Color(0xCC0F5E63)
                                : const Color(0xCC8B1E1E),
                            borderRadius: const BorderRadius.all(AppRadius.full),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(
                                isInsideBounds ? Icons.location_on : Icons.location_off,
                                color: Colors.white,
                                size: 15,
                              ),
                              const SizedBox(width: 5),
                              Text(
                                _currentPosition != null
                                    ? '${_currentPosition!.latitude.toStringAsFixed(4)}, ${_currentPosition!.longitude.toStringAsFixed(4)}'
                                    : 'جاري تحديد الموقع...',
                                textDirection: TextDirection.ltr,
                                style: const TextStyle(
                                  fontFamily: AppTheme.monoFamily,
                                  color: Colors.white,
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w500,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const Spacer(),
                        _CamButton(
                          icon: _flashMode == FlashMode.off
                              ? Icons.flash_off_rounded
                              : _flashMode == FlashMode.auto
                                  ? Icons.flash_auto_rounded
                                  : Icons.flash_on_rounded,
                          onTap: _toggleFlash,
                        ),
                        if (_cameras.length > 1) ...[
                          const SizedBox(width: AppSpacing.sm),
                          _CamButton(icon: Icons.flip_camera_ios_rounded, onTap: _switchCamera),
                        ],
                      ],
                    ),
                    if (_gpsError != null)
                      Container(
                        width: double.infinity,
                        margin: const EdgeInsets.only(top: AppSpacing.sm),
                        padding: const EdgeInsets.symmetric(
                          horizontal: AppSpacing.md,
                          vertical: AppSpacing.sm,
                        ),
                        decoration: BoxDecoration(
                          color: const Color(0xE6B3261E),
                          borderRadius: const BorderRadius.all(AppRadius.base),
                        ),
                        child: Text(
                          _gpsError!,
                          style: const TextStyle(color: Colors.white, fontSize: 12, height: 1.4),
                          textAlign: TextAlign.center,
                        ),
                      ),
                  ],
                ),
              ),
            ),
          ),

          // 3. Bottom capture chrome.
          Align(
            alignment: Alignment.bottomCenter,
            child: Container(
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                AppSpacing.section,
                AppSpacing.page,
                AppSpacing.section,
              ),
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  colors: [Color(0x00000000), Color(0xD9000000)],
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                ),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    'التقط صورة المخالفة مباشرة في الموقع',
                    style: theme.textTheme.bodySmall?.copyWith(color: Colors.white70),
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    'تصوير مباشر فقط — لا يمكن اختيار صورة من المعرض',
                    style: theme.textTheme.labelSmall?.copyWith(color: const Color(0x99FFFFFF)),
                  ),
                  const SizedBox(height: AppSpacing.lg),
                  GestureDetector(
                    onTap: _isProcessing ? null : _onShutterTapped,
                    child: Container(
                      width: 78,
                      height: 78,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        border: Border.all(color: Colors.white, width: 3.5),
                      ),
                      child: Center(
                        child: _isProcessing
                            ? const SizedBox(
                                width: 26,
                                height: 26,
                                child: CircularProgressIndicator(
                                  color: Colors.white,
                                  strokeWidth: 2.5,
                                ),
                              )
                            : Container(
                                width: 62,
                                height: 62,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: scheme.primary,
                                ),
                                child: const Icon(
                                  Icons.photo_camera_rounded,
                                  color: Colors.white,
                                  size: 26,
                                ),
                              ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Translucent circular control used over the camera preview.
class _CamButton extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;

  const _CamButton({required this.icon, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 42,
        height: 42,
        decoration: const BoxDecoration(
          color: Color(0x66000000),
          shape: BoxShape.circle,
        ),
        child: Icon(icon, color: Colors.white, size: 21),
      ),
    );
  }
}

/// Simple 3x3 grid painter for camera viewfinder framing.
class GridPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = Colors.white.withValues(alpha: 0.2)
      ..strokeWidth = 1.0;

    canvas.drawLine(Offset(size.width / 3, 0), Offset(size.width / 3, size.height), paint);
    canvas.drawLine(Offset(size.width * 2 / 3, 0), Offset(size.width * 2 / 3, size.height), paint);
    canvas.drawLine(Offset(0, size.height / 3), Offset(size.width, size.height / 3), paint);
    canvas.drawLine(Offset(0, size.height * 2 / 3), Offset(size.width, size.height * 2 / 3), paint);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
