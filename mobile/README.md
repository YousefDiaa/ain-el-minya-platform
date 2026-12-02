# Ain El Minya — Flutter Mobile App

Citizen-facing mobile application for the **Ain El Minya** smart civic reporting
platform. Built with Flutter 3.x and Dart 3.x for Android, iOS, Web, and Windows.

## Features

- Phone OTP authentication with JWT access/refresh tokens stored in secure storage.
- Camera-only report capture with hardware GPS and HMAC-SHA256 digital watermark.
- El Minya Governorate bounding-box validation.
- AI-assisted category detection and bilingual report descriptions.
- Offline draft queue with automatic retry when connectivity returns.
- Public incident map, personal report tracking, notifications, and profile.
- Full Arabic (RTL) and English (LTR) localization.

## Prerequisites

- Flutter SDK 3.16+ with Dart 3.2+
- Android Studio (Android) or Xcode (iOS)
- A running backend API (see the root [SETUP.md](../SETUP.md))

## Run

```bash
flutter pub get
flutter run
```

Default API base URLs:

| Target | URL |
|---|---|
| Web / Windows | `http://localhost:8000/api/v1` |
| Android emulator | `http://10.0.2.2:8000/api/v1` |
| Physical device | `http://<PC-LAN-IP>:8000/api/v1` |

Override the URL for a physical phone or a remote server:

```bash
flutter run --dart-define=API_BASE_URL=http://192.168.1.20:8000/api/v1
```

Make sure the backend listens on `0.0.0.0`, the phone and PC are on the same
network, and the firewall allows TCP port `8000`.

## Tests & analysis

```bash
flutter analyze
flutter test
```

## Build a release APK

```bash
flutter build apk --release --dart-define=API_BASE_URL=https://api.your-domain.com/api/v1
```

## Security notes

- `lib/core/config/app_constants.dart` contains the development
  `WATERMARK_SECRET`. It must match `WATERMARK_SECRET` in `backend/.env`.
- For production, inject the secret at build time and rotate the development key.
- Never commit signing keys (`*.jks`, `*.keystore`) or `local.properties`.
