/// User model representing authenticated citizen/user profile.
class UserModel {
  final String id;
  final String phone;
  final String? nameAr;
  final String? nameEn;
  final String? email;
  final String role;
  final String? avatarUrl;

  UserModel({
    required this.id,
    required this.phone,
    this.nameAr,
    this.nameEn,
    this.email,
    required this.role,
    this.avatarUrl,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] as String,
      phone: json['phone'] as String,
      nameAr: json['name_ar'] as String?,
      nameEn: json['name_en'] as String?,
      email: json['email'] as String?,
      role: (json['role'] as String?) ?? 'citizen',
      avatarUrl: json['avatar_url'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'phone': phone,
      'name_ar': nameAr,
      'name_en': nameEn,
      'email': email,
      'role': role,
      'avatar_url': avatarUrl,
    };
  }

  String get displayName => nameAr ?? nameEn ?? phone;
}
