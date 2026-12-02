import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/app_constants.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/utils/validators.dart';
import '../../../core/widgets/category_icon.dart';
import '../../../core/utils/watermark_service.dart';
import '../../auth/providers/auth_provider.dart';
import '../../map/providers/map_provider.dart';
import '../../my_reports/providers/my_reports_provider.dart';
import 'controllers/report_submission_controller.dart';

class ReportFormScreen extends ConsumerStatefulWidget {
  final WatermarkedPhoto? initialPhoto;
  const ReportFormScreen({super.key, this.initialPhoto});

  @override
  ConsumerState<ReportFormScreen> createState() => _ReportFormScreenState();
}

class _ReportFormScreenState extends ConsumerState<ReportFormScreen> {
  final _descriptionController = TextEditingController();
  final _addressController = TextEditingController();
  final _districtController = TextEditingController();
  final _formKey = GlobalKey<FormState>();

  @override
  void initState() {
    super.initState();
    if (widget.initialPhoto != null) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        ref.read(reportSubmissionControllerProvider.notifier).setPhoto(widget.initialPhoto!);
      });
    }
    final submissionState = ref.read(reportSubmissionControllerProvider);
    _descriptionController.text = submissionState.description;
    _addressController.text = submissionState.address ?? '';
    _districtController.text = submissionState.district ?? '';
  }

  @override
  void dispose() {
    _descriptionController.dispose();
    _addressController.dispose();
    _districtController.dispose();
    super.dispose();
  }

  Future<void> _handleSubmit() async {
    if (!_formKey.currentState!.validate()) return;

    final user = ref.read(authStateProvider).user;
    final userId = user?.id ?? '00000000-0000-0000-0000-000000000000';

    final controller = ref.read(reportSubmissionControllerProvider.notifier);
    controller.setDescription(_descriptionController.text.trim());
    controller.setAddressDetails(
      address: _addressController.text.trim().isNotEmpty ? _addressController.text.trim() : null,
      district: _districtController.text.trim().isNotEmpty ? _districtController.text.trim() : null,
    );

    final success = await controller.submit(userId: userId);
    final submissionState = ref.read(reportSubmissionControllerProvider);

    if (!mounted) return;

    if (success) {
      ref.read(mapStateProvider.notifier).fetchMapReports();
      ref.read(myReportsProvider.notifier).fetchReports();
      if (submissionState.isOfflineSaved) {
        _showOfflineSavedDialog();
      } else if (submissionState.submittedReport != null) {
        controller.reset();
        context.go(RoutePaths.reportSuccess, extra: submissionState.submittedReport);
      }
    } else if (submissionState.errorMessage != null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(submissionState.errorMessage!),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  void _showOfflineSavedDialog() {
    final l10n = AppLocalizations.of(context);
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        title: Text(l10n.offlineQueueTitle, style: const TextStyle(fontWeight: FontWeight.bold)),
        content: Text(l10n.offlineSavedMessage),
        actions: [
          ElevatedButton(
            onPressed: () {
              Navigator.of(ctx).pop();
              context.go(RoutePaths.myReports);
            },
            child: Text(l10n.ok),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final submissionState = ref.watch(reportSubmissionControllerProvider);
    final photo = widget.initialPhoto ?? submissionState.watermarkedPhoto;

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.reportFormTitle),
      ),
      body: photo == null
          ? Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.camera_alt_outlined, size: 64, color: Colors.grey),
                  const SizedBox(height: 16),
                  Text(l10n.cameraHint),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => context.push(RoutePaths.reportCamera),
                    child: Text(l10n.cameraTitle),
                  ),
                ],
              ),
            )
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // 1. Watermarked Photo Preview
                    Card(
                      clipBehavior: Clip.antiAlias,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Stack(
                            alignment: Alignment.bottomRight,
                            children: [
                              Image.memory(
                                photo.imageBytes,
                                height: 180,
                                width: double.infinity,
                                fit: BoxFit.cover,
                              ),
                              Container(
                                margin: const EdgeInsets.all(8),
                                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                                decoration: BoxDecoration(
                                  color: Colors.black87,
                                  borderRadius: BorderRadius.circular(8),
                                ),
                                child: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    const Icon(Icons.verified_outlined, color: Colors.greenAccent, size: 14),
                                    const SizedBox(width: 4),
                                    Text(
                                      l10n.watermarkNotice,
                                      style: const TextStyle(color: Colors.white, fontSize: 11),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                          Padding(
                            padding: const EdgeInsets.all(8.0),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Text(
                                  Formatters.formatCoordinates(photo.latitude, photo.longitude),
                                  style: TextStyle(color: Colors.grey[700], fontSize: 12),
                                ),
                                TextButton.icon(
                                  onPressed: () => context.push(RoutePaths.reportCamera),
                                  icon: const Icon(Icons.refresh, size: 16),
                                  label: Text(l10n.retry),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 16),

                    // 2. Category Selector
                    Text(
                      l10n.categorySelect,
                      style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 10),
                    _buildCategoryGrid(submissionState.category),
                    const SizedBox(height: 20),

                    // 3. Problem Description
                    Text(
                      l10n.descriptionLabel,
                      style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 8),
                    TextFormField(
                      controller: _descriptionController,
                      maxLines: 4,
                      textDirection: TextDirection.rtl,
                      onChanged: (val) => setState(() {}),
                      decoration: InputDecoration(
                        hintText: l10n.descriptionHint,
                        helperText: '${_descriptionController.text.trim().length} / ${AppConstants.minDescriptionLength}',
                        helperStyle: TextStyle(
                          color: _descriptionController.text.trim().length >= AppConstants.minDescriptionLength
                              ? Colors.green
                              : Colors.orange,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      validator: (val) => Validators.validateDescription(val),
                    ),
                    const SizedBox(height: 16),

                    // 4. Address & District (Optional)
                    TextFormField(
                      controller: _addressController,
                      decoration: InputDecoration(
                        labelText: l10n.addressOptional,
                        prefixIcon: const Icon(Icons.place_outlined),
                      ),
                    ),
                    const SizedBox(height: 12),
                    TextFormField(
                      controller: _districtController,
                      decoration: InputDecoration(
                        labelText: l10n.districtOptional,
                        prefixIcon: const Icon(Icons.location_city_outlined),
                      ),
                    ),
                    const SizedBox(height: 20),

                    // 5. Map Pin Location Confirmation
                    Card(
                      child: ListTile(
                        leading: const Icon(Icons.map_rounded, color: AppTheme.civicGreen),
                        title: Text(l10n.locationConfirm),
                        subtitle: Text(
                          Formatters.formatCoordinates(
                            submissionState.confirmedLat,
                            submissionState.confirmedLng,
                          ),
                        ),
                        trailing: const Icon(Icons.chevron_left_rounded),
                        onTap: () => context.push(RoutePaths.reportLocation),
                      ),
                    ),
                    const SizedBox(height: 24),

                    // Submit Button
                    ElevatedButton(
                      onPressed: submissionState.isSubmitting ? null : _handleSubmit,
                      child: submissionState.isSubmitting
                          ? Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const SizedBox(
                                  height: 20,
                                  width: 20,
                                  child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                                ),
                                const SizedBox(width: 12),
                                Text(l10n.submitting),
                              ],
                            )
                          : Text(l10n.submitReport),
                    ),
                    const SizedBox(height: 32),
                  ],
                ),
              ),
            ),
    );
  }

  Widget _buildCategoryGrid(String selectedKey) {
    final categories = AppConstants.allCategories;

    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: categories.length,
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        childAspectRatio: 1.1,
        crossAxisSpacing: 8,
        mainAxisSpacing: 8,
      ),
      itemBuilder: (context, index) {
        final key = categories[index];
        final config = CategoryIcon.getCategoryConfig(key);
        final isSelected = selectedKey == key;

        return InkWell(
          onTap: () {
            ref.read(reportSubmissionControllerProvider.notifier).setCategory(key);
          },
          borderRadius: BorderRadius.circular(12),
          child: Container(
            decoration: BoxDecoration(
              color: isSelected ? config.color.withValues(alpha: 0.15) : Colors.white,
              border: Border.all(
                color: isSelected ? config.color : Colors.grey.shade300,
                width: isSelected ? 2 : 1,
              ),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(config.icon, color: config.color, size: 28),
                const SizedBox(height: 6),
                Text(
                  config.labelAr,
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                    color: isSelected ? config.color : Colors.black87,
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
