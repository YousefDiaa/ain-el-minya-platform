import '../../../../core/config/api_config.dart';

/// Report models representing civic reports, status history, and map GeoJSON.

class ReportModel {
  final String id;
  final String reportNumber;
  final String description;
  final String category;
  final String status;
  final String priority;
  final double lat;
  final double lng;
  final String? address;
  final String? district;
  final String? photoUrl;
  final int upvoteCount;
  final bool hasUpvoted;
  final String createdAt;
  final String? updatedAt;

  String get fullPhotoUrl => ApiConfig.formatPhotoUrl(photoUrl);

  ReportModel({
    required this.id,
    required this.reportNumber,
    required this.description,
    required this.category,
    required this.status,
    required this.priority,
    required this.lat,
    required this.lng,
    this.address,
    this.district,
    this.photoUrl,
    this.upvoteCount = 0,
    this.hasUpvoted = false,
    required this.createdAt,
    this.updatedAt,
  });

  factory ReportModel.fromJson(Map<String, dynamic> json) {
    return ReportModel(
      id: json['id'] as String,
      reportNumber: (json['report_number'] as String?) ?? 'MNY-2026-00000',
      description: (json['description'] as String?) ?? '',
      category: (json['category'] as String?) ?? 'other',
      status: (json['status'] as String?) ?? 'submitted',
      priority: (json['priority'] as String?) ?? 'medium',
      lat: (json['lat'] as num?)?.toDouble() ?? 28.109883,
      lng: (json['lng'] as num?)?.toDouble() ?? 30.750301,
      address: json['address'] as String?,
      district: json['district'] as String?,
      photoUrl: json['photo_url'] as String?,
      upvoteCount: (json['upvote_count'] as int?) ?? 0,
      hasUpvoted: (json['has_upvoted'] as bool?) ?? false,
      createdAt: (json['created_at'] as String?) ?? DateTime.now().toIso8601String(),
      updatedAt: json['updated_at'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'report_number': reportNumber,
      'description': description,
      'category': category,
      'status': status,
      'priority': priority,
      'lat': lat,
      'lng': lng,
      'address': address,
      'district': district,
      'photo_url': photoUrl,
      'upvote_count': upvoteCount,
      'has_upvoted': hasUpvoted,
      'created_at': createdAt,
      'updated_at': updatedAt,
    };
  }

  ReportModel copyWith({
    int? upvoteCount,
    bool? hasUpvoted,
    String? status,
  }) {
    return ReportModel(
      id: id,
      reportNumber: reportNumber,
      description: description,
      category: category,
      status: status ?? this.status,
      priority: priority,
      lat: lat,
      lng: lng,
      address: address,
      district: district,
      photoUrl: photoUrl,
      upvoteCount: upvoteCount ?? this.upvoteCount,
      hasUpvoted: hasUpvoted ?? this.hasUpvoted,
      createdAt: createdAt,
      updatedAt: updatedAt,
    );
  }
}

class ReportStatusHistoryItem {
  final String id;
  final String status;
  final String? note;
  final String? createdByName;
  final String createdAt;

  ReportStatusHistoryItem({
    required this.id,
    required this.status,
    this.note,
    this.createdByName,
    required this.createdAt,
  });

  factory ReportStatusHistoryItem.fromJson(Map<String, dynamic> json) {
    return ReportStatusHistoryItem(
      id: (json['id'] as String?) ?? '',
      status: (json['status'] as String?) ?? 'submitted',
      note: json['note'] as String?,
      createdByName: json['created_by_name'] as String?,
      createdAt: (json['created_at'] as String?) ?? '',
    );
  }
}

class ReportDetailModel {
  final ReportModel report;
  final List<ReportStatusHistoryItem> history;
  final String? assignedAuthorityName;
  final String? resolutionNote;
  final String? resolutionPhotoUrl;
  final String? resolvedAt;

  String? get fullResolutionPhotoUrl =>
      resolutionPhotoUrl != null ? ApiConfig.formatPhotoUrl(resolutionPhotoUrl) : null;

  ReportDetailModel({
    required this.report,
    required this.history,
    this.assignedAuthorityName,
    this.resolutionNote,
    this.resolutionPhotoUrl,
    this.resolvedAt,
  });

  factory ReportDetailModel.fromJson(Map<String, dynamic> json) {
    final reportObj = ReportModel.fromJson(json);
    final rawHistory = json['history'] as List<dynamic>? ?? [];
    final historyItems = rawHistory
        .map((e) => ReportStatusHistoryItem.fromJson(e as Map<String, dynamic>))
        .toList();

    return ReportDetailModel(
      report: reportObj,
      history: historyItems,
      assignedAuthorityName: json['assigned_authority_name'] as String?,
      resolutionNote: json['resolution_note'] as String?,
      resolutionPhotoUrl: json['resolution_photo_url'] as String?,
      resolvedAt: json['resolved_at'] as String?,
    );
  }
}

/// Public Map GeoJSON Feature
class MapReportFeature {
  final String id;
  final String reportNumber;
  final String category;
  final String status;
  final String priority;
  final double lat;
  final double lng;
  final String? district;
  final int upvoteCount;
  final String createdAt;

  MapReportFeature({
    required this.id,
    required this.reportNumber,
    required this.category,
    required this.status,
    required this.priority,
    required this.lat,
    required this.lng,
    this.district,
    this.upvoteCount = 0,
    required this.createdAt,
  });

  factory MapReportFeature.fromGeoJson(Map<String, dynamic> json) {
    final properties = json['properties'] as Map<String, dynamic>? ?? {};
    final geometry = json['geometry'] as Map<String, dynamic>? ?? {};
    final coords = geometry['coordinates'] as List<dynamic>? ?? [30.750301, 28.109883];

    // GeoJSON standard: [lng, lat]
    final double lng = (coords[0] as num).toDouble();
    final double lat = (coords[1] as num).toDouble();

    return MapReportFeature(
      id: properties['id'] as String? ?? '',
      reportNumber: properties['report_number'] as String? ?? '',
      category: properties['category'] as String? ?? 'other',
      status: properties['status'] as String? ?? 'submitted',
      priority: properties['priority'] as String? ?? 'medium',
      lat: lat,
      lng: lng,
      district: properties['district'] as String?,
      upvoteCount: (properties['upvote_count'] as int?) ?? 0,
      createdAt: properties['created_at'] as String? ?? '',
    );
  }
}
