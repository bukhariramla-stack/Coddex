"""Shared time / location normalisation and Swiss Ephemeris bootstrap.

Facts only. No interpretation.
"""
import json, os, math, hashlib, platform, subprocess, sys
from datetime import datetime, timedelta, timezone, date
from zoneinfo import ZoneInfo

import swisseph as swe

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPHE = os.path.join(ROOT, "ephe")
OUT = os.path.join(ROOT, "out")
swe.set_ephe_path(EPHE)

# ---------------------------------------------------------------- conventions
CONV = {
    "zodiac_jyotisha": "sidereal",
    "ayanamsha": "Lahiri (SE_SIDM_LAHIRI)",
    "houses_jyotisha": "whole-sign (Parasari primary track)",
    "nodes_jyotisha": "TRUE node (swe.TRUE_NODE) primary; MEAN node retained as alternative",
    "zodiac_western": "tropical",
    "houses_western": "whole-sign (Hellenistic primary track)",
    "western_bodies": "seven traditional planets for the Hellenistic score; moderns in a separate optional track",
    "dignity_table": "Dorothean triplicities; Egyptian bounds/terms; Chaldean decan faces",
    "ephemeris_primary": "Swiss Ephemeris (SEFLG_SWIEPH) with sepl_18/semo_18/seas_18",
    "ephemeris_validator": "JPL DE421 via Skyfield (independent code path and independent kernel)",
    "positions": "geocentric apparent, true equinox of date, light-time + aberration + light-deflection as applied by each engine",
    "bazi_day_boundary": "PRIMARY: 23:00 local rolls to the next day (traditional zi-shi rule). ALTERNATIVE: 00:00 civil-midnight rule retained.",
    "bazi_time_basis": "PRIMARY: local apparent solar time (true solar time). ALTERNATIVE: civil clock time retained.",
    "bazi_month_boundary": "astronomical sectional solar term (jieqi), Sun apparent tropical longitude crossings at 15-deg multiples offset by 45 deg",
    "maya_correlation": "GMT 584283 (Goodman-Martinez-Thompson)",
    "tibetan": "element-animal sexagenary year only, gated on Losar boundary check",
}

MOD_TROP = swe.FLG_SWIEPH | swe.FLG_SPEED
MOD_SID = swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL


def load_input(path=None):
    with open(path or os.path.join(ROOT, "BIRTH_INPUT.json")) as f:
        return json.load(f)


def jd_from_utc(dt_utc):
    """Julian Day (UT) from a timezone-aware UTC datetime."""
    frac = dt_utc.hour + dt_utc.minute / 60 + (dt_utc.second + dt_utc.microsecond / 1e6) / 3600
    return swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, frac, swe.GREG_CAL)


def utc_from_jd(jd):
    y, m, d, h = swe.revjul(jd, swe.GREG_CAL)
    sec = round(h * 3600, 3)
    return datetime(y, m, d, tzinfo=timezone.utc) + timedelta(seconds=sec)


def norm360(x):
    return x % 360.0


def sep_deg(a, b):
    """Smallest absolute angular separation in degrees."""
    d = abs(norm360(a) - norm360(b)) % 360.0
    return min(d, 360.0 - d)


SIGNS_TROP = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo",
              "Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
SIGNS_SID = ["Mesha","Vrishabha","Mithuna","Karka","Simha","Kanya",
             "Tula","Vrischika","Dhanu","Makara","Kumbha","Meena"]


def sign_of(lon, sidereal=False):
    i = int(norm360(lon) // 30)
    return i, (SIGNS_SID if sidereal else SIGNS_TROP)[i], norm360(lon) - 30 * i


def dms(x):
    x = abs(x)
    d = int(x); m = int((x - d) * 60); s = (x - d - m / 60) * 3600
    return f"{d}°{m:02d}'{s:04.1f}\""


# ---------------------------------------------------------------- solar time
def equation_of_time_seconds(jd_ut):
    """True solar time minus mean solar time, in seconds, from SE."""
    # swe.time_equ returns (retval, E) with E in days = mean - apparent? SE doc:
    # "returns the difference between local apparent and local mean time in days"
    e = swe.time_equ(jd_ut)
    if isinstance(e, (tuple, list)):
        e = e[1]
    return float(e) * 86400.0


def local_mean_time(dt_utc, lon_deg):
    return dt_utc + timedelta(seconds=lon_deg * 240.0)


def local_apparent_time(dt_utc, lon_deg, jd_ut):
    return local_mean_time(dt_utc, lon_deg) + timedelta(seconds=equation_of_time_seconds(jd_ut))


def rise_set(jd_ut, lat, lon, alt, which):
    flag = swe.CALC_RISE if which == "rise" else swe.CALC_SET
    flag |= swe.BIT_DISC_CENTER * 0  # standard: upper limb + refraction (classical civil convention)
    rc, t = swe.rise_trans(jd_ut - 1.0, swe.SUN, (lon, lat, alt), 0, 0, flag)
    return t[0]


def build_instant(inp, offset_seconds=0):
    n = inp["normalized"]; loc = inp["location"]
    base = datetime.fromisoformat(n["civil_datetime_local"]) + timedelta(seconds=offset_seconds)
    tz = ZoneInfo(n["iana_timezone"])
    # re-resolve the offset from tzdata at the shifted instant (guards DST edges)
    local = base.astimezone(tz)
    utc = local.astimezone(timezone.utc)
    jd = jd_from_utc(utc)
    return {
        "offset_seconds": offset_seconds,
        "local_iso": local.isoformat(),
        "utc_iso": utc.isoformat(),
        "jd_ut": jd,
        "lat": loc["latitude_deg"], "lon": loc["longitude_deg"], "alt": loc["elevation_m"],
        "tz_offset_seconds": int(local.utcoffset().total_seconds()),
        "dst_seconds": int((local.dst() or timedelta(0)).total_seconds()),
    }


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 16), b""):
            h.update(c)
    return h.hexdigest()


def write_json(name, obj):
    p = os.path.join(OUT, name)
    os.makedirs(OUT, exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=str)
    return p
