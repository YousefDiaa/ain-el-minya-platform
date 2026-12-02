import 'package:flutter/material.dart';

/// Status badge displaying report state with civic color-coding and icons.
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
    final config = _getStatusConfig(status.toLowerCase());
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: config.color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: config.color.withValues(alpha: 0.5), width: 1),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(config.icon, size: 14, color: config.color),
          const SizedBox(width: 4),
          Text(
            isArabic ? config.labelAr : config.labelEn,
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w600,
              color: config.color,
            ),
          ),
        ],
      ),
    );
  }

  static _StatusConfig _getStatusConfig(String status) {
    switch (status) {
      case 'submitted':
        return const _StatusConfig(
          labelAr: 'تم التقديم',
          labelEn: 'Submitted',
          color: Color(0xFF1E88E5), // Blue
          icon: Icons.send_rounded,
        );
      case 'in_review':
      case 'pending_review':
        return const _StatusConfig(
          labelAr: 'قيد المراجعة',
          labelEn: 'In Review',
          color: Color(0xFFFFA000), // Amber
          icon: Icons.rate_review_rounded,
        );
      case 'routed':
        return const _StatusConfig(
          labelAr: 'تم التوجيه',
          labelEn: 'Routed',
          color: Color(0xFFFB8C00), // Orange
          icon: Icons.alt_route_rounded,
        );
      case 'in_progress':
        return const _StatusConfig(
          labelAr: 'قيد التنفيذ',
          labelEn: 'In Progress',
          color: Color(0xFFFBC02D), // Amber / Yellow
          icon: Icons.engineering_rounded,
        );
      case 'escalated':
        return const _StatusConfig(
          labelAr: 'تم التصعيد',
          labelEn: 'Escalated',
          color: Color(0xFFE53935), // Red
          icon: Icons.warning_amber_rounded,
        );
      case 'resolved':
        return const _StatusConfig(
          labelAr: 'تم الحل',
          labelEn: 'Resolved',
          color: Color(0xFF43A047), // Green
          icon: Icons.check_circle_rounded,
        );
      case 'rejected':
        return const _StatusConfig(
          labelAr: 'مرفوض',
          labelEn: 'Rejected',
          color: Color(0xFF757575), // Grey
          icon: Icons.cancel_rounded,
        );
      case 'duplicate':
        return const _StatusConfig(
          labelAr: 'مكرر',
          labelEn: 'Duplicate',
          color: Color(0xFF546E7A), // Blue Grey
          icon: Icons.copy_all_rounded,
        );
      default:
        return _StatusConfig(
          labelAr: status,
          labelEn: status,
          color: Colors.grey,
          icon: Icons.info_outline,
        );
    }
  }
}

class _StatusConfig {
  final String labelAr;
  final String labelEn;
  final Color color;
  final IconData icon;

  const _StatusConfig({
    required this.labelAr,
    required this.labelEn,
    required this.color,
    required this.icon,
  });
}
