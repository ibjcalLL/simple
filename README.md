# Universal AstroSuite — Android v1.0.5

A lightweight Python/Kivy Android application combining introductory Vedic and Western astrology, numerology, guided palmistry reflection, tarot, and numerology compatibility.

## What's New in v1.0.5 — Stability & Android Compatibility Upgrade

- **Stabilized Android Build Pipeline:** Switched to the Kivy `2.3.1` LTS Android toolchain (`API 34`, `NDK 25b`, `python-for-android v2024.01.21`), fixed `buildozer.spec` formatting, and wired `main.py` as the verified Buildozer entry point.
- **Android Devanagari & Symbol Rendering:** Automatically detects Android's system `NotoSansDevanagari` font so Sanskrit mantras render cleanly alongside Romanized transliterations, while using clear sign codes (`[ARI]`, `[TAU]`, etc.) across all devices.
- **Input Normalization & Validation:** Automatically normalizes single-digit dates and times (e.g., `1995-5-9` -> `1995-05-09`) and validates birth dates across Numerology, Compatibility, and Reports.
- **Responsive Mobile Layout:** Dynamically sizes tab headers to fit compact portrait screens cleanly.

## Comparative Analysis & Traditional Remedies

The generated report begins with three brief bullet-point sections:

1. **Strong points** — symbolic themes supported by Vedic and Western sign-element counts and numerology.
2. **Weak points / areas for growth** — the least-represented Vedic chart element, numerology growth themes, and optional faint/broken palm-line observations entered by the user.
3. **Problems / potential watch-points** — practical reflection prompts, not diagnoses or predictions.

The report then presents its comparative basis and recommends traditional Yantra and Mantra practices associated with the identified symbolic growth themes. A primary suggestion is based on the least-represented Vedic chart element; a secondary numerology association is shown when different.

**Important:** This is a transparent symbolic heuristic, not a scientifically validated method for identifying actual strengths, weaknesses, or life problems. Yantra and Mantra suggestions are traditional devotional practices, not proven treatments or guaranteed solutions. No expensive purchase, gemstone, fasting, or paid ritual is required. Do not undertake harmful or coercive rituals, and do not replace qualified medical, legal, financial, or mental-health support.

## Android Build Specifications

- **Minimum Android API:** 24 (Android 7.0 Nougat — supports modern devices as well as entry-level/older phones like Redmi A2)
- **Target / Compile API:** 34 (Android 14)
- **NDK:** 25b (Kivy `2.3.1` LTS compatible)
- **Architectures:** `arm64-v8a` and `armeabi-v7a`
- **Build Environment:** Java 17, Python 3.11, Buildozer 1.5.0, Cython 0.29.36
- **CI Security & Integrity Checks:** GitHub Actions runs Python syntax compilation, `pip-audit` dependency checks, `bandit` static security scans, APK archive verification (`unzip -t`), and `SHA256SUMS.txt` checksum generation.

## Build from GitHub

1. Place `main.py`, `app.py`, `requirements.txt`, `.gitignore`, and `README.md` in the repository root.
2. Place the workflow file at `.github/workflows/build.yml`.
3. Commit and push the files to `main` or `master`, or trigger the workflow manually under **Actions -> Universal AstroSuite - Android APK**.
4. Wait for all security checks and the Android APK build to finish.
5. Download **`Universal-AstroSuite-Android-APK`** from the successful run's **Artifacts** section and verify its SHA-256 checksum against `SHA256SUMS.txt`.

## Birth Profile

Enter birth date (`YYYY-MM-DD`), 24-hour local time (`HH:MM`), UTC offset, latitude, and longitude in decimal degrees (north/east positive). India uses UTC offset `5.5`. Example Kolkata coordinates: latitude `22.5726`, longitude `88.3639`.

## Known Limitations

- The orbital-elements engine is compact and low precision, not Swiss Ephemeris/JPL-grade output; critical placements should be independently verified.
- Ascendant and equal-house calculations are simplified.
- Numerology maps Latin `A–Z` letters only.
- Palmistry is user-guided symbolic interpretation; automatic palm-image analysis is not included.
- Tarot draws use `secrets` cryptographic randomness for reflection only.
- Online login, cloud sync, and in-app updates are not implemented in this offline build.

## Local Desktop Test

Install Python 3.11, then run:

```bash
python -m pip install -r requirements.txt
python main.py
```
