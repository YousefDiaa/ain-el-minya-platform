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
import '../../../core/widgets/ds.dart';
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

    final outcome = await controller.submit(userId: userId);
    final submissionState = ref.read(reportSubmissionControllerProvider);

    if (!mounted) return;

    switch (outcome) {
      case SubmitOutcome.success:
        ref.read(mapStateProvider.notifier).fetchMapReports();
        ref.read(myReportsProvider.notifier).fetchReports();
        if (submissionState.submittedReport != null) {
          controller.reset();
          context.go(RoutePaths.reportSuccess, extra: submissionState.submittedReport);
        }
        break;
      case SubmitOutcome.queuedOffline:
        ref.read(mapStateProvider.notifier).fetchMapReports();
        ref.read(myReportsProvider.notifier).fetchReports();
        _showOfflineSavedDialog();
        break;
      case SubmitOutcome.rejected:
      case SubmitOutcome.invalid:
        final message = submissionState.errorMessage ?? 'تعذر إرسال البلاغ';
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(message),
            backgroundColor: Theme.of(context).colorScheme.error,
            duration: const Duration(seconds: 6),
          ),
        );
        break;
    }
  }

  void _showOfflineSavedDialog() {
    final l10n = AppLocalizations.of(context);
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        title: Text(l10n.offlineQueueTitle, style: const TextStyle(fontWeight: FontWeight.w700)),
        content: Text(l10n.offlineSavedMessage),
        actions: [
          FilledButton(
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
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final submissionState = ref.watch(reportSubmissionControllerProvider);
    final photo = widget.initialPhoto ?? submissionState.watermarkedPhoto;

    return Scaffold(
      appBar: AppBar(title: Text(l10n.reportFormTitle)),
      body: photo == null
          ? DsEmptyState(
              icon: Icons.photo_camera_outlined,
              title: l10n.cameraTitle,
              body: l10n.cameraHint,
              action: DsPrimaryButton(
                label: l10n.cameraTitle,
                icon: Icons.photo_camera_rounded,
                expanded: false,
                onPressed: () => context.push(RoutePaths.reportCamera),
              ),
            )
          : SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                AppSpacing.sm,
                AppSpacing.page,
                AppSpacing.section,
              ),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // 1. Verified photo preview.
                    DsCard(
                      padding: EdgeInsets.zero,
                      radius: 20,
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(20),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Stack(
                              children: [
                                Image.memory(
                                  photo.imageBytes,
                                  height: 200,
                                  width: double.infinity,
                                  fit: BoxFit.cover,
                                ),
                                PositionedDirectional(
                                  start: AppSpacing.sm,
                                  bottom: AppSpacing.sm,
                                  child: Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: AppSpacing.sm,
                                      vertical: AppSpacing.xs,
                                    ),
                                    decoration: BoxDecoration(
                                      color: const Color(0xCC111414),
                                      borderRadius: BorderRadius.circular(999),
                                    ),
                                    child: Row(
                                      mainAxisSize: MainAxisSize.min,
                                      children: [
                                        const Icon(Icons.verified_rounded,
                                            color: Color(0xFF7FE3A2), size: 14),
                                        const SizedBox(width: AppSpacing.xs),
                                        Text(
                                          l10n.watermarkNotice,
                                          style: const TextStyle(color: Colors.white, fontSize: 11),
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                              ],
                            ),
                            Padding(
                              padding: const EdgeInsets.fromLTRB(
                                AppSpacing.md,
                                AppSpacing.sm,
                                AppSpacing.sm,
                                AppSpacing.sm,
                              ),
                              child: Row(
                                children: [
                                  Icon(Icons.place_outlined, size: 16, color: scheme.onSurfaceVariant),
                                  const SizedBox(width: AppSpacing.xs),
                                  Expanded(
                                    child: Text(
                                      Formatters.formatCoordinates(photo.latitude, photo.longitude),
                                      textDirection: TextDirection.ltr,
                                      style: TextStyle(
                                        fontFamily: AppTheme.monoFamily,
                                        fontSize: 12,
                                        color: scheme.onSurfaceVariant,
                                      ),
                                    ),
                                  ),
                                  TextButton.icon(
                                    onPressed: () => context.push(RoutePaths.reportCamera),
                                    icon: const Icon(Icons.refresh_rounded, size: 16),
                                    label: Text(l10n.retry),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: AppSpacing.xl),

                    // 2. Category.
                    _SectionTitle(l10n.categorySelect),
                    const SizedBox(height: AppSpacing.sm),
                    _buildCategoryGrid(submissionState.category),
                    const SizedBox(height: AppSpacing.xl),

                    // 3. Description.
                    _SectionTitle(l10n.descriptionLabel),
                    const SizedBox(height: AppSpacing.sm),
                    TextFormField(
                      controller: _descriptionController,
                      maxLines: 4,
                      textDirection: TextDirection.rtl,
                      onChanged: (val) => setState(() {}),
                      decoration: InputDecoration(
                        hintText: l10n.descriptionHint,
                        alignLabelWithHint: true,
                        helperText:
                            '${_descriptionController.text.trim().length} / ${AppConstants.minDescriptionLength}',
                        helperStyle: TextStyle(
                          fontFamily: AppTheme.monoFamily,
                          color: _descriptionController.text.trim().length >=
                                  AppConstants.minDescriptionLength
                              ? AppColors.success
                              : scheme.onSurfaceVariant,
                        ),
                      ),
                      validator: (val) => Validators.validateDescription(val),
                    ),
                    const SizedBox(height: AppSpacing.lg),

                    // 4. Address and district (optional, reports only).
                    TextFormField(
                      controller: _addressController,
                      decoration: InputDecoration(
                        labelText: l10n.addressOptional,
                        prefixIcon: const Icon(Icons.place_outlined, size: 20),
                      ),
                    ),
                    const SizedBox(height: AppSpacing.md),
                    TextFormField(
                      controller: _districtController,
                      decoration: InputDecoration(
                        labelText: l10n.districtOptional,
                        prefixIcon: const Icon(Icons.location_city_outlined, size: 20),
                      ),
                    ),
                    const SizedBox(height: AppSpacing.xl),

                    // 5. Map pin confirmation.
                    DsCard(
                      onTap: () => context.push(RoutePaths.reportLocation),
                      padding: const EdgeInsets.all(AppSpacing.md),
                      child: Row(
                        children: [
                          Container(
                            width: 40,
                            height: 40,
                            decoration: BoxDecoration(
                              color: scheme.secondaryContainer.withValues(alpha: 0.6),
                              shape: BoxShape.circle,
                            ),
                            child: Icon(Icons.map_rounded, size: 20, color: scheme.primary),
                          ),
                          const SizedBox(width: AppSpacing.md),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(l10n.locationConfirm, style: theme.textTheme.titleSmall),
                                const SizedBox(height: 2),
                                Text(
                                  Formatters.formatCoordinates(
                                    submissionState.confirmedLat,
                                    submissionState.confirmedLng,
                                  ),
                                  textDirection: TextDirection.ltr,
                                  style: TextStyle(
                                    fontFamily: AppTheme.monoFamily,
                                    fontSize: 12,
                                    color: scheme.onSurfaceVariant,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          Icon(Icons.chevron_left_rounded, color: scheme.onSurfaceVariant),
                        ],
                      ),
                    ),
                    const SizedBox(height: AppSpacing.xl),

                    DsPrimaryButton(
                      label: submissionState.isSubmitting ? l10n.submitting : l10n.submitReport,
                      icon: submissionState.isSubmitting ? null : Icons.send_rounded,
                      onPressed: submissionState.isSubmitting ? null : _handleSubmit,
                    ),
                  ],
                ),
              ),
            ),
    );
  }

  Widget _buildCategoryGrid(String selectedKey) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final categories = AppConstants.allCategories;

    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: categories.length,
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        childAspectRatio: 1.05,
        crossAxisSpacing: AppSpacing.sm,
        mainAxisSpacing: AppSpacing.sm,
      ),
      itemBuilder: (context, index) {
        final key = categories[index];
        final config = CategoryIcon.getCategoryConfig(key);
        final isSelected = selectedKey == key;

        return GestureDetector(
          onTap: () {
            ref.read(reportSubmissionControllerProvider.notifier).setCategory(key);
          },
          child: AnimatedContainer(
            duration: AppMotion.stateChange,
            decoration: BoxDecoration(
              color: isSelected
                  ? config.color.withValues(alpha: 0.10)
                  : scheme.surfaceContainerLowest,
              border: Border.all(
                color: isSelected ? config.color : scheme.outlineVariant.withValues(alpha: 0.5),
                width: isSelected ? 1.5 : 1,
              ),
              borderRadius: const BorderRadius.all(AppRadius.md),
            ),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(config.icon, color: config.color, size: 26),
                const SizedBox(height: AppSpacing.xs),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xs),
                  child: Text(
                    config.labelAr,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.labelMedium?.copyWith(
                      color: isSelected ? config.color : scheme.onSurface,
                      fontWeight: isSelected ? FontWeight.w700 : FontWeight.w500,
                    ),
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

class _SectionTitle extends StatelessWidget {
  final String text;
  const _SectionTitle(this.text);

  @override
  Widget build(BuildContext context) {
    return Text(text, style: Theme.of(context).textTheme.titleMedium);
  }
}
