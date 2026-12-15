"""
Universal AstroSuite - Android Edition (v1.0.4)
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
import random
import json
import os
from datetime import datetime, date, timedelta

from kivy.config import Config
Config.set("graphics", "maxfps", "30")
Config.set("graphics", "multisamples", "0")

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem

APP_NAME = "Universal AstroSuite"
DATA_FILE = "astrosuite_profile.json"

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]
SIGN_SYMBOLS = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]
NAKSHATRAS = [
    "Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu",
    "Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta",
    "Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha",
    "Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada",
    "Uttara Bhadrapada","Revati"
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

def norm360(x):
    return x % 360.0

def sign_of(lon):
    idx = int(norm360(lon) // 30)
    return f"{SIGN_SYMBOLS[idx]} {SIGNS[idx]}"

def deg_text(value):
    value = norm360(value)
    d = int(value)
    m = int((value - d) * 60)
    return f"{d:02d}° {m:02d}'"

def julian_day(dt):
    """UTC datetime to Julian day."""
    y, m = dt.year, dt.month
    day = dt.day + (dt.hour + (dt.minute + dt.second / 60) / 60) / 24
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + b - 1524.5

def solve_kepler(mean_anomaly, eccentricity):
    e = mean_anomaly
    for _ in range(12):
        delta = (e - eccentricity * math.sin(e) - mean_anomaly) / (1 - eccentricity * math.cos(e))
        e -= delta
        if abs(delta) < 1e-8:
            break
    return e

# Approximate J2000 orbital elements, with rates per Julian century.
# Values are intentionally compact/low precision for a self-contained mobile build.
ORBIT = {
    "Mercury": (48.3313, 3.24587, 7.0047, 0.00500, 29.1241, 1.01444, 0.387098, 0.000000, 0.205635, 0.000000, 168.6562, 4.0923344368),
    "Venus": (76.6799, 1.0, 3.3946, 0.00100, 54.8910, 1.38374, 0.723330, 0.000000, 0.006773, 0.000000, 48.0052, 1.6021302244),
    "Earth": (0, 0, 0, 0, 102.9373, 0.32327364, 1.000000, 0, 0.016709, -0.000042, 100.46435, 0.985609101),
    "Mars": (49.5574, 2.11081, 1.8497, -0.00060, 286.5016, 2.92961, 1.523688, 0.000000, 0.093405, 0.000000, 19.3730, 0.5240207766),
    "Jupiter": (100.4542, 1.01053, 1.3030, -0.00500, 273.8777, 1.64505, 5.20256, 0.000000, 0.048498, 0.000000, 20.0202, 0.0830853001),
    "Saturn": (113.6634, 2.38980, 2.4886, -0.00300, 339.3939, 2.97661, 9.55475, 0.000000, 0.055546, 0.000000, 317.0207, 0.0334442282),
}

def heliocentric_xyz(name, centuries, days):
    row = ORBIT[name]
    N = math.radians(row[0] + row[1] * centuries)
    inc = math.radians(row[2] + row[3] * centuries)
    w = math.radians(row[4] + row[5] * centuries)
    a = row[6] + row[7] * centuries
    ecc = row[8] + row[9] * centuries
    M = math.radians(norm360(row[10] + row[11] * days))
    E = solve_kepler(M, ecc)
    xv = a * (math.cos(E) - ecc)
    yv = a * math.sqrt(1 - ecc * ecc) * math.sin(E)
    v = math.atan2(yv, xv)
    r = math.sqrt(xv*xv + yv*yv)
    xh = r * (math.cos(N)*math.cos(v+w) - math.sin(N)*math.sin(v+w)*math.cos(inc))
    yh = r * (math.sin(N)*math.cos(v+w) + math.cos(N)*math.sin(v+w)*math.cos(inc))
    zh = r * math.sin(v+w) * math.sin(inc)
    return xh, yh, zh

def planetary_longitudes(dt_utc):
    jd = julian_day(dt_utc)
    days = jd - 2451545.0
    T = days / 36525.0
    earth = heliocentric_xyz("Earth", T, days)
    result = {}
    for p in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn"):
        x, y, z = heliocentric_xyz(p, T, days)
        gx, gy, gz = x-earth[0], y-earth[1], z-earth[2]
        # Approximate ecliptic longitude, geocentric.
        result[p] = norm360(math.degrees(math.atan2(gy, gx)))
    # Low-precision solar longitude from Earth's heliocentric position.
    result["Sun"] = norm360(math.degrees(math.atan2(-earth[1], -earth[0])))
    # Approximate lunar longitude using a compact mean-longitude/major-perturbation model.
    L = norm360(218.316 + 13.176396 * days)
    Mm = math.radians(norm360(134.963 + 13.064993 * days))
    Ms = math.radians(norm360(357.529 + 0.98560028 * days))
    D = math.radians(norm360(297.850 + 12.190749 * days))
    F = math.radians(norm360(93.272 + 13.229350 * days))
    moon = L + 6.289*math.sin(Mm) + 1.274*math.sin(2*D-Mm) + 0.658*math.sin(2*D) + 0.214*math.sin(2*Mm) - 0.186*math.sin(Ms) - 0.114*math.sin(2*F)
    result["Moon"] = norm360(moon)
    return result

def lahiri_ayanamsa(dt_utc):
    # Approximate Lahiri ayanamsa around 23.85° at J2000, precessing ~50.29 arcsec/year.
    years = (julian_day(dt_utc) - 2451545.0) / 365.2425
    return 23.85675 + years * (50.290966 / 3600.0)

def ascendant_longitude(dt_utc, latitude, longitude):
    jd = julian_day(dt_utc)
    T = (jd - 2451545.0) / 36525.0
    gmst = norm360(280.46061837 + 360.98564736629*(jd-2451545.0) + 0.000387933*T*T - T*T*T/38710000)
    lst = math.radians(norm360(gmst + longitude))
    eps = math.radians(23.439291 - 0.0130042*T)
    lat = math.radians(max(-66.0, min(66.0, latitude)))
    # Ecliptic longitude of eastern horizon intersection.
    y = -math.cos(lst)
    x = math.sin(lst)*math.cos(eps) + math.tan(lat)*math.sin(eps)
    return norm360(math.degrees(math.atan2(y, x)))

def nakshatra_info(moon_sidereal):
    span = 360.0 / 27.0
    idx = int(norm360(moon_sidereal) / span)
    within = (norm360(moon_sidereal) - idx*span) / span
    return NAKSHATRAS[idx], idx, within

def vimshottari_start(moon_sidereal, birth_dt):
    name, idx, fraction = nakshatra_info(moon_sidereal)
    lord, years = VIMSHOTTARI[idx % 9]
    balance = years * (1.0 - fraction)
    return name, lord, balance

def calculate_chart(birth_date, birth_time, timezone_hours, latitude, longitude):
    local = datetime.strptime(f"{birth_date} {birth_time}", "%Y-%m-%d %H:%M")
    utc = local - timedelta(hours=float(timezone_hours))
    tropical = planetary_longitudes(utc)
    ayan = lahiri_ayanamsa(utc)
    sidereal = {k: norm360(v-ayan) for k, v in tropical.items()}
    asc_tropical = ascendant_longitude(utc, latitude, longitude)
    asc_sidereal = norm360(asc_tropical-ayan)
    moon_nak, dasha_lord, dasha_balance = vimshottari_start(sidereal["Moon"], utc)
    return {
        "utc": utc, "tropical": tropical, "sidereal": sidereal, "ayanamsa": ayan,
        "asc_tropical": asc_tropical, "asc_sidereal": asc_sidereal,
        "nakshatra": moon_nak, "dasha_lord": dasha_lord, "dasha_balance": dasha_balance
    }

def reduce_number(n):
    while n > 9 and n not in (11, 22, 33):
        n = sum(int(c) for c in str(n))
    return n

def numerology_date(date_string):
    digits = [int(c) for c in date_string if c.isdigit()]
    return reduce_number(sum(digits))

def letter_value(ch):
    if not ch.isalpha():
        return 0
    return (ord(ch.upper()) - ord("A")) % 9 + 1

def numerology_name(name):
    vals = [letter_value(c) for c in name if c.isalpha()]
    vowels = [letter_value(c) for c in name if c.upper() in "AEIOU"]
    consonants = [letter_value(c) for c in name if c.isalpha() and c.upper() not in "AEIOU"]
    return {
        "expression": reduce_number(sum(vals)),
        "soul": reduce_number(sum(vowels)),
        "personality": reduce_number(sum(consonants))
    }

NUMBER_MEANINGS = {
    1:"initiative, independence and leadership", 2:"cooperation, sensitivity and balance",
    3:"creativity, expression and sociability", 4:"structure, reliability and steady effort",
    5:"adaptability, freedom and exploration", 6:"care, responsibility and harmony",
    7:"analysis, reflection and spiritual inquiry", 8:"ambition, organization and material mastery",
    9:"compassion, completion and broad perspective", 11:"intuition and inspiration",
    22:"large-scale building and practical vision", 33:"service, compassion and teaching"
}

# Symbolic element associations used for comparative reflection.
SIGN_ELEMENTS = (
    "Fire", "Earth", "Air", "Water", "Fire", "Earth",
    "Air", "Water", "Fire", "Earth", "Air", "Water"
)
ELEMENT_PROFILE = {
    "Fire": {
        "strength": "initiative, courage, visibility and the ability to begin",
        "growth": "patience, pacing and checking a plan before acting",
        "watch": "starting many things quickly or reacting before considering consequences",
        "yantra": "Surya Yantra", "mantra": "ॐ घृणिः सूर्याय नमः",
        "roman": "Om Ghrini Suryaya Namah",
    },
    "Earth": {
        "strength": "practical thinking, steadiness, organization and follow-through",
        "growth": "flexibility, experimentation and adapting when circumstances change",
        "watch": "becoming overly cautious, rigid or slow to change direction",
        "yantra": "Shri Ganesh Yantra", "mantra": "ॐ गं गणपतये नमः",
        "roman": "Om Gam Ganapataye Namah",
    },
    "Air": {
        "strength": "communication, learning, analysis and exchanging ideas",
        "growth": "grounding ideas in consistent action and completing tasks",
        "watch": "overthinking, distraction or too many competing ideas",
        "yantra": "Saraswati Yantra", "mantra": "ॐ ऐं सरस्वत्यै नमः",
        "roman": "Om Aim Saraswatyai Namah",
    },
    "Water": {
        "strength": "empathy, intuition, emotional awareness and relationship sensitivity",
        "growth": "clear boundaries, emotional steadiness and expressing needs directly",
        "watch": "absorbing other people's stress or delaying decisions because of emotion",
        "yantra": "Chandra Yantra", "mantra": "ॐ सोम सोमाय नमः",
        "roman": "Om Som Somaya Namah",
    },
}
NUMBER_PROFILE = {
    1: ("initiative and leadership", "patience and listening", "acting alone or too quickly", "Surya Yantra", "ॐ घृणिः सूर्याय नमः", "Om Ghrini Suryaya Namah"),
    2: ("cooperation and sensitivity", "confidence and clear boundaries", "indecision or taking things too personally", "Chandra Yantra", "ॐ सोम सोमाय नमः", "Om Som Somaya Namah"),
    3: ("creativity and expression", "focus and finishing what is started", "scattered effort or overpromising", "Guru Yantra", "ॐ बृं बृहस्पतये नमः", "Om Brim Brihaspataye Namah"),
    4: ("structure and reliability", "flexibility and openness to change", "rigidity or resisting new approaches", "Shri Ganesh Yantra", "ॐ गं गणपतये नमः", "Om Gam Ganapataye Namah"),
    5: ("adaptability and curiosity", "consistency and routine", "restlessness or frequent changes of direction", "Budh Yantra", "ॐ बुं बुधाय नमः", "Om Bum Budhaya Namah"),
    6: ("care, responsibility and harmony", "self-care and balanced boundaries", "taking on too much responsibility", "Shukra Yantra", "ॐ शुं शुक्राय नमः", "Om Shum Shukraya Namah"),
    7: ("analysis, reflection and inquiry", "sharing ideas and staying connected", "overthinking or withdrawing", "Ketu Yantra", "ॐ कें केतवे नमः", "Om Kem Ketave Namah"),
    8: ("organization, ambition and management", "patience and balanced priorities", "excessive pressure, control or work focus", "Shani Yantra", "ॐ शं शनैश्चराय नमः", "Om Sham Shanaishcharaya Namah"),
    9: ("compassion and broad perspective", "personal boundaries and practical planning", "giving too much or leaving tasks unfinished", "Mangal Yantra", "ॐ अं अंगारकाय नमः", "Om Ang Angarakaya Namah"),
    11: ("intuition and inspiration", "grounding inspiration in daily routines", "sensitivity or mental overload", "Saraswati Yantra", "ॐ ऐं सरस्वत्यै नमः", "Om Aim Saraswatyai Namah"),
    22: ("large-scale vision and practical building", "delegation and manageable steps", "taking on too much at once", "Shri Ganesh Yantra", "ॐ गं गणपतये नमः", "Om Gam Ganapataye Namah"),
    33: ("service, compassion and teaching", "self-care and realistic limits", "neglecting personal needs while helping others", "Guru Yantra", "ॐ बृं बृहस्पतये नमः", "Om Brim Brihaspataye Namah"),
}
PALM_GROWTH_NOTES = {
    "heart": "emotional expression and relationship communication",
    "head": "decision-making, concentration and thought organization",
    "life": "energy management and sustainable routines (not lifespan)",
    "fate": "career direction, planning and adapting to circumstances",
}

def element_counts(longitudes):
    counts = {name: 0 for name in ("Fire", "Earth", "Air", "Water")}
    for planet in PLANETS:
        sign_index = int(norm360(longitudes[planet]) // 30)
        counts[SIGN_ELEMENTS[sign_index]] += 1
    return counts

def build_comparative_findings(chart, profile, palm_observations=None):
    """Create cautious, explainable cross-system themes for the report."""
    vedic_counts = element_counts(chart["sidereal"])
    western_counts = element_counts(chart["tropical"])
    vedic_top = max(vedic_counts, key=vedic_counts.get)
    vedic_low = min(vedic_counts, key=vedic_counts.get)
    western_top = max(western_counts, key=western_counts.get)
    western_low = min(western_counts, key=western_counts.get)
    life_path = numerology_date(profile["date"])
    number_data = NUMBER_PROFILE.get(life_path, NUMBER_PROFILE[1])
    name = profile.get("name", "").strip()
    name_numbers = numerology_name(name) if name else None

    strong = [
        f"Vedic chart's most represented symbolic element is {vedic_top} ({vedic_counts[vedic_top]}/7 planets): {ELEMENT_PROFILE[vedic_top]['strength']}.",
        f"Numerology Life Path {life_path} highlights {number_data[0]}.",
    ]
    if western_top == vedic_top:
        strong.append(f"Vedic and Western sign-element counts converge on {vedic_top}, emphasizing a similar symbolic quality.")
    else:
        strong.append(f"Western chart emphasizes {western_top}, while the Vedic chart emphasizes {vedic_top}; consider how both qualities can be balanced.")
    if name_numbers:
        strong.append(f"Name-number reflection: expression {name_numbers['expression']} ({NUMBER_MEANINGS.get(name_numbers['expression'], 'individual expression')}).")

    weak = [
        f"Vedic chart's least represented symbolic element is {vedic_low} ({vedic_counts[vedic_low]}/7 planets): a growth area may be {ELEMENT_PROFILE[vedic_low]['growth']}.",
        f"Life Path {life_path} growth theme: {number_data[1]}.",
    ]
    palm_observations = palm_observations or {}
    for line_key, observation in palm_observations.items():
        if observation in ("faint", "broken / fragmented"):
            weak.append(f"Palmistry reflection — {line_key.title()} line marked '{observation}': consider {PALM_GROWTH_NOTES[line_key]}.")

    problems = [
        f"Potential watch-point: {ELEMENT_PROFILE[vedic_low]['watch']}.",
        f"Numerology watch-point: {number_data[2]}.",
    ]
    if western_low != vedic_low:
        problems.append(f"The chart lenses show different least-represented elements ({vedic_low} Vedic; {western_low} Western); treat this as a reflection prompt, not a fixed defect.")
    for line_key, observation in palm_observations.items():
        if observation == "broken / fragmented":
            problems.append(f"Palmistry's traditional symbolism flags {PALM_GROWTH_NOTES[line_key]} as an area for reflection; this is not a diagnosis or prediction.")

    primary = ELEMENT_PROFILE[vedic_low]
    remedies = [
        f"Primary symbolic focus: {vedic_low} balance.",
        f"Traditional Yantra: {primary['yantra']}.",
        f"Traditional Mantra: {primary['mantra']} ({primary['roman']}).",
        f"Traditional intention: support {ELEMENT_PROFILE[vedic_low]['growth']}.",
    ]
    if number_data[3] != primary["yantra"] or number_data[4] != primary["mantra"]:
        remedies.extend([
            f"Secondary numerology association (Life Path {life_path}): {number_data[3]}.",
            f"Mantra: {number_data[4]} ({number_data[5]}).",
            "Choose one practice that feels appropriate within your own tradition; there is no need to perform every suggestion.",
        ])
    remedies.extend([
        "A simple, low-cost option is a respectful printed or digital Yantra and quiet mantra recitation, if this is part of your tradition.",
        "These are cultural/devotional suggestions, not scientifically proven treatments or guarantees. No expensive purchase, gemstone, fasting or paid ritual is required.",
    ])
    return {
        "life_path": life_path, "vedic_counts": vedic_counts, "western_counts": western_counts,
        "strong": strong, "weak": weak, "problems": problems, "remedies": remedies,
    }

def build_chart_text(chart, mode):
    lines = []
    lines.append(f"Birth time converted to UTC: {chart['utc'].strftime('%Y-%m-%d %H:%M')} UTC")
    lines.append(f"Approx. Lahiri ayanamsa: {chart['ayanamsa']:.3f}°")
    lines.append(f"Ascendant: {sign_of(chart['sidereal' if mode == 'Vedic' else 'tropical']['Sun']*0 + (chart['asc_sidereal'] if mode == 'Vedic' else chart['asc_tropical']))}")
    lines.append("")
    lines.append(f"{mode} planetary placements:")
    data = chart["sidereal"] if mode == "Vedic" else chart["tropical"]
    for planet in PLANETS:
        lon = data[planet]
        lines.append(f"• {planet:8s} {sign_of(lon):18s} {deg_text(lon % 30)}")
    if mode == "Vedic":
        lines += ["", f"Moon Nakshatra: {chart['nakshatra']}",
                  f"Birth Mahadasha: {chart['dasha_lord']} (approx. {chart['dasha_balance']:.2f} years balance)"]
    lines += ["", "House model: equal houses from the calculated ascendant.",
              "Precision: educational low-precision model; verify critical chart work with a professional ephemeris."]
    return "\n".join(lines)

def make_label(text, size=15, color="#E9E7F5", height=None, bold=False):
    lbl = Label(text=text, font_size=sp(size), color=get_color_from_hex(color),
                halign="left", valign="middle", size_hint_y=None,
                height=dp(height or max(34, size*2.1)), bold=bold)
    lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
    return lbl

def sp(n):
    return dp(n)

class AstroSuiteApp(App):
    def build(self):
        self.title = APP_NAME
        Window.clearcolor = get_color_from_hex("#101020")
        Window.softinput_mode = "below_target"
        self.profile = self.load_profile()
        self.chart_result = None
        self.palm_observations = {}
        self.root_box = BoxLayout(orientation="vertical", padding=dp(6), spacing=dp(5))
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(52), spacing=dp(1))
        title = Label(text="✦ UNIVERSAL ASTROSUITE", font_size=sp(18), bold=True,
                      color=get_color_from_hex("#F2C879"), halign="center")
        subtitle = Label(text="ASTROLOGY  •  NUMEROLOGY  •  REFLECTION", font_size=sp(9),
                         color=get_color_from_hex("#B8B2D2"), halign="center")
        header.add_widget(title); header.add_widget(subtitle)
        self.root_box.add_widget(header)
        tabs = TabbedPanel(do_default_tab=False, tab_width=dp(100), background_color=get_color_from_hex("#24213A"))
        for name, builder in [
            ("Dashboard", self.dashboard_tab), ("Birth Chart", self.chart_tab),
            ("Numerology", self.numerology_tab), ("Palmistry", self.palm_tab),
            ("Tarot", self.tarot_tab), ("Compatibility", self.compatibility_tab),
            ("Reports", self.reports_tab), ("Safety", self.safety_tab)
        ]:
            item = TabbedPanelItem(text=name)
            item.add_widget(builder())
            tabs.add_widget(item)
        self.root_box.add_widget(tabs)
        self.root_box.add_widget(make_label("For reflection only • Not professional advice", 9, "#9A96B5", 22))
        return self.root_box

    def load_profile(self):
        defaults = {"name":"", "date":"1990-01-01", "time":"12:00", "tz":"5.5", "lat":"22.57", "lon":"88.36"}
        try:
            path = os.path.join(self.user_data_dir, DATA_FILE)
            with open(path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if not isinstance(loaded, dict):
                return defaults
            defaults.update({k: str(v) for k, v in loaded.items() if k in defaults})
            return defaults
        except (OSError, ValueError, TypeError):
            return defaults

    def save_profile(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        path = os.path.join(self.user_data_dir, DATA_FILE)
        temporary_path = path + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as f:
            json.dump(self.profile, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary_path, path)

    def read_dashboard_profile(self):
        """Read and validate the currently visible Dashboard fields."""
        fields = getattr(self, "dashboard_fields", {})
        if not fields:
            return dict(self.profile)
        candidate = {key: widget.text.strip() for key, widget in fields.items()}
        if not candidate["name"]:
            candidate["name"] = ""
        datetime.strptime(candidate["date"], "%Y-%m-%d")
        datetime.strptime(candidate["time"], "%H:%M")
        timezone = float(candidate["tz"])
        latitude = float(candidate["lat"])
        longitude = float(candidate["lon"])
        if not all(math.isfinite(v) for v in (timezone, latitude, longitude)):
            raise ValueError("Timezone and coordinates must be finite numbers.")
        if not -14.0 <= timezone <= 14.0:
            raise ValueError("Timezone offset must be between -14 and +14 hours.")
        if not -90.0 <= latitude <= 90.0:
            raise ValueError("Latitude must be between -90 and +90.")
        if not -180.0 <= longitude <= 180.0:
            raise ValueError("Longitude must be between -180 and +180.")
        return candidate

    def panel(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=dp(7), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)
        box.add_widget(scroll)
        return box, content

    def add_heading(self, parent, text):
        parent.add_widget(make_label(text, 18, "#F2C879", 42, True))

    def add_field(self, parent, label, key, hint=""):
        parent.add_widget(make_label(label, 12, "#C9C4DD", 25))
        field = TextInput(text=str(self.profile.get(key, "")), hint_text=hint,
                          multiline=False, size_hint_y=None, height=dp(46),
                          font_size=sp(16), padding=[dp(10), dp(10)],
                          background_color=get_color_from_hex("#24243B"),
                          foreground_color=get_color_from_hex("#FFFFFF"),
                          hint_text_color=get_color_from_hex("#89849F"),
                          cursor_color=get_color_from_hex("#F2C879"))
        parent.add_widget(field)
        return field

    def add_button(self, parent, text, callback):
        btn = Button(text=text, size_hint_y=None, height=dp(48), font_size=sp(14),
                     background_normal="", background_color=get_color_from_hex("#66518F"),
                     color=get_color_from_hex("#FFFFFF"), bold=True)
        btn.bind(on_release=callback)
        parent.add_widget(btn)
        return btn

    def show_text_popup(self, title, text):
        body = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        scroll = ScrollView()
        lbl = Label(text=text, size_hint_y=None, halign="left", valign="top",
                    color=get_color_from_hex("#F2F0FA"), font_size=sp(14))
        lbl.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
        lbl.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1]))
        scroll.add_widget(lbl); body.add_widget(scroll)
        close = Button(text="Close", size_hint_y=None, height=dp(44))
        body.add_widget(close)
        pop = Popup(title=title, content=body, size_hint=(0.92, 0.86))
        close.bind(on_release=pop.dismiss)
        pop.open()

    def dashboard_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Welcome to your cosmic workspace")
        c.add_widget(make_label("A unified toolkit for traditional astrology systems and symbolic self-reflection.", 14, height=60))
        self.add_heading(c, "Quick profile")
        self.dashboard_fields = {
            "name": self.add_field(c, "Full name", "name", "Enter name"),
            "date": self.add_field(c, "Birth date (YYYY-MM-DD)", "date", "1990-01-01"),
            "time": self.add_field(c, "Birth time (24-hour HH:MM)", "time", "12:00"),
            "tz": self.add_field(c, "Timezone offset from UTC (e.g. India = 5.5)", "tz", "5.5"),
            "lat": self.add_field(c, "Latitude (north positive)", "lat", "22.57"),
            "lon": self.add_field(c, "Longitude (east positive)", "lon", "88.36"),
        }

        def save(_):
            try:
                self.profile = self.read_dashboard_profile()
                self.save_profile()
                self.toast("Profile saved successfully.")
            except Exception as exc:
                self.toast(f"Please check profile fields: {exc}")

        self.add_button(c, "SAVE BIRTH PROFILE", save)
        self.add_button(c, "CALCULATE BIRTH CHART", lambda *_: self.calculate_and_show())
        return box

    def toast(self, message):
        self.show_text_popup("AstroSuite", message)

    def calculate_and_show(self):
        try:
            p = self.read_dashboard_profile()
            self.profile = p
            chart = calculate_chart(p["date"], p["time"], float(p["tz"]), float(p["lat"]), float(p["lon"]))
            self.chart_result = chart
            self.show_text_popup("Your birth chart", build_chart_text(chart, "Vedic"))
        except Exception as exc:
            self.toast(f"Could not calculate chart. Check date, time, timezone and coordinates.\n\n{exc}")

    def chart_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Birth chart & planetary positions")
        c.add_widget(make_label("Save your birth profile on Dashboard first. Enter local birth time and UTC offset.", 13, height=58))
        mode = Spinner(text="Vedic", values=("Vedic","Western"), size_hint_y=None, height=dp(44))
        c.add_widget(mode)
        self.add_button(c, "CALCULATE PLANETARY POSITIONS", lambda *_: self.chart_action(mode.text))
        self.add_button(c, "EXPLAIN PLANETARY PLACEMENTS", lambda *_: self.planet_explanations())
        c.add_widget(make_label("Vedic mode applies an approximate Lahiri ayanamsa. Western mode uses tropical longitudes.", 12, "#B8B2D2", 60))
        return box

    def chart_action(self, mode):
        try:
            p = self.read_dashboard_profile()
            self.profile = p
            chart = calculate_chart(p["date"], p["time"], float(p["tz"]), float(p["lat"]), float(p["lon"]))
            self.chart_result = chart
            self.show_text_popup(f"{mode} birth chart", build_chart_text(chart, mode))
        except Exception as exc:
            self.toast(f"Chart error: {exc}")

    def planet_explanations(self):
        text = "\n\n".join(f"{p}: {meaning}." for p, meaning in PLANET_MEANINGS.items())
        self.show_text_popup("Traditional planetary symbolism", text)

    def numerology_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Numerology studio")
        name = self.add_field(c, "Full name (Latin alphabet for this release)", "name")
        birth = self.add_field(c, "Birth date (YYYY-MM-DD)", "date")
        def calc(_):
            try:
                n = numerology_name(name.text)
                life = numerology_date(birth.text)
                txt = (f"Life Path: {life} — {NUMBER_MEANINGS.get(life,'')}\n\n"
                       f"Expression / Destiny: {n['expression']} — {NUMBER_MEANINGS.get(n['expression'],'')}\n\n"
                       f"Soul Urge: {n['soul']} — {NUMBER_MEANINGS.get(n['soul'],'')}\n\n"
                       f"Personality: {n['personality']} — {NUMBER_MEANINGS.get(n['personality'],'')}\n\n"
                       "Method: Pythagorean letter mapping; master numbers 11, 22 and 33 are retained.")
                self.show_text_popup("Numerology profile", txt)
            except Exception as exc:
                self.toast(f"Check your name and birth date: {exc}")
        self.add_button(c, "CALCULATE NUMEROLOGY", calc)
        return box

    def palm_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Palmistry guide")
        c.add_widget(make_label("Palmistry readings in this release are guided, user-entered observations. Image-based line detection is not included; a photo cannot reliably establish personality or predict events.", 13, height=100))
        choices = {}
        for key, title in [("heart","Heart line"),("head","Head line"),("life","Life line"),("fate","Fate line")]:
            c.add_widget(make_label(title, 13, "#F2C879", 26))
            choices[key] = Spinner(text="Select observation", values=("clear / deep","faint","curved","straight","broken / fragmented","not sure"), size_hint_y=None, height=dp(42))
            c.add_widget(choices[key])
        def interpret(_):
            self.palm_observations = {key: spinner.text for key, spinner in choices.items()}
            parts = []
            for key, spinner in choices.items():
                parts.append(f"{key.title()} ({spinner.text}): {PALM_LINES[key]}")
            self.show_text_popup("Traditional palmistry notes", "\n\n".join(parts) + "\n\nPalm lines are not scientifically validated indicators and do not determine lifespan. These observations will be used in the next comparative report.")
        self.add_button(c, "GENERATE PALMISTRY NOTES", interpret)
        return box

    def tarot_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Tarot reflection")
        c.add_widget(make_label("Draw a symbolic card for reflection. This is not a prediction or substitute for professional guidance.", 13, height=58))
        question = TextInput(hint_text="Optional reflection question", multiline=True, size_hint_y=None, height=dp(90),
                             background_color=get_color_from_hex("#24243B"), foreground_color=get_color_from_hex("#FFFFFF"))
        c.add_widget(question)
        def draw(_):
            card, meaning = random.choice(TAROT)
            self.show_text_popup(f"Your card: {card}", f"Theme: {meaning}.\n\nReflection prompt: What practical action could help you engage with this theme?\n\nQuestion: {question.text.strip() or 'General reflection'}")
        self.add_button(c, "DRAW ONE TAROT CARD", draw)
        def three(_):
            cards = random.sample(TAROT, 3)
            labels = ["Past / context", "Present / focus", "Possible direction"]
            text = "\n\n".join(f"{labels[i]} — {cards[i][0]}\n{cards[i][1]}." for i in range(3))
            self.show_text_popup("Three-card reflection", text)
        self.add_button(c, "THREE-CARD REFLECTION", three)
        return box

    def compatibility_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Compatibility explorer")
        a = TextInput(hint_text="Person A birth date YYYY-MM-DD", multiline=False, size_hint_y=None, height=dp(44))
        b = TextInput(hint_text="Person B birth date YYYY-MM-DD", multiline=False, size_hint_y=None, height=dp(44))
        c.add_widget(a); c.add_widget(b)
        def compare(_):
            try:
                na, nb = numerology_date(a.text), numerology_date(b.text)
                distance = min((na-nb)%9, (nb-na)%9)
                themes = ["similar rhythms and shared learning", "complementary approaches that benefit from communication",
                          "different priorities that may invite patience", "a useful opportunity to balance independence and cooperation"]
                msg = (f"Person A Life Path: {na} ({NUMBER_MEANINGS.get(na)})\n"
                       f"Person B Life Path: {nb} ({NUMBER_MEANINGS.get(nb)})\n\n"
                       f"Numerology reflection: {themes[distance % len(themes)]}.\n\n"
                       "This is a symbolic numerology comparison, not a compatibility score or relationship prediction.")
                self.show_text_popup("Compatibility reflection", msg)
            except Exception as exc:
                self.toast(f"Enter both dates as YYYY-MM-DD: {exc}")
        self.add_button(c, "COMPARE NUMEROLOGY PROFILES", compare)
        return box

    def reports_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Reports & saved profile")
        c.add_widget(make_label("Generate a comparative report across Vedic and Western chart lenses, numerology and any palmistry observations entered. It begins with strong points, weak points and problem watch-points, followed by traditional Yantra and Mantra suggestions.", 13, height=58))
        self.add_button(c, "GENERATE VEDIC BIRTH REPORT", lambda *_: self.report("Vedic"))
        self.add_button(c, "GENERATE WESTERN BIRTH REPORT", lambda *_: self.report("Western"))
        self.add_button(c, "SHOW PROFILE DATA", lambda *_: self.show_text_popup("Saved profile", json.dumps(self.profile, indent=2)))
        return box

    def safety_tab(self):
        box, c = self.panel()
        self.add_heading(c, "Privacy, security & help")
        c.add_widget(make_label(
            "LOCAL DATA: Your saved birth profile is stored inside this app's private storage. "
            "This release does not upload profile data to a server. Android app sandboxing "
            "protects this app's files from ordinary apps, but no app can guarantee that a "
            "device is free from malware.", 13, height=116))
        c.add_widget(make_label(
            "PERMISSIONS: The app does not request camera, microphone, contacts, SMS, "
            "location, phone or external-storage access. The INTERNET permission is retained "
            "for the planned online service, but online login/sync is not active in this build.",
            13, height=104))
        c.add_widget(make_label(
            "SAFE INSTALLATION: Install only the APK produced by this project's GitHub Actions. "
            "Keep Google Play Protect enabled, review Android's installer warning, and do not "
            "install modified APKs from unknown websites. This app is not an antivirus and "
            "does not scan or remove malware.", 13, height=112))
        self.add_button(c, "DELETE SAVED BIRTH PROFILE", self.confirm_delete_profile)
        c.add_widget(make_label("App version: 1.0.4 comparative-remedy build • Android 12+ target profile", 11, "#B8B2D2", 32))
        return box

    def confirm_delete_profile(self, _=None):
        body = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        body.add_widget(make_label("This permanently deletes the saved birth profile from this app on this device. Continue?", 14, height=76))
        actions = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        cancel = Button(text="CANCEL")
        delete = Button(text="DELETE", background_normal="", background_color=get_color_from_hex("#9A3548"))
        actions.add_widget(cancel)
        actions.add_widget(delete)
        body.add_widget(actions)
        popup = Popup(title="Delete local profile?", content=body, size_hint=(0.9, 0.42), auto_dismiss=False)
        cancel.bind(on_release=popup.dismiss)
        def do_delete(_):
            defaults = {"name":"", "date":"1990-01-01", "time":"12:00", "tz":"5.5", "lat":"22.57", "lon":"88.36"}
            self.profile = defaults
            try:
                path = os.path.join(self.user_data_dir, DATA_FILE)
                if os.path.exists(path):
                    os.remove(path)
                temporary_path = path + ".tmp"
                if os.path.exists(temporary_path):
                    os.remove(temporary_path)
            except OSError as exc:
                self.toast(f"Could not delete profile file: {exc}")
                popup.dismiss()
                return
            for key, widget in getattr(self, "dashboard_fields", {}).items():
                widget.text = defaults[key]
            popup.dismiss()
            self.toast("Saved birth profile deleted from this app.")
        delete.bind(on_release=do_delete)
        popup.open()

    def on_pause(self):
        # Keep the app's current UI state when Android temporarily backgrounds it.
        return True

    def report(self, mode):
        try:
            p = self.read_dashboard_profile()
            self.profile = p
            chart = calculate_chart(p["date"], p["time"], float(p["tz"]), float(p["lat"]), float(p["lon"]))
            self.chart_result = chart
            findings = build_comparative_findings(chart, p, getattr(self, "palm_observations", {}))
            name = p.get("name") or "Birth profile"
            report_parts = [
                f"{APP_NAME} — COMPARATIVE ANALYSIS REPORT",
                f"{name}",
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "",
                "1. STRONG POINTS",
                *[f"• {item}" for item in findings["strong"]],
                "",
                "2. WEAK POINTS / AREAS FOR GROWTH",
                *[f"• {item}" for item in findings["weak"]],
                "",
                "3. PROBLEMS / POTENTIAL WATCH-POINTS",
                *[f"• {item}" for item in findings["problems"]],
                "",
                "4. COMPARATIVE BASIS",
                f"Vedic sign-element count: {findings['vedic_counts']}",
                f"Western sign-element count: {findings['western_counts']}",
                f"Numerology Life Path: {findings['life_path']}",
                "Palmistry inputs: " + (
                    ", ".join(f"{k}={v}" for k, v in self.palm_observations.items())
                    if getattr(self, "palm_observations", {}) else "No palm observations entered"
                ),
                "",
                "5. TRADITIONAL YANTRA & MANTRA REMEDY SUGGESTIONS",
                *[f"• {item}" for item in findings["remedies"]],
                "",
                "6. CHART DETAILS",
                build_chart_text(chart, mode),
                "",
                "7. INTERPRETATION & SAFETY NOTE",
                "This is a symbolic comparison of simplified Vedic/Western astrology, Latin-letter "
                "numerology and optional user-entered palmistry observations. The planetary engine "
                "is low precision; chart placements should be independently verified. Astrology, "
                "numerology and palmistry are not scientifically validated diagnostic or predictive "
                "methods. Yantra and Mantra suggestions are traditional devotional practices only; "
                "they cannot guarantee outcomes and must not replace qualified medical, legal, "
                "financial or mental-health support. Do not spend beyond your means or undertake "
                "harmful, coercive or unsafe rituals."
            ]
            self.show_text_popup(f"{mode} comparative report", "\n".join(report_parts))
        except Exception as exc:
            self.toast(f"Report error: {exc}")

if __name__ == "__main__":
    AstroSuiteApp().run()
