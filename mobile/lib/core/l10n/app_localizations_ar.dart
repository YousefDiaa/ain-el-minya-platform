// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Arabic (`ar`).
class AppLocalizationsAr extends AppLocalizations {
  AppLocalizationsAr([String locale = 'ar']) : super(locale);

  @override
  String get appName => 'عين المنيا';

  @override
  String get appTagline => 'منصة البلاغات والخدمات الذكية لمحافظة المنيا';

  @override
  String get ok => 'حسناً';

  @override
  String get cancel => 'إلغاء';

  @override
  String get confirm => 'تأكيد';

  @override
  String get save => 'حفظ';

  @override
  String get retry => 'إعادة المحاولة';

  @override
  String get loading => 'جارٍ التحميل...';

  @override
  String get error => 'حدث خطأ غير متوقع';

  @override
  String get loginTitle => 'تسجيل الدخول';

  @override
  String get loginSubtitle => 'أدخل رقم هاتفك المحمول للمتابعة';

  @override
  String get phoneLabel => 'رقم الهاتف المحمول';

  @override
  String get phoneHint => '010xxxxxxxx';

  @override
  String get sendOtp => 'إرسال رمز التحقق';

  @override
  String get otpTitle => 'رمز التحقق';

  @override
  String get otpSubtitle => 'أدخل رمز التحقق المرسل إلى هاتفك';

  @override
  String get otpHint => 'أدخل الرمز المكون من 6 أرقام';

  @override
  String get verify => 'تحقق والمتابعة';

  @override
  String get resendOtp => 'إعادة إرسال الرمز';

  @override
  String get navMap => 'الخريطة';

  @override
  String get navMyReports => 'بلاغاتي';

  @override
  String get navNewReport => 'تقديم بلاغ';

  @override
  String get navNotifications => 'الإشعارات';

  @override
  String get navAccount => 'حسابي';

  @override
  String get navProfile => 'الملف الشخصي';

  @override
  String get cameraTitle => 'التقاط صورة البلاغ';

  @override
  String get cameraHint => 'التقاط مباشر فقط لتوثيق المشكلة بالبصمة الرقمية';

  @override
  String get watermarkNotice =>
      'صورة موثقة رقمياً ومحددة جغرافياً بمحافظة المنيا';

  @override
  String get shutterButton => 'التقاط';

  @override
  String get gpsAcquiring => 'جاري تحديد إحداثيات GPS...';

  @override
  String get gpsError => 'تعذر الحصول على إحداثيات الموقع';

  @override
  String get outsideBoundsError => 'الموقع خارج النطاق الجغرافي لمحافظة المنيا';

  @override
  String get reportFormTitle => 'تفاصيل البلاغ';

  @override
  String get categorySelect => 'اختر فئة البلاغ';

  @override
  String get catGarbage => 'تراكم القمامة';

  @override
  String get catRoad => 'تلف الطرق';

  @override
  String get catLighting => 'أعطال الإنارة';

  @override
  String get catWater => 'تسريبات المياه';

  @override
  String get catOther => 'مشكلة أخرى';

  @override
  String get descriptionLabel => 'وصف المشكلة';

  @override
  String get descriptionHint => 'صف المشكلة بدقة (لا يقل عن 20 حرفاً)...';

  @override
  String get addressOptional => 'العنوان أو معلم قريب (اختياري)';

  @override
  String get districtOptional => 'المركز أو الحي (اختياري)';

  @override
  String get locationConfirm => 'تأكيد الموقع الجغرافي';

  @override
  String get pinWarningTolerance =>
      'تحذير: لا تبعد موقع الدبوس عن موقع التقاط الصورة بأكثر من 100 متر.';

  @override
  String get resetToPhotoLocation => 'إعادة تعيين لموقع الصورة';

  @override
  String get submitReport => 'إرسال البلاغ';

  @override
  String get submitting => 'جارٍ إرسال البلاغ وتوثيقه...';

  @override
  String get reportSuccessTitle => 'تم تسجيل البلاغ بنجاح';

  @override
  String get reportSuccessSubtitle =>
      'شكراً لمساهمتك الإيجابية في خدمة محافظة المنيا';

  @override
  String get reportNumber => 'رقم البلاغ';

  @override
  String get trackReport => 'متابعة حالة البلاغ';

  @override
  String get backToHome => 'العودة للرئيسية';

  @override
  String get statusSubmitted => 'تم التقديم';

  @override
  String get statusInReview => 'قيد المراجعة';

  @override
  String get statusRouted => 'تم التوجيه';

  @override
  String get statusInProgress => 'قيد التنفيذ';

  @override
  String get statusEscalated => 'تم التصعيد';

  @override
  String get statusResolved => 'تم الحل';

  @override
  String get statusRejected => 'مرفوض';

  @override
  String get statusDuplicate => 'مكرر';

  @override
  String get upvote => 'تأييد البلاغ';

  @override
  String get upvoted => 'تم التأييد';

  @override
  String get upvoteCount => 'تأييد';

  @override
  String get offlineQueueTitle => 'بلاغات محفوظة على الهاتف';

  @override
  String get offlineSavedMessage =>
      'تم حفظ البلاغ على هاتفك وسيُرفع تلقائياً عند عودة أي شبكة، مهما طال الوقت.';

  @override
  String get language => 'اللغة';

  @override
  String get langArabic => 'العربية';

  @override
  String get langEnglish => 'English';

  @override
  String get logout => 'تسجيل الخروج';

  @override
  String get logoutConfirm => 'هل أنت متأكد من تسجيل الخروج؟';

  @override
  String get offlineQueueHint =>
      'هذه البلاغات محفوظة على هاتفك. تُرفع تلقائياً عند عودة الإنترنت.';

  @override
  String get offlineSyncNow => 'مزامنة الآن';

  @override
  String get offlineDraftPending => 'بانتظار الاتصال';

  @override
  String get offlineDraftSyncing => 'جاري الإرسال';

  @override
  String get offlineDraftFailed => 'فشل الإرسال';

  @override
  String get offlineRetry => 'إعادة المحاولة';

  @override
  String get offlineSyncEmpty => 'لا توجد بلاغات بانتظار الإرسال';

  @override
  String offlineSyncSummary(int uploaded, int failed, int waiting) {
    return 'تم رفع $uploaded، فشل $failed، بانتظار الاتصال $waiting';
  }
}
