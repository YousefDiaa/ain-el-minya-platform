import 'package:flutter/material.dart';
import '../../../../core/config/app_constants.dart';
import '../../../../core/config/theme.dart';
import '../../../../core/widgets/category_icon.dart';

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
    return Drawer(
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(16),
              color: AppTheme.civicGreen,
              child: const Row(
                children: [
                  Icon(Icons.filter_list_rounded, color: Colors.white),
                  SizedBox(width: 8),
                  Text(
                    'تصفية خريطة البلاغات',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 8),
            ListTile(
              leading: const Icon(Icons.layers_clear_rounded),
              title: const Text('جميع الفئات'),
              selected: selectedCategory == null,
              selectedTileColor: AppTheme.civicGreen.withValues(alpha: 0.1),
              onTap: () {
                onSelectCategory(null);
                Navigator.of(context).pop();
              },
            ),
            const Divider(),
            ...AppConstants.allCategories.map((key) {
              final config = CategoryIcon.getCategoryConfig(key);
              final isSelected = selectedCategory == key;

              return ListTile(
                leading: Icon(config.icon, color: config.color),
                title: Text(config.labelAr),
                selected: isSelected,
                selectedTileColor: config.color.withValues(alpha: 0.1),
                trailing: isSelected ? Icon(Icons.check, color: config.color) : null,
                onTap: () {
                  onSelectCategory(key);
                  Navigator.of(context).pop();
                },
              );
            }),
          ],
        ),
      ),
    );
  }
}
