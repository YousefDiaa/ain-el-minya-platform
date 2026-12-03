// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'Ain El Minya';

  @override
  String get appTagline => 'Smart Civic Reporting Platform for El Minya';

  @override
  String get ok => 'OK';

  @override
  String get cancel => 'Cancel';

  @override
  String get confirm => 'Confirm';

  @override
  String get save => 'Save';

  @override
  String get retry => 'Retry';

  @override
  String get loading => 'Loading...';

  @override
  String get error => 'An unexpected error occurred';

  @override
  String get loginTitle => 'Sign In';

  @override
  String get loginSubtitle => 'Enter your mobile phone number to proceed';

  @override
  String get phoneLabel => 'Mobile Phone Number';

  @override
  String get phoneHint => '010xxxxxxxx';

  @override
  String get sendOtp => 'Send Verification Code';

  @override
  String get otpTitle => 'Verification Code';

  @override
  String get otpSubtitle => 'Enter the 6-digit code sent to your phone';

  @override
  String get otpHint => 'Enter the 6-digit code';

  @override
  String get verify => 'Verify & Continue';

  @override
  String get resendOtp => 'Resend Code';

  @override
  String get navMap => 'Map';

  @override
  String get navMyReports => 'My Reports';

  @override
  String get navNewReport => 'New Report';

  @override
  String get navNotifications => 'Notifications';

  @override
  String get navAccount => 'My account';

  @override
  String get navProfile => 'Profile';

  @override
  String get cameraTitle => 'Capture Incident Photo';

  @override
  String get cameraHint =>
      'Live sensor capture only with tamper-proof digital watermark';

  @override
  String get watermarkNotice =>
      'Digitally watermarked and geo-tagged for El Minya';

  @override
  String get shutterButton => 'Capture';

  @override
  String get gpsAcquiring => 'Acquiring GPS location...';

  @override
  String get gpsError => 'Failed to acquire location coordinates';

  @override
  String get outsideBoundsError =>
      'Location is outside El Minya Governorate bounds';

  @override
  String get reportFormTitle => 'Report Details';

  @override
  String get categorySelect => 'Select Category';

  @override
  String get catGarbage => 'Garbage Accumulation';

  @override
  String get catRoad => 'Road Damage';

  @override
  String get catLighting => 'Lighting Failure';

  @override
  String get catWater => 'Water Leak';

  @override
  String get catOther => 'Other Issue';

  @override
  String get descriptionLabel => 'Problem Description';

  @override
  String get descriptionHint =>
      'Describe the issue clearly (min 20 characters)...';

  @override
  String get addressOptional => 'Address or Landmark (optional)';

  @override
  String get districtOptional => 'District or Center (optional)';

  @override
  String get locationConfirm => 'Confirm Location';

  @override
  String get pinWarningTolerance =>
      'Warning: Keep map pin within 100 meters of the photo location.';

  @override
  String get resetToPhotoLocation => 'Reset to Photo Location';

  @override
  String get submitReport => 'Submit Report';

  @override
  String get submitting => 'Submitting and signing report...';

  @override
  String get reportSuccessTitle => 'Report Submitted Successfully';

  @override
  String get reportSuccessSubtitle =>
      'Thank you for contributing to El Minya Governorate';

  @override
  String get reportNumber => 'Report Number';

  @override
  String get trackReport => 'Track Report Status';

  @override
  String get backToHome => 'Back to Home';

  @override
  String get statusSubmitted => 'Submitted';

  @override
  String get statusInReview => 'In Review';

  @override
  String get statusRouted => 'Routed';

  @override
  String get statusInProgress => 'In Progress';

  @override
  String get statusEscalated => 'Escalated';

  @override
  String get statusResolved => 'Resolved';

  @override
  String get statusRejected => 'Rejected';

  @override
  String get statusDuplicate => 'Duplicate';

  @override
  String get upvote => 'Upvote';

  @override
  String get upvoted => 'Upvoted';

  @override
  String get upvoteCount => 'upvotes';

  @override
  String get offlineQueueTitle => 'Reports saved on this phone';

  @override
  String get offlineSavedMessage =>
      'Saved on your phone. It will upload by itself once any network is back, however long that takes.';

  @override
  String get language => 'Language';

  @override
  String get langArabic => 'العربية';

  @override
  String get langEnglish => 'English';

  @override
  String get logout => 'Sign Out';

  @override
  String get logoutConfirm => 'Are you sure you want to sign out?';

  @override
  String get offlineQueueHint =>
      'These reports are stored on your phone and upload automatically when the internet returns.';

  @override
  String get offlineSyncNow => 'Sync now';

  @override
  String get offlineDraftPending => 'Waiting for a connection';

  @override
  String get offlineDraftSyncing => 'Sending';

  @override
  String get offlineDraftFailed => 'Failed to send';

  @override
  String get offlineRetry => 'Retry';

  @override
  String get offlineSyncEmpty => 'Nothing waiting to send';

  @override
  String offlineSyncSummary(int uploaded, int failed, int waiting) {
    return 'Uploaded $uploaded, failed $failed, waiting $waiting';
  }
}
