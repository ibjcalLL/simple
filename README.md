# Universal AstroSuite — Android v1.0.4

Universal AstroSuite is a Kivy Android application for educational and traditional astrology, numerology, user-guided palmistry, tarot reflection and numerology compatibility.

## v1.0.4 — Comparative analysis and traditional remedies

The comparative report starts with three brief bullet-point sections:

1. **Strong points** — symbolic themes from Vedic and Western sign-element counts and numerology.
2. **Weak points / areas for growth** — the least-represented Vedic chart element, numerology growth themes and optional palmistry observations entered by the user.
3. **Problems / potential watch-points** — reflection prompts, not diagnoses or predictions.

The report then presents its comparative basis and recommends traditional Yantra and Mantra practices associated with the identified symbolic growth themes. It may include a primary chart-element association and a secondary numerology association. Users can choose one low-cost devotional practice; there is no need to buy expensive objects, gemstones or paid rituals.

**Important:** This is a transparent symbolic heuristic, not a scientifically validated way to identify strengths, weaknesses or life problems. Yantra and Mantra suggestions are traditional devotional practices, not proven treatments or guaranteed solutions. They must not replace qualified medical, legal, financial or mental-health support. Do not undertake harmful, coercive or unsafe rituals.

## Android build and testing

- Minimum Android API: 31 (Android 12).
- Target/compile API: 36.
- ARM64 and ARMv7 architectures are configured.
- Redmi A2 is the primary physical test target; actual installation and runtime behavior must be tested on the device.
- GitHub Actions checks Python syntax, audits dependencies, runs Bandit, builds the debug APK, verifies the APK archive and publishes a SHA-256 checksum.

The workflow pins python-for-android to a fixed develop-branch commit that includes the upstream pip self-upgrade workaround. It deliberately does not cache the .buildozer directory, because stale virtual environments can preserve the pip corruption that caused the earlier red-cross build.

## Existing limitations

- Planetary positions use a compact low-precision orbital-elements approximation, not Swiss Ephemeris/JPL-grade calculations.
- Ascendant and equal-house calculations are simplified.
- Numerology currently maps Latin A–Z letters only.
- Palmistry is user-guided symbolic interpretation; automatic palm-image analysis is not included.
- Tarot draws are randomized and intended for reflection.
- Online login, email OTP recovery, cloud sync and secure in-app update service are not implemented in this build.

## Profile and privacy

Birth profile data is stored in Android app-private storage. The app requests INTERNET permission for planned online features, but this version does not implement an online service. Do not put email passwords, OTP secrets, API keys or signing keys in source code or a public repository.

A debug APK is for testing. A production release requires a protected signing key and a release build. A successful CI build does not replace physical-device testing.
