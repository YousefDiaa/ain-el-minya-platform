import 'dart:typed_data';

/// Data model representing an offline civic report draft persisted in Hive.
///
/// A draft never expires. It waits on the phone until any connection returns,
/// however long that takes. The watermarked photo bytes travel inside the draft,
/// so nothing depends on a temporary camera file still existing when the upload
/// finally happens.
class OfflineReportDraft {
  final String id;
  final String userId;
  final String category;
  final String description;
  final double lat;
  final double lng;
  final String? address;
  final String? district;

  /// Watermarked JPEG bytes, stored with the draft so the report can be sent
  /// hours or days later without the original file.
  final Uint8List? photoBytes;

  final Map<String, dynamic> photoMetadata;
  final String photoSignature;
  final String createdAt;

  /// 'pending' (waiting for a connection), 'syncing' (upload in progress),
  /// 'failed' (the server answered and refused it, reason in [lastError]).
  final String status;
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
    this.photoBytes,
    required this.photoMetadata,
    required this.photoSignature,
    required this.createdAt,
    this.status = 'pending',
    this.lastError,
    this.retryCount = 0,
  });

  bool get hasPhoto => photoBytes != null && photoBytes!.isNotEmpty;

  bool get isFailed => status == 'failed';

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
      'photoBytes': photoBytes,
      'photoMetadata': photoMetadata,
      'photoSignature': photoSignature,
      'createdAt': createdAt,
      'status': status,
      'lastError': lastError,
      'retryCount': retryCount,
    };
  }

  factory OfflineReportDraft.fromMap(Map<dynamic, dynamic> map) {
    final rawBytes = map['photoBytes'];
    Uint8List? bytes;
    if (rawBytes is Uint8List) {
      bytes = rawBytes;
    } else if (rawBytes is List) {
      bytes = Uint8List.fromList(rawBytes.whereType<int>().toList());
    }

    return OfflineReportDraft(
      id: map['id'] as String,
      userId: map['userId'] as String? ?? '',
      category: map['category'] as String? ?? '',
      description: map['description'] as String? ?? '',
      lat: (map['lat'] as num).toDouble(),
      lng: (map['lng'] as num).toDouble(),
      address: map['address'] as String?,
      district: map['district'] as String?,
      photoBytes: bytes,
      photoMetadata: Map<String, dynamic>.from(map['photoMetadata'] as Map? ?? {}),
      photoSignature: map['photoSignature'] as String? ?? '',
      createdAt: map['createdAt'] as String? ?? '',
      status: (map['status'] as String?) ?? 'pending',
      lastError: map['lastError'] as String?,
      retryCount: (map['retryCount'] as int?) ?? 0,
    );
  }

  OfflineReportDraft copyWith({
    String? status,
    String? lastError,
    bool clearError = false,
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
      photoBytes: photoBytes,
      photoMetadata: photoMetadata,
      photoSignature: photoSignature,
      createdAt: createdAt,
      status: status ?? this.status,
      lastError: clearError ? null : (lastError ?? this.lastError),
      retryCount: retryCount ?? this.retryCount,
    );
  }
}
