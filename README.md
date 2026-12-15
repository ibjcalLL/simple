# Universal AstroSuite — Android v1.0.4

A single-file Python/Kivy Android application combining introductory Vedic and Western astrology, numerology, guided palmistry reflection, tarot and numerology compatibility.

## v1.0.4 — Comparative analysis and traditional remedies

The generated report begins with three brief bullet-point sections:

1. **Strong points** — symbolic themes supported by Vedic and Western sign-element counts and numerology.
2. **Weak points / areas for growth** — the least-represented Vedic chart element, numerology growth themes and optional faint/broken palm-line observations entered by the user.
3. **Problems / potential watch-points** — practical reflection prompts, not diagnoses or predictions.

The report then presents its comparative basis and recommends traditional Yantra and Mantra practices associated with the identified symbolic growth themes. A primary suggestion is based on the least-represented Vedic chart element; a secondary numerology association is shown when different. The report explains the symbolic reasoning behind the suggestions.

**Important:** This is a transparent symbolic heuristic, not a scientifically validated method for identifying actual strengths, weaknesses or life problems. Yantra and Mantra suggestions are traditional devotional practices, not proven treatments or guaranteed solutions. No expensive purchase, gemstone, fasting or paid ritual is required. Do not undertake harmful or coercive rituals, and do not replace qualified medical, legal, financial or mental-health support.

## Android build

- Minimum Android API: 31 (Android 12).
- Target/compile API: 36.
- Architectures: ARM64 and ARMv7.
- Java: 17; Python: 3.11; Buildozer: 1.5.0.
- GitHub Actions runs syntax checks, dependency audit, Bandit, APK build, APK archive verification and SHA-256 checksum generation.
- The workflow pins a python-for-android revision containing the upstream multi-ABI pip workaround. It intentionally does not cache `.buildozer`, avoiding reuse of a corrupted build virtual environment.

Android 17 compatibility and Redmi A2 installation/runtime behavior still require physical-device testing. A successful build does not prove runtime compatibility on every device.

## Build from GitHub

1. Put `app.py`, `requirements.txt`, `README.md` in the repository root.
2. Put the workflow at `.github/workflows/build.yml`.
3. Commit the files to `main` or `master`, or start the workflow manually in GitHub Actions.
4. Wait for all checks and the APK build to pass.
5. Download `Universal-AstroSuite-Android-APK` from the successful run's Artifacts section.

## Birth profile

Enter birth date and local time, UTC offset, latitude and longitude in decimal degrees (north/east positive). India uses UTC offset `5.5`. Example Kolkata coordinates: latitude `22.5726`, longitude `88.3639`.

## Known limitations

- The orbital-elements engine is compact and low precision, not Swiss Ephemeris/JPL-grade output; critical placements should be independently verified.
- Ascendant and equal-house calculations are simplified.
- Numerology maps Latin A–Z letters only.
- Palmistry is user-guided symbolic interpretation; automatic palm-image analysis is not included.
- Tarot is randomized and intended for reflection.
- Online login, email OTP recovery, cloud sync and secure in-app update service are not implemented in this build. INTERNET permission alone does not create an online service.

## Local desktop test

Install Python 3.11, then run:

```bash
python -m pip install -r requirements.txt
python app.py
```
