"""4A - shared astronomical base + genuine two-engine cross-validation."""
import math, os, sys
from datetime import datetime, timedelta, timezone
import swisseph as swe
from skyfield.api import load, load_file
from skyfield import framelib
import common as C

_ts = load.timescale()
_eph = load_file(os.path.join(C.ROOT, "ephe", "de421.bsp"))
_earth = _eph["earth"]

# Swiss id -> (label, skyfield target, is_traditional)
BODIES = [
    ("Sun", swe.SUN, "sun", True),
    ("Moon", swe.MOON, "moon", True),
    ("Mercury", swe.MERCURY, "mercury barycenter", True),
    ("Venus", swe.VENUS, "venus barycenter", True),
    ("Mars", swe.MARS, "mars barycenter", True),
    ("Jupiter", swe.JUPITER, "jupiter barycenter", True),
    ("Saturn", swe.SATURN, "saturn barycenter", True),
    ("Uranus", swe.URANUS, "uranus barycenter", False),
    ("Neptune", swe.NEPTUNE, "neptune barycenter", False),
    ("Pluto", swe.PLUTO, "pluto barycenter", False),
]


def _sf_lon(target, dt_utc):
    t = _ts.from_datetime(dt_utc)
    ap = _earth.at(t).observe(_eph[target]).apparent()
    lat, lon, dist = ap.frame_latlon(framelib.ecliptic_frame)
    return lon.degrees, lat.degrees, dist.au, t


def obliquity_true(jd_ut):
    return swe.calc_ut(jd_ut, swe.ECL_NUT, swe.FLG_SWIEPH)[0][0]


def independent_angles(dt_utc, lat_deg, lon_deg, jd_ut):
    """Asc/MC recomputed from Skyfield GAST + SE true obliquity by closed formula.

    This validates the spherical-trig angle derivation and the sidereal-time
    input independently of Swiss Ephemeris' swe_houses() implementation.
    It is NOT an independent Earth-rotation model; disclosed as such.
    """
    t = _ts.from_datetime(dt_utc)
    gast_hours = t.gast                      # Greenwich apparent sidereal time
    lst = (gast_hours * 15.0 + lon_deg) % 360.0
    eps = math.radians(obliquity_true(jd_ut))
    ramc = math.radians(lst)
    phi = math.radians(lat_deg)
    mc = math.degrees(math.atan2(math.sin(ramc), math.cos(ramc) * math.cos(eps))) % 360.0
    asc = math.degrees(math.atan2(
        math.cos(ramc),
        -(math.sin(ramc) * math.cos(eps) + math.tan(phi) * math.sin(eps))
    )) % 360.0
    return asc, mc, lst


