import '../../../../core/utils/watermark_service.dart';

/// Data model representing an offline civic report draft persisted in Hive.
class OfflineReportDraft {
  final String id;
  final String userId;
  final String category;
  final String description;
  final double lat;
  final double lng;
  final String? address;
  final String? district;
  final String photoPath;
  final Map<String, dynamic> photoMetadata;
  final String photoSignature;
  final String createdAt;
  final String status; // 'pending' | 'syncing' | 'failed' | 'expired'
  final String? lastError;
  final int retryCount;

  OfflineReportDraft({
    required this.id,
    required this.userId,
    required this.category,
    required this.description,
    required this.lat,
    required this.lng,
    this.address,
    this.district,
    required this.photoPath,
    required this.photoMetadata,
    required this.photoSignature,
    required this.createdAt,
    this.status = 'pending',
    this.lastError,
    this.retryCount = 0,
  });

  /// Checks if this draft has exceeded the 10-minute watermark freshness window.
  bool get isExpired {
    final capturedAt = photoMetadata['captured_at'] as String? ?? createdAt;
    return !WatermarkService.isTimestampFresh(capturedAt);
  }

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'userId': userId,
      'category': category,
      'description': description,
      'lat': lat,
      'lng': lng,
      'address': address,
      'district': district,
      'photoPath': photoPath,
      'photoMetadata': photoMetadata,
      'photoSignature': photoSignature,
      'createdAt': createdAt,
      'status': status,
      'lastError': lastError,
      'retryCount': retryCount,
    };
  }

  factory OfflineReportDraft.fromMap(Map<dynamic, dynamic> map) {
    return OfflineReportDraft(
      id: map['id'] as String,
      userId: map['userId'] as String? ?? '',
      category: map['category'] as String,
      description: map['description'] as String,
      lat: (map['lat'] as num).toDouble(),
      lng: (map['lng'] as num).toDouble(),
      address: map['address'] as String?,
      district: map['district'] as String?,
      photoPath: map['photoPath'] as String,
      photoMetadata: Map<String, dynamic>.from(map['photoMetadata'] as Map? ?? {}),
      photoSignature: map['photoSignature'] as String,
      createdAt: map['createdAt'] as String,
      status: (map['status'] as String?) ?? 'pending',
      lastError: map['lastError'] as String?,
      retryCount: (map['retryCount'] as int?) ?? 0,
    );
  }

  OfflineReportDraft copyWith({
    String? status,
    String? lastError,
    int? retryCount,
  }) {
    return OfflineReportDraft(
      id: id,
      userId: userId,
      category: category,
      description: description,
      lat: lat,
      lng: lng,
      address: address,
      district: district,
      photoPath: photoPath,
      photoMetadata: photoMetadata,
      photoSignature: photoSignature,
      createdAt: createdAt,
      status: status ?? this.status,
      lastError: lastError ?? this.lastError,
      retryCount: retryCount ?? this.retryCount,
    );
  }
}
