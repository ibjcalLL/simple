"""
Universal AstroSuite - Android Edition (v1.0.5)
Single-file Kivy application.

DISCLAIMER:
This app provides educational/traditional astrology, numerology, palmistry and tarot
interpretations. It is not scientifically validated and must not be used for medical,
legal, financial, safety or other high-stakes decisions.

Astronomy engine:
Planetary longitudes use a compact low-precision orbital-elements approximation.
It is not a replacement for Swiss Ephemeris/JPL ephemerides. Birth time, timezone
and coordinates should be entered carefully. Equal houses are used in this release.
"""
from __future__ import annotations

import math
import secrets
import json
import os
from datetime import datetime, timedelta

from kivy.config import Config
Config.set("graphics", "maxfps", "30")
Config.set("graphics", "multisamples", "0")

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem

APP_NAME = "Universal AstroSuite"
APP_VERSION = "1.0.5"
DATA_FILE = "astrosuite_profile.json"

def detect_unicode_font() -> str | None:
    """Locate a system font supporting Devanagari/Unicode glyphs on Android/Desktop."""
    candidates = [
        "/system/fonts/NotoSansDevanagari-Regular.ttf",
        "/system/fonts/NotoSansDevanagariUI-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "C:\\Windows\\Fonts\\Nirmala.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

UNICODE_FONT = detect_unicode_font()

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]
SIGN_CODES = ["ARI", "TAU", "GEM", "CAN", "LEO", "VIR", "LIB", "SCO", "SAG", "CAP", "AQU", "PIS"]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu",
    "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta",
    "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
    "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati"
]
PLANETS = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
VIMSHOTTARI = [
    ("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10), ("Mars", 7),
    ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19), ("Mercury", 17)
]
PLANET_MEANINGS = {
    "Sun": "identity, vitality, purpose and confidence",
    "Moon": "emotions, habits, memory and inner needs",
    "Mercury": "learning, communication and analysis",
    "Venus": "relationships, harmony, beauty and values",
    "Mars": "initiative, courage, drive and assertion",
    "Jupiter": "growth, learning, ethics and opportunity",
    "Saturn": "discipline, responsibility, patience and structure",
}
PALM_LINES = {
    "heart": "Traditionally associated with emotional expression, affection and relationships.",
    "head": "Traditionally associated with thinking style, learning and decision-making.",
    "life": "Traditionally associated with vitality, resilience and major life transitions; it does not predict lifespan.",
    "fate": "Traditionally associated with vocation, direction and the role of external circumstances."
}
TAROT = [
    ("The Fool", "new beginnings, openness and a willingness to explore"),
    ("The Magician", "initiative, resourcefulness and focused action"),
    ("The High Priestess", "intuition, reflection and hidden knowledge"),
    ("The Empress", "creativity, care and abundance"),
    ("The Emperor", "structure, boundaries and leadership"),
    ("The Hierophant", "tradition, teaching and shared values"),
    ("The Lovers", "choices, connection and alignment"),
    ("The Chariot", "determination, direction and self-control"),
    ("Strength", "patience, courage and compassionate confidence"),
    ("The Hermit", "solitude, study and inner guidance"),
    ("Wheel of Fortune", "cycles, change and adaptability"),
    ("Justice", "fairness, accountability and clear judgment"),
    ("The Hanged Man", "a pause, surrender and a different perspective"),
    ("Death", "transition, endings and renewal; not literal death"),
    ("Temperance", "balance, moderation and integration"),
    ("The Devil", "attachments, habits and reclaiming agency"),
    ("The Tower", "disruption, revelation and rebuilding"),
    ("The Star", "hope, renewal and inspiration"),
    ("The Moon", "uncertainty, dreams and careful discernment"),
    ("The Sun", "clarity, joy and vitality"),
    ("Judgement", "reflection, accountability and a new chapter"),
    ("The World", "completion, integration and achievement")
]

def sp(n: float) -> float:
    return dp(n)

def norm360(x: float) -> float:
    return x % 360.0

