# Universal AstroSuite Android — v1.0.3 maintenance upgrade

A lightweight Kivy Android application for traditional astrology, numerology,
user-guided palmistry, tarot reflection and numerology compatibility.

## Android compatibility target

- Minimum Android API: 31 (Android 12).
- Target/compile API: 36 (Android 16).
- Android 17 devices (API 37) are intended to run this API-36-targeted app using
  Android's backward-compatibility behavior; an API-37-specific build is not
  claimed or required for Android 17 installation.
- ARM64 and ARMv7 APK architectures are included for broad device coverage.
- Redmi A2 is the primary physical test device. Xiaomi lists it with a Helio G36
  and Android Go software; exact RAM and OS version vary by model/region.

## Changes in v1.0.3

- Smaller, vertical header and compact tabs for narrow phone screens.
- Keyboard layout adjustment and larger text-entry controls.
- Frame-rate cap at 30 FPS and multisampling disabled to reduce graphics load.
- Added a Privacy, Security & Help tab.
- Added confirmation-protected deletion of the local birth profile.
- Local profile remains in the app-private data directory; atomic writes retained.
- Android backup disabled to reduce accidental exposure of birth-profile data.
- Workflow now targets API 36 with minimum API 31, uses NDK 28c, and builds
  both ARM64 and ARMv7 variants.
- CI runs Python syntax validation, dependency vulnerability audit and Bandit
  static security analysis before the Android build.

## Security boundaries

The app requests no camera, microphone, contacts, SMS, location or shared-storage
permission. INTERNET is retained for the planned online service, but network login,
sync, cloud storage and automatic updates are not implemented in this build.
The app does not download or install executable files. Profile data is stored in
Android app-private storage. Keep Play Protect enabled and install only APKs
from the project's trusted GitHub Actions artifact.

No app can guarantee protection from every malware infection on a device. This
app is not an antivirus and does not scan or remove malware. A debug APK is for
testing; production distribution requires a properly protected release-signing
key and a release build.

## Build with GitHub Actions

1. Place `app.py`, `requirements.txt`, `README.md` and
   `.github/workflows/build.yml` in the repository root / exact workflow path.
2. Push to `main` or `master`, or manually run the workflow in GitHub Actions.
3. Wait for the security checks and Android build to pass.
4. Download `Universal-AstroSuite-Android-APK` from the successful run.
5. Extract and install `Universal-AstroSuite-1.0.3-debug.apk` on the phone.
6. On Redmi A2, test first launch, scrolling, keyboard input, profile save/delete,
   chart calculation, each tab, background/resume and repeated launches.

The workflow verifies the APK ZIP structure and publishes a SHA-256 checksum.
A successful CI build does not replace a physical-device test.

## Features not implemented yet

- Admin Login with email OTP and two-email recovery.
- Actual online-first backend service and offline fallback.
- Secure in-app update checking/downloading.
- PDF report export and automatic palm-image analysis.

Do not place email passwords, OTP secrets, API keys or signing keys in source
code or a public repository. OTP and recovery require a trusted backend.

## Existing calculation limitations

- Planetary positions use a compact, low-precision orbital-elements approximation.
- Ascendant and equal-house calculations are simplified.
- Numerology maps Latin A-Z letters only.
- Palmistry is user-guided symbolic interpretation, not image recognition.
- Tarot draws are randomized and intended for reflection.
- These methods are not scientifically validated and must not be used for
  medical, legal, financial, safety or other high-stakes decisions.
