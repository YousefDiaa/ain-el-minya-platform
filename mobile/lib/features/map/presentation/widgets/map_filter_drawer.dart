import 'package:flutter/material.dart';
import '../../../../core/config/app_constants.dart';
import '../../../../core/config/theme.dart';
import '../../../../core/widgets/category_icon.dart';

/// Category filter sheet for the public map, styled with the civic design
/// system: soft surface, tinted selection rows and a check on the active one.
class MapFilterDrawer extends StatelessWidget {
  final String? selectedCategory;
  final ValueChanged<String?> onSelectCategory;

  const MapFilterDrawer({
    super.key,
    required this.selectedCategory,
    required this.onSelectCategory,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;

    return Drawer(
      backgroundColor: scheme.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadiusDirectional.horizontal(start: Radius.circular(24)),
      ),
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(
                AppSpacing.page,
                AppSpacing.xl,
                AppSpacing.page,
                AppSpacing.lg,
              ),
              child: Row(
                children: [
                  Expanded(
                    child: Text('تصفية الخريطة', style: theme.textTheme.headlineLarge),
                  ),
                  GestureDetector(
                    onTap: () => Navigator.of(context).pop(),
                    child: Container(
                      width: 36,
                      height: 36,
                      decoration: BoxDecoration(
                        color: scheme.surfaceContainerLow,
                        shape: BoxShape.circle,
                      ),
                      child: Icon(Icons.close_rounded, size: 20, color: scheme.onSurfaceVariant),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(
                  AppSpacing.page,
                  0,
                  AppSpacing.page,
                  AppSpacing.xl,
                ),
                children: [
                  _FilterRow(
                    icon: Icons.layers_rounded,
                    color: scheme.primary,
                    label: 'جميع الفئات',
                    selected: selectedCategory == null,
                    onTap: () {
                      onSelectCategory(null);
                      Navigator.of(context).pop();
                    },
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  ...AppConstants.allCategories.map((key) {
                    final config = CategoryIcon.getCategoryConfig(key);
                    final isSelected = selectedCategory == key;
                    return Padding(
                      padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                      child: _FilterRow(
                        icon: config.icon,
                        color: config.color,
                        label: config.labelAr,
                        selected: isSelected,
                        onTap: () {
                          onSelectCategory(key);
                          Navigator.of(context).pop();
                        },
                      ),
                    );
                  }),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FilterRow extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const _FilterRow({
    required this.icon,
    required this.color,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.md,
          vertical: AppSpacing.md,
        ),
        decoration: BoxDecoration(
          color: selected
              ? color.withValues(alpha: 0.10)
              : scheme.surfaceContainerLowest,
          borderRadius: const BorderRadius.all(AppRadius.md),
          border: Border.all(
            color: selected ? color.withValues(alpha: 0.55) : scheme.outlineVariant.withValues(alpha: 0.4),
          ),
        ),
        child: Row(
          children: [
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.12),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, size: 21, color: color),
            ),
            const SizedBox(width: AppSpacing.md),
            Expanded(
              child: Text(
                label,
                style: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: selected ? FontWeight.w700 : FontWeight.w600,
                ),
              ),
            ),
            if (selected) Icon(Icons.check_circle_rounded, size: 20, color: color),
          ],
        ),
      ),
    );
  }
}