def compute(instant, sid_mode=swe.SIDM_LAHIRI):
    jd = instant["jd_ut"]
    dt = datetime.fromisoformat(instant["utc_iso"])
    lat, lon, alt = instant["lat"], instant["lon"], instant["alt"]
    swe.set_sid_mode(sid_mode, 0, 0)
    ayan = swe.get_ayanamsa_ut(jd)

    out = {"jd_ut": jd, "utc_iso": instant["utc_iso"], "local_iso": instant["local_iso"],
           "ayanamsha_deg": ayan, "obliquity_true_deg": obliquity_true(jd), "bodies": {}}

    for name, se_id, sf_t, trad in BODIES:
        xt, _ = swe.calc_ut(jd, se_id, C.MOD_TROP)
        xs, _ = swe.calc_ut(jd, se_id, C.MOD_SID)
        sf_lon, sf_lat, sf_dist, _t = _sf_lon(sf_t, dt)
        out["bodies"][name] = {
            "tropical_lon": xt[0], "ecl_lat": xt[1], "dist_au": xt[2],
            "lon_speed": xt[3], "retrograde": xt[3] < 0,
            "sidereal_lon": xs[0],
            "validator_tropical_lon": sf_lon, "validator_ecl_lat": sf_lat,
            "validator_diff_deg": C.sep_deg(xt[0], sf_lon),
            "traditional": trad,
        }

    for label, node_id in (("Rahu_true", swe.TRUE_NODE), ("Rahu_mean", swe.MEAN_NODE)):
        xt, _ = swe.calc_ut(jd, node_id, C.MOD_TROP)
        xs, _ = swe.calc_ut(jd, node_id, C.MOD_SID)
        out["bodies"][label] = {"tropical_lon": xt[0], "sidereal_lon": xs[0],
                                "lon_speed": xt[3], "retrograde": xt[3] < 0,
                                "validator_tropical_lon": None, "validator_diff_deg": None,
                                "traditional": False, "ecl_lat": 0.0}
        k = label.replace("Rahu", "Ketu")
        out["bodies"][k] = {"tropical_lon": C.norm360(xt[0] + 180), "sidereal_lon": C.norm360(xs[0] + 180),
                            "lon_speed": xt[3], "retrograde": xt[3] < 0,
                            "validator_tropical_lon": None, "validator_diff_deg": None,
                            "traditional": False, "ecl_lat": 0.0}

    # ---- angles: whole sign uses Asc; also store equal & Placidus cusps for disclosure
    cusps_w, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SWIEPH)
    cusps_p, ascmc_p = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SWIEPH)
    asc_i, mc_i, lst = independent_angles(dt, lat, lon, jd)
    out["angles"] = {
        "asc_tropical": ascmc[0], "mc_tropical": ascmc[1],
        "asc_sidereal": C.norm360(ascmc[0] - ayan), "mc_sidereal": C.norm360(ascmc[1] - ayan),
        "validator_asc": asc_i, "validator_mc": mc_i,
        "validator_asc_diff_deg": C.sep_deg(ascmc[0], asc_i),
        "validator_mc_diff_deg": C.sep_deg(ascmc[1], mc_i),
        "lst_deg": lst,
        "placidus_cusps_tropical": list(cusps_p),
        "vertex": ascmc[3], "equatorial_asc": ascmc[4],
    }

    # ---- sunrise / sunset for the civil day, and the preceding sunrise
    geo = (lon, lat, alt)
    # sunrise strictly preceding birth (vedic day / bazi day cross-checks)
    rc, tt = swe.rise_trans(jd - 1.2, swe.SUN, swe.CALC_RISE, geo, 0.0, 0.0, swe.FLG_SWIEPH)
    sr_prev = tt[0]
    while True:
        rc, tt2 = swe.rise_trans(sr_prev + 0.01, swe.SUN, swe.CALC_RISE, geo, 0.0, 0.0, swe.FLG_SWIEPH)
        if tt2[0] > jd:
            sr_next = tt2[0]; break
        sr_prev = tt2[0]
    rc, tt = swe.rise_trans(sr_prev, swe.SUN, swe.CALC_SET, geo, 0.0, 0.0, swe.FLG_SWIEPH)
    ss_after_sr = tt[0]
    out["sun_events"] = {
        "sunrise_prev_jd": sr_prev, "sunrise_prev_utc": C.utc_from_jd(sr_prev).isoformat(),
        "sunset_after_jd": ss_after_sr, "sunset_after_utc": C.utc_from_jd(ss_after_sr).isoformat(),
        "sunrise_next_jd": sr_next, "sunrise_next_utc": C.utc_from_jd(sr_next).isoformat(),
        "is_day_birth": sr_prev <= jd < ss_after_sr,
        "hours_from_sunrise": (jd - sr_prev) * 24,
        "hours_to_sunset": (ss_after_sr - jd) * 24,
    }

    # ---- solar time
    # PRIMARY: hour-angle definition. LAT = GAST + longitude - RA(true Sun) + 12h.
    # This is the definition itself, computed from Skyfield GAST + SE apparent RA;
    # swe_time_equ is used only as a cross-check.
    t_sf = _ts.from_datetime(dt)
    gast_deg = (t_sf.gast * 15.0) % 360.0
    sun_eq = swe.calc_ut(jd, swe.SUN, swe.FLG_SWIEPH | swe.FLG_EQUATORIAL)[0]
    ra_sun_deg = sun_eq[0]
    ha_deg = (gast_deg + lon - ra_sun_deg) % 360.0
    lat_hours = (ha_deg / 15.0 + 12.0) % 24.0
    lmt = C.local_mean_time(dt, lon)
    day0 = lmt.replace(hour=0, minute=0, second=0, microsecond=0)
    lat_true = day0 + timedelta(hours=lat_hours)
    if (lat_true - lmt).total_seconds() > 43200:
        lat_true -= timedelta(days=1)
    elif (lat_true - lmt).total_seconds() < -43200:
        lat_true += timedelta(days=1)
    eot = (lat_true - lmt).total_seconds()
    eot_crosscheck = C.equation_of_time_seconds(jd)
    out["solar_time"] = {
        "equation_of_time_seconds": eot,
        "equation_of_time_seconds_swe_time_equ": eot_crosscheck,
        "equation_of_time_crosscheck_diff_seconds": abs(abs(eot) - abs(eot_crosscheck)),
        "sun_apparent_ra_deg": ra_sun_deg,
        "gast_deg": gast_deg,
        "local_mean_time": lmt.replace(tzinfo=None).isoformat(),
        "local_apparent_time": lat_true.replace(tzinfo=None).isoformat(),
        "civil_minus_lmt_minutes": (datetime.fromisoformat(instant["local_iso"]).replace(tzinfo=None)
                                    - lmt.replace(tzinfo=None)).total_seconds() / 60,
        "civil_minus_lat_minutes": (datetime.fromisoformat(instant["local_iso"]).replace(tzinfo=None)
                                    - lat_true.replace(tzinfo=None)).total_seconds() / 60,
    }
    return out


def solar_term_crossing(target_lon, jd_guess):
    """Exact UT of Sun apparent tropical longitude crossing target_lon (bisection+Newton)."""
    def f(jd):
        l = swe.calc_ut(jd, swe.SUN, C.MOD_TROP)[0][0]
        d = (l - target_lon + 180) % 360 - 180
        return d
    jd = jd_guess
    for _ in range(60):
        d = f(jd)
        sp = swe.calc_ut(jd, swe.SUN, C.MOD_TROP)[0][3]
        step = -d / sp
        jd += step
        if abs(step) < 1e-9:
            break
    return jd


def validate_solar_term(jd, target_lon):
    """Independent check of a solar-term instant using Skyfield/DE421 root-finding."""
    def g(dt):
        lon, _, _, _ = _sf_lon("sun", dt)
        return (lon - target_lon + 180) % 360 - 180
    dt = C.utc_from_jd(jd)
    for _ in range(40):
        d = g(dt)
        # solar apparent motion ~0.9856 deg/day
        step_days = -d / 0.9856
        dt = dt + timedelta(days=step_days)
        if abs(step_days) < 1e-9:
            break
    return C.jd_from_utc(dt)
