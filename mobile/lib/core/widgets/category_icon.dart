import 'package:flutter/material.dart';
import '../config/theme.dart';

/// Reusable category icon with colored circular background.
class CategoryIcon extends StatelessWidget {
  final String category;
  final double size;

  const CategoryIcon({
    super.key,
    required this.category,
    this.size = 40,
  });

  @override
  Widget build(BuildContext context) {
    final config = getCategoryConfig(category.toLowerCase());
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: config.color.withValues(alpha: 0.12),
        shape: BoxShape.circle,
      ),
      child: Center(
        child: Icon(
          config.icon,
          color: config.color,
          size: size * 0.55,
        ),
      ),
    );
  }

  static CategoryConfig getCategoryConfig(String category) {
    switch (category) {
      case 'garbage':
        return const CategoryConfig(
          key: 'garbage',
          labelAr: 'تراكم القمامة',
          labelEn: 'Garbage Accumulation',
          color: AppTheme.catGarbage,
          icon: Icons.delete_sweep_rounded,
        );
      case 'road':
        return const CategoryConfig(
          key: 'road',
          labelAr: 'تلف الطرق',
          labelEn: 'Road Damage',
          color: AppTheme.catRoad,
          icon: Icons.add_road_rounded,
        );
      case 'lighting':
        return const CategoryConfig(
          key: 'lighting',
          labelAr: 'أعطال الإنارة',
          labelEn: 'Lighting Failure',
          color: AppTheme.catLighting,
          icon: Icons.lightbulb_outline_rounded,
        );
      case 'water':
        return const CategoryConfig(
          key: 'water',
          labelAr: 'تسريبات المياه',
          labelEn: 'Water Leak',
          color: AppTheme.catWater,
          icon: Icons.water_drop_outlined,
        );
      case 'other':
      default:
        return const CategoryConfig(
          key: 'other',
          labelAr: 'مشكلة أخرى',
          labelEn: 'Other Issue',
          color: AppTheme.catOther,
          icon: Icons.report_problem_outlined,
        );
    }
  }
}

class CategoryConfig {
  final String key;
  final String labelAr;
  final String labelEn;
  final Color color;
  final IconData icon;

  const CategoryConfig({
    required this.key,
    required this.labelAr,
    required this.labelEn,
    required this.color,
    required this.icon,
  });
}
