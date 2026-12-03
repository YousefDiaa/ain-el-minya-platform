import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/intl.dart' as intl;

import 'app_localizations_ar.dart';
import 'app_localizations_en.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'l10n/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
      : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegate, GlobalCupertinoLocalizations.delegate,
  /// and GlobalWidgetsLocalizations.delegate.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
    delegate,
    GlobalMaterialLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
  ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('ar'),
    Locale('en')
  ];

  /// No description provided for @appName.
  ///
  /// In ar, this message translates to:
  /// **'عين المنيا'**
  String get appName;

  /// No description provided for @appTagline.
  ///
  /// In ar, this message translates to:
  /// **'منصة البلاغات والخدمات الذكية لمحافظة المنيا'**
  String get appTagline;

  /// No description provided for @ok.
  ///
  /// In ar, this message translates to:
  /// **'حسناً'**
  String get ok;

  /// No description provided for @cancel.
  ///
  /// In ar, this message translates to:
  /// **'إلغاء'**
  String get cancel;

  /// No description provided for @confirm.
  ///
  /// In ar, this message translates to:
  /// **'تأكيد'**
  String get confirm;

  /// No description provided for @save.
  ///
  /// In ar, this message translates to:
  /// **'حفظ'**
  String get save;

  /// No description provided for @retry.
  ///
  /// In ar, this message translates to:
  /// **'إعادة المحاولة'**
  String get retry;

  /// No description provided for @loading.
  ///
  /// In ar, this message translates to:
  /// **'جارٍ التحميل...'**
  String get loading;

  /// No description provided for @error.
  ///
  /// In ar, this message translates to:
  /// **'حدث خطأ غير متوقع'**
  String get error;

  /// No description provided for @loginTitle.
  ///
  /// In ar, this message translates to:
  /// **'تسجيل الدخول'**
  String get loginTitle;

  /// No description provided for @loginSubtitle.
  ///
  /// In ar, this message translates to:
  /// **'أدخل رقم هاتفك المحمول للمتابعة'**
  String get loginSubtitle;

  /// No description provided for @phoneLabel.
  ///
  /// In ar, this message translates to:
  /// **'رقم الهاتف المحمول'**
  String get phoneLabel;

  /// No description provided for @phoneHint.
  ///
  /// In ar, this message translates to:
  /// **'010xxxxxxxx'**
  String get phoneHint;

  /// No description provided for @sendOtp.
  ///
  /// In ar, this message translates to:
  /// **'إرسال رمز التحقق'**
  String get sendOtp;

  /// No description provided for @otpTitle.
  ///
  /// In ar, this message translates to:
  /// **'رمز التحقق'**
  String get otpTitle;

  /// No description provided for @otpSubtitle.
  ///
  /// In ar, this message translates to:
  /// **'أدخل رمز التحقق المرسل إلى هاتفك'**
  String get otpSubtitle;

  /// No description provided for @otpHint.
  ///
  /// In ar, this message translates to:
  /// **'أدخل الرمز المكون من 6 أرقام'**
  String get otpHint;

  /// No description provided for @verify.
  ///
  /// In ar, this message translates to:
  /// **'تحقق والمتابعة'**
  String get verify;

  /// No description provided for @resendOtp.
  ///
  /// In ar, this message translates to:
  /// **'إعادة إرسال الرمز'**
  String get resendOtp;

  /// No description provided for @navMap.
  ///
  /// In ar, this message translates to:
  /// **'الخريطة'**
  String get navMap;

  /// No description provided for @navMyReports.
  ///
  /// In ar, this message translates to:
  /// **'بلاغاتي'**
  String get navMyReports;

  /// No description provided for @navNewReport.
  ///
  /// In ar, this message translates to:
  /// **'تقديم بلاغ'**
  String get navNewReport;

  /// No description provided for @navNotifications.
  ///
  /// In ar, this message translates to:
  /// **'الإشعارات'**
  String get navNotifications;

  /// No description provided for @navAccount.
  ///
  /// In ar, this message translates to:
  /// **'حسابي'**
  String get navAccount;

  /// No description provided for @navProfile.
  ///
  /// In ar, this message translates to:
  /// **'الملف الشخصي'**
  String get navProfile;

  /// No description provided for @cameraTitle.
  ///
  /// In ar, this message translates to:
  /// **'التقاط صورة البلاغ'**
  String get cameraTitle;

  /// No description provided for @cameraHint.
  ///
  /// In ar, this message translates to:
  /// **'التقاط مباشر فقط لتوثيق المشكلة بالبصمة الرقمية'**
  String get cameraHint;

  /// No description provided for @watermarkNotice.
  ///
  /// In ar, this message translates to:
  /// **'صورة موثقة رقمياً ومحددة جغرافياً بمحافظة المنيا'**
  String get watermarkNotice;

  /// No description provided for @shutterButton.
  ///
  /// In ar, this message translates to:
  /// **'التقاط'**
  String get shutterButton;

  /// No description provided for @gpsAcquiring.
  ///
  /// In ar, this message translates to:
  /// **'جاري تحديد إحداثيات GPS...'**
  String get gpsAcquiring;

  /// No description provided for @gpsError.
  ///
  /// In ar, this message translates to:
  /// **'تعذر الحصول على إحداثيات الموقع'**
  String get gpsError;

  /// No description provided for @outsideBoundsError.
  ///
  /// In ar, this message translates to:
  /// **'الموقع خارج النطاق الجغرافي لمحافظة المنيا'**
  String get outsideBoundsError;

  /// No description provided for @reportFormTitle.
  ///
  /// In ar, this message translates to:
  /// **'تفاصيل البلاغ'**
  String get reportFormTitle;

  /// No description provided for @categorySelect.
  ///
  /// In ar, this message translates to:
  /// **'اختر فئة البلاغ'**
  String get categorySelect;

  /// No description provided for @catGarbage.
  ///
  /// In ar, this message translates to:
  /// **'تراكم القمامة'**
  String get catGarbage;

  /// No description provided for @catRoad.
  ///
  /// In ar, this message translates to:
  /// **'تلف الطرق'**
  String get catRoad;

  /// No description provided for @catLighting.
  ///
  /// In ar, this message translates to:
  /// **'أعطال الإنارة'**
  String get catLighting;

  /// No description provided for @catWater.
  ///
  /// In ar, this message translates to:
  /// **'تسريبات المياه'**
  String get catWater;

  /// No description provided for @catOther.
  ///
  /// In ar, this message translates to:
  /// **'مشكلة أخرى'**
  String get catOther;

  /// No description provided for @descriptionLabel.
  ///
  /// In ar, this message translates to:
  /// **'وصف المشكلة'**
  String get descriptionLabel;

  /// No description provided for @descriptionHint.
  ///
  /// In ar, this message translates to:
  /// **'صف المشكلة بدقة (لا يقل عن 20 حرفاً)...'**
  String get descriptionHint;

  /// No description provided for @addressOptional.
  ///
  /// In ar, this message translates to:
  /// **'العنوان أو معلم قريب (اختياري)'**
  String get addressOptional;

  /// No description provided for @districtOptional.
  ///
  /// In ar, this message translates to:
  /// **'المركز أو الحي (اختياري)'**
  String get districtOptional;

  /// No description provided for @locationConfirm.
  ///
  /// In ar, this message translates to:
  /// **'تأكيد الموقع الجغرافي'**
  String get locationConfirm;

  /// No description provided for @pinWarningTolerance.
  ///
  /// In ar, this message translates to:
  /// **'تحذير: لا تبعد موقع الدبوس عن موقع التقاط الصورة بأكثر من 100 متر.'**
  String get pinWarningTolerance;

  /// No description provided for @resetToPhotoLocation.
  ///
  /// In ar, this message translates to:
  /// **'إعادة تعيين لموقع الصورة'**
  String get resetToPhotoLocation;

  /// No description provided for @submitReport.
  ///
  /// In ar, this message translates to:
  /// **'إرسال البلاغ'**
  String get submitReport;

  /// No description provided for @submitting.
  ///
  /// In ar, this message translates to:
  /// **'جارٍ إرسال البلاغ وتوثيقه...'**
  String get submitting;

  /// No description provided for @reportSuccessTitle.
  ///
  /// In ar, this message translates to:
  /// **'تم تسجيل البلاغ بنجاح'**
  String get reportSuccessTitle;

  /// No description provided for @reportSuccessSubtitle.
  ///
  /// In ar, this message translates to:
  /// **'شكراً لمساهمتك الإيجابية في خدمة محافظة المنيا'**
  String get reportSuccessSubtitle;

  /// No description provided for @reportNumber.
  ///
  /// In ar, this message translates to:
  /// **'رقم البلاغ'**
  String get reportNumber;

  /// No description provided for @trackReport.
  ///
  /// In ar, this message translates to:
  /// **'متابعة حالة البلاغ'**
  String get trackReport;

  /// No description provided for @backToHome.
  ///
  /// In ar, this message translates to:
  /// **'العودة للرئيسية'**
  String get backToHome;

  /// No description provided for @statusSubmitted.
  ///
  /// In ar, this message translates to:
  /// **'تم التقديم'**
  String get statusSubmitted;

  /// No description provided for @statusInReview.
  ///
  /// In ar, this message translates to:
  /// **'قيد المراجعة'**
  String get statusInReview;

  /// No description provided for @statusRouted.
  ///
  /// In ar, this message translates to:
  /// **'تم التوجيه'**
  String get statusRouted;

  /// No description provided for @statusInProgress.
  ///
  /// In ar, this message translates to:
  /// **'قيد التنفيذ'**
  String get statusInProgress;

  /// No description provided for @statusEscalated.
  ///
  /// In ar, this message translates to:
  /// **'تم التصعيد'**
  String get statusEscalated;

  /// No description provided for @statusResolved.
  ///
  /// In ar, this message translates to:
  /// **'تم الحل'**
  String get statusResolved;

  /// No description provided for @statusRejected.
  ///
  /// In ar, this message translates to:
  /// **'مرفوض'**
  String get statusRejected;

  /// No description provided for @statusDuplicate.
  ///
  /// In ar, this message translates to:
  /// **'مكرر'**
  String get statusDuplicate;

  /// No description provided for @upvote.
  ///
  /// In ar, this message translates to:
  /// **'تأييد البلاغ'**
  String get upvote;

  /// No description provided for @upvoted.
  ///
  /// In ar, this message translates to:
  /// **'تم التأييد'**
  String get upvoted;

  /// No description provided for @upvoteCount.
  ///
  /// In ar, this message translates to:
  /// **'تأييد'**
  String get upvoteCount;

  /// No description provided for @offlineQueueTitle.
  ///
  /// In ar, this message translates to:
  /// **'بلاغات محفوظة على الهاتف'**
  String get offlineQueueTitle;

  /// No description provided for @offlineSavedMessage.
  ///
  /// In ar, this message translates to:
  /// **'تم حفظ البلاغ على هاتفك وسيُرفع تلقائياً عند عودة أي شبكة، مهما طال الوقت.'**
  String get offlineSavedMessage;

  /// No description provided for @language.
  ///
  /// In ar, this message translates to:
  /// **'اللغة'**
  String get language;

  /// No description provided for @langArabic.
  ///
  /// In ar, this message translates to:
  /// **'العربية'**
  String get langArabic;

  /// No description provided for @langEnglish.
  ///
  /// In ar, this message translates to:
  /// **'English'**
  String get langEnglish;

  /// No description provided for @logout.
  ///
  /// In ar, this message translates to:
  /// **'تسجيل الخروج'**
  String get logout;

  /// No description provided for @logoutConfirm.
  ///
  /// In ar, this message translates to:
  /// **'هل أنت متأكد من تسجيل الخروج؟'**
  String get logoutConfirm;

  /// No description provided for @offlineQueueHint.
  ///
  /// In ar, this message translates to:
  /// **'هذه البلاغات محفوظة على هاتفك. تُرفع تلقائياً عند عودة الإنترنت.'**
  String get offlineQueueHint;

  /// No description provided for @offlineSyncNow.
  ///
  /// In ar, this message translates to:
  /// **'مزامنة الآن'**
  String get offlineSyncNow;

  /// No description provided for @offlineDraftPending.
  ///
  /// In ar, this message translates to:
  /// **'بانتظار الاتصال'**
  String get offlineDraftPending;

  /// No description provided for @offlineDraftSyncing.
  ///
  /// In ar, this message translates to:
  /// **'جاري الإرسال'**
  String get offlineDraftSyncing;

  /// No description provided for @offlineDraftFailed.
  ///
  /// In ar, this message translates to:
  /// **'فشل الإرسال'**
  String get offlineDraftFailed;

  /// No description provided for @offlineRetry.
  ///
  /// In ar, this message translates to:
  /// **'إعادة المحاولة'**
  String get offlineRetry;

  /// No description provided for @offlineSyncEmpty.
  ///
  /// In ar, this message translates to:
  /// **'لا توجد بلاغات بانتظار الإرسال'**
  String get offlineSyncEmpty;

  /// No description provided for @offlineSyncSummary.
  ///
  /// In ar, this message translates to:
  /// **'تم رفع {uploaded}، فشل {failed}، بانتظار الاتصال {waiting}'**
  String offlineSyncSummary(int uploaded, int failed, int waiting);
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['ar', 'en'].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'ar':
      return AppLocalizationsAr();
    case 'en':
      return AppLocalizationsEn();
  }

  throw FlutterError(
      'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
      'an issue with the localizations generation tool. Please file an issue '
      'on GitHub with a reproducible sample app and the gen-l10n configuration '
      'that was used.');
}
