import 'package:flutter/material.dart';

import '../config/theme.dart';
import 'ds.dart';

/// Status pill for a report state, using the design system's semantic
/// container/foreground pairs instead of ad-hoc colours.
class StatusBadge extends StatelessWidget {
  final String status;
  final bool isArabic;

  const StatusBadge({
    super.key,
    required this.status,
    this.isArabic = true,
  });

  @override
  Widget build(BuildContext context) {
    final brightness = Theme.of(context).brightness;
    final config = _getStatusConfig(status.toLowerCase(), brightness);
    return DsStatusPill(
      label: isArabic ? config.labelAr : config.labelEn,
      background: config.background,
      foreground: config.foreground,
    );
  }

  /// Arabic label for a status, shared by filters and badges.
  static String labelFor(String status) => _getStatusConfig(status.toLowerCase(), Brightness.light).labelAr;

  static _StatusConfig _getStatusConfig(String status, Brightness b) {
    switch (status) {
      case 'submitted':
        return _StatusConfig('تم الإرسال', 'Submitted', AppColors.infoBg(b), AppColors.infoFg(b));
      case 'in_review':
      case 'pending_review':
        return _StatusConfig('قيد المراجعة', 'In review', AppColors.amberBg(b), AppColors.amberFg(b));
      case 'routed':
        return _StatusConfig('تم التوجيه', 'Routed', AppColors.amberBg(b), AppColors.amberFg(b));
      case 'in_progress':
        return _StatusConfig('قيد التنفيذ', 'In progress', AppColors.warningBg(b), AppColors.warningFg(b));
      case 'escalated':
        return _StatusConfig('تم التصعيد', 'Escalated', AppColors.warningBg(b), AppColors.warningFg(b));
      case 'resolved':
        return _StatusConfig('تم الحل', 'Resolved', AppColors.successBg(b), AppColors.successFg(b));
      case 'rejected':
        return _StatusConfig(
          'مرفوض',
          'Rejected',
          b == Brightness.dark ? AppColors.dSurfaceHigh : AppColors.lSurfaceHigh,
          b == Brightness.dark ? AppColors.dOnSurfaceVariant : AppColors.lOnSurfaceVariant,
        );
      case 'duplicate':
        return _StatusConfig(
          'مكرر',
          'Duplicate',
          b == Brightness.dark ? AppColors.dSecondaryContainer : AppColors.lSecondaryContainer,
          b == Brightness.dark ? const Color(0xFFA0BABC) : const Color(0xFF4F6769),
        );
      default:
        return _StatusConfig(
          status,
          status,
          b == Brightness.dark ? AppColors.dSurfaceHigh : AppColors.lSurfaceHigh,
          b == Brightness.dark ? AppColors.dOnSurfaceVariant : AppColors.lOnSurfaceVariant,
        );
    }
  }
}

class _StatusConfig {
  final String labelAr;
  final String labelEn;
  final Color background;
  final Color foreground;

  const _StatusConfig(this.labelAr, this.labelEn, this.background, this.foreground);
}