def sign_of(lon: float) -> str:
    idx = int(norm360(lon) // 30)
    return f"[{SIGN_CODES[idx]}] {SIGNS[idx]}"

def deg_text(value: float) -> str:
    value = norm360(value)
    d = int(value)
    m = int((value - d) * 60)
    return f"{d:02d}° {m:02d}'"

def normalize_date_str(raw: str) -> str:
    parts = [p.strip() for p in raw.strip().split("-")]
    if len(parts) != 3:
        raise ValueError("Date must be formatted as YYYY-MM-DD.")
    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
    return datetime(year, month, day).strftime("%Y-%m-%d")

def normalize_time_str(raw: str) -> str:
    parts = [p.strip() for p in raw.strip().split(":")]
    if len(parts) not in (2, 3):
        raise ValueError("Time must be formatted as 24-hour HH:MM.")
    hour, minute = int(parts[0]), int(parts[1])
    return datetime(2000, 1, 1, hour, minute).strftime("%H:%M")

def julian_day(dt: datetime) -> float:
    """UTC datetime to Julian day."""
    y, m = dt.year, dt.month
    day = dt.day + (dt.hour + (dt.minute + dt.second / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + b - 1524.5

def solve_kepler(mean_anomaly: float, eccentricity: float) -> float:
    e = mean_anomaly
    for _ in range(12):
        denom = 1.0 - eccentricity * math.cos(e)
        if abs(denom) < 1e-12:
            break
        delta = (e - eccentricity * math.sin(e) - mean_anomaly) / denom
        e -= delta
        if abs(delta) < 1e-8:
            break
    return e

ORBIT = {
    "Mercury": (48.3313, 3.24587, 7.0047, 0.00500, 29.1241, 1.01444, 0.387098, 0.000000, 0.205635, 0.000000, 168.6562, 4.0923344368),
    "Venus": (76.6799, 1.0, 3.3946, 0.00100, 54.8910, 1.38374, 0.723330, 0.000000, 0.006773, 0.000000, 48.0052, 1.6021302244),
    "Earth": (0, 0, 0, 0, 102.9373, 0.32327364, 1.000000, 0, 0.016709, -0.000042, 100.46435, 0.985609101),
    "Mars": (49.5574, 2.11081, 1.8497, -0.00060, 286.5016, 2.92961, 1.523688, 0.000000, 0.093405, 0.000000, 19.3730, 0.5240207766),
    "Jupiter": (100.4542, 1.01053, 1.3030, -0.00500, 273.8777, 1.64505, 5.20256, 0.000000, 0.048498, 0.000000, 20.0202, 0.0830853001),
    "Saturn": (113.6634, 2.38980, 2.4886, -0.00300, 339.3939, 2.97661, 9.55475, 0.000000, 0.055546, 0.000000, 317.0207, 0.0334442282),
}

def heliocentric_xyz(name: str, centuries: float, days: float) -> tuple[float, float, float]:
    row = ORBIT[name]
    N = math.radians(row[0] + row[1] * centuries)
    inc = math.radians(row[2] + row[3] * centuries)
    w = math.radians(row[4] + row[5] * centuries)
    a = row[6] + row[7] * centuries
    ecc = row[8] + row[9] * centuries
    M = math.radians(norm360(row[10] + row[11] * days))
    E = solve_kepler(M, ecc)
    xv = a * (math.cos(E) - ecc)
    yv = a * math.sqrt(max(0.0, 1.0 - ecc * ecc)) * math.sin(E)
    v = math.atan2(yv, xv)
    r = math.hypot(xv, yv)
    xh = r * (math.cos(N) * math.cos(v + w) - math.sin(N) * math.sin(v + w) * math.cos(inc))
    yh = r * (math.sin(N) * math.cos(v + w) + math.cos(N) * math.sin(v + w) * math.cos(inc))
    zh = r * math.sin(v + w) * math.sin(inc)
    return xh, yh, zh

def planetary_longitudes(dt_utc: datetime) -> dict[str, float]:
    jd = julian_day(dt_utc)
    days = jd - 2451545.0
    T = days / 36525.0
    earth = heliocentric_xyz("Earth", T, days)
    result = {}
    for p in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn"):
        x, y, _ = heliocentric_xyz(p, T, days)
        gx, gy = x - earth[0], y - earth[1]
        result[p] = norm360(math.degrees(math.atan2(gy, gx)))
    result["Sun"] = norm360(math.degrees(math.atan2(-earth[1], -earth[0])))
    L = norm360(218.316 + 13.176396 * days)
    Mm = math.radians(norm360(134.963 + 13.064993 * days))
    Ms = math.radians(norm360(357.529 + 0.98560028 * days))
    D = math.radians(norm360(297.850 + 12.190749 * days))
    F = math.radians(norm360(93.272 + 13.229350 * days))
    moon = (
        L
        + 6.289 * math.sin(Mm)
        + 1.274 * math.sin(2 * D - Mm)
        + 0.658 * math.sin(2 * D)
        + 0.214 * math.sin(2 * Mm)
        - 0.186 * math.sin(Ms)
        - 0.114 * math.sin(2 * F)
    )
    result["Moon"] = norm360(moon)
    return result

def lahiri_ayanamsa(dt_utc: datetime) -> float:
    years = (julian_day(dt_utc) - 2451545.0) / 365.2425
    return 23.85675 + years * (50.290966 / 3600.0)

def ascendant_longitude(dt_utc: datetime, latitude: float, longitude: float) -> float:
    jd = julian_day(dt_utc)
    T = (jd - 2451545.0) / 36525.0
    gmst = norm360(
        280.46061837
        + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * T * T
        - (T * T * T) / 38710000.0
    )
    lst = math.radians(norm360(gmst + longitude))
    eps = math.radians(23.439291 - 0.0130042 * T)
