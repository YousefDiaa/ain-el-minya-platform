/// Model representing citizen notifications.
class NotificationModel {
  final String id;
  final String title;
  final String body;
  final String? reportId;
  final bool isRead;
  final String createdAt;

  NotificationModel({
    required this.id,
    required this.title,
    required this.body,
    this.reportId,
    required this.isRead,
    required this.createdAt,
  });

  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    return NotificationModel(
      id: json['id'] as String,
      title: (json['title_ar'] as String?) ?? (json['title'] as String?) ?? '',
      body: (json['body_ar'] as String?) ?? (json['body'] as String?) ?? '',
      reportId: json['report_id'] as String?,
      isRead: (json['is_read'] as bool?) ?? false,
      createdAt: (json['created_at'] as String?) ?? '',
    );
  }
}
