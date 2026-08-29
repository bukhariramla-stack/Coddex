"""4D - Western / Hellenistic primary track (tropical, whole-sign, 7 planets, sect)."""
import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import swisseph as swe
import common as C

S = C.SIGNS_TROP
TRAD = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
MODERN = ["Uranus", "Neptune", "Pluto"]
DOMICILE = {0: "Mars", 1: "Venus", 2: "Mercury", 3: "Moon", 4: "Sun", 5: "Mercury",
            6: "Venus", 7: "Mars", 8: "Jupiter", 9: "Saturn", 10: "Saturn", 11: "Jupiter"}
EXALT = {"Sun": (0, 19), "Moon": (1, 3), "Mercury": (5, 15), "Venus": (11, 27),
         "Mars": (9, 28), "Jupiter": (3, 15), "Saturn": (6, 21)}
TRIPLICITY = {  # Dorothean: (day, night, participating)
    "fire": ("Sun", "Jupiter", "Saturn"), "earth": ("Venus", "Moon", "Mars"),
    "air": ("Saturn", "Mercury", "Jupiter"), "water": ("Venus", "Mars", "Moon")}
ELEM = ["fire", "earth", "air", "water"] * 3
# Egyptian bounds: sign -> [(ruler, upper_degree), ...]
BOUNDS = {
    0: [("Jupiter",6),("Venus",12),("Mercury",20),("Mars",25),("Saturn",30)],
    1: [("Venus",8),("Mercury",14),("Jupiter",22),("Saturn",27),("Mars",30)],
    2: [("Mercury",6),("Jupiter",12),("Venus",17),("Mars",24),("Saturn",30)],
    3: [("Mars",7),("Venus",13),("Mercury",19),("Jupiter",26),("Saturn",30)],
    4: [("Jupiter",6),("Venus",11),("Saturn",18),("Mercury",24),("Mars",30)],
    5: [("Mercury",7),("Venus",17),("Jupiter",21),("Mars",28),("Saturn",30)],
    6: [("Saturn",6),("Mercury",14),("Jupiter",21),("Venus",28),("Mars",30)],
    7: [("Mars",7),("Venus",11),("Mercury",19),("Jupiter",24),("Saturn",30)],
    8: [("Jupiter",12),("Venus",17),("Mercury",21),("Saturn",26),("Mars",30)],
    9: [("Mercury",7),("Jupiter",14),("Venus",22),("Saturn",26),("Mars",30)],
    10:[("Mercury",7),("Venus",13),("Jupiter",20),("Mars",25),("Saturn",30)],
    11:[("Venus",12),("Jupiter",16),("Mercury",19),("Mars",28),("Saturn",30)]}
CHALDEAN = ["Mars", "Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter"]
ASPECTS = {"conjunction": 0, "sextile": 60, "square": 90, "trine": 120, "opposition": 180}
ASPECT_ORB = 8.0  # declared maximum orb for the degree-based aspect list
SECT_LUM = {"day": "Sun", "night": "Moon"}
DIURNAL = {"Sun": True, "Jupiter": True, "Saturn": True, "Moon": False, "Venus": False, "Mars": False}


def face_of(sign_i, deg):
    return CHALDEAN[(sign_i * 3 + int(deg // 10)) % 7]


def bound_of(sign_i, deg):
    for r, up in BOUNDS[sign_i]:
        if deg < up:
            return r, up
    return BOUNDS[sign_i][-1]


def compute(base, instant, inp):
    B = base["bodies"]
    asc = base["angles"]["asc_tropical"]; mc = base["angles"]["mc_tropical"]
    asc_s = int(asc // 30)
    is_day = base["sun_events"]["is_day_birth"]
    sect = "day" if is_day else "night"

    out = {"sect": sect,
           "sect_basis": {
               "sunrise_utc": base["sun_events"]["sunrise_prev_utc"],
               "sunset_utc": base["sun_events"]["sunset_after_utc"],
               "hours_from_sunrise": base["sun_events"]["hours_from_sunrise"],
               "hours_to_sunset": base["sun_events"]["hours_to_sunset"],
               "method": "actual horizon (Swiss Ephemeris rise/set, standard refraction, upper limb)"},
           "angles": {"Ascendant": asc, "MC": mc,
                      "asc_sign": S[asc_s], "asc_deg_in_sign": asc - 30 * asc_s,
                      "asc_deg_to_next_sign": 30 - (asc - 30 * asc_s),
                      "mc_sign": S[int(mc // 30)], "mc_deg_in_sign": mc - 30 * int(mc // 30)},
           "planets": {}, "modern_track": {}, "not_computed": {}}

    def rec_for(name, trad=True):
        b = B[name]; lon = b["tropical_lon"]; si = int(lon // 30); deg = lon - 30 * si
        house = ((si - asc_s) % 12) + 1
        r = {"lon": lon, "sign": S[si], "sign_index": si, "deg_in_sign": deg,
             "deg_to_next_sign": 30 - deg, "ecl_lat": b.get("ecl_lat"),
             "house_whole_sign": house, "angular": house in (1, 4, 7, 10),
             "succedent": house in (2, 5, 8, 11), "cadent": house in (3, 6, 9, 12),
             "speed": b["lon_speed"], "retrograde": bool(b["retrograde"]),
             "validator_diff_deg": b.get("validator_diff_deg")}
        if not trad:
            return r
        dg = {"domicile": DOMICILE[si] == name,
              "exaltation": EXALT[name][0] == si,
              "exaltation_exact_deg": EXALT[name][1] if EXALT[name][0] == si else None,
              "detriment": DOMICILE[(si + 6) % 12] == name,
              "fall": EXALT[name][0] == (si + 6) % 12,
              "triplicity_rulers": TRIPLICITY[ELEM[si]],
              "triplicity_participates": name in TRIPLICITY[ELEM[si]],
              "triplicity_role": ("day-ruler" if TRIPLICITY[ELEM[si]][0] == name else
                                  "night-ruler" if TRIPLICITY[ELEM[si]][1] == name else
                                  "participating" if TRIPLICITY[ELEM[si]][2] == name else None),
              "triplicity_in_sect": (TRIPLICITY[ELEM[si]][0] == name and sect == "day") or
                                    (TRIPLICITY[ELEM[si]][1] == name and sect == "night"),
              "bound_ruler": bound_of(si, deg)[0], "bound_upper_deg": bound_of(si, deg)[1],
              "in_own_bound": bound_of(si, deg)[0] == name,
              "face_ruler": face_of(si, deg), "in_own_face": face_of(si, deg) == name,
              "domicile_lord": DOMICILE[si]}
        r["dignity"] = dg
        if name != "Sun":
            sep = C.sep_deg(lon, B["Sun"]["tropical_lon"])
            r["sun_separation_deg"] = sep
            r["cazimi"] = sep <= 17.0 / 60
            r["combust"] = (17.0 / 60) < sep <= 8.0
            r["under_beams"] = 8.0 < sep <= 15.0
            r["visibility_orbs_declared"] = "cazimi <=0°17', combust <=8°, under the beams <=15°"
        # sect status
        if name == "Mercury":
            delta = (lon - B["Sun"]["tropical_lon"]) % 360.0
            oriental = delta > 180.0   # rises before the Sun
            r["mercury_phase"] = "oriental (matutine)" if oriental else "occidental (vespertine)"
            r["of_the_sect_in_favour"] = (oriental == (sect == "day"))
            r["sect_rule"] = ("Mercury takes the sect of its solar phase: oriental -> diurnal, "
                              "occidental -> nocturnal.")
        elif name in DIURNAL:
            r["of_the_sect_in_favour"] = (DIURNAL[name] == (sect == "day"))
            r["sect_rule"] = ("diurnal sect: Sun, Jupiter, Saturn; nocturnal sect: Moon, Venus, Mars")
        return r

    for p in TRAD:
        out["planets"][p] = rec_for(p)
    for p in MODERN:
        out["modern_track"][p] = rec_for(p, trad=False)
    for p in ("Rahu_true",):
        r = rec_for(p, trad=False)
        out["modern_track"]["North Node (true)"] = r
        out["modern_track"]["South Node (true)"] = rec_for("Ketu_true", trad=False)

    # ---- houses, rulers, dispositors
    out["houses"] = {}
    for h in range(1, 13):
        si = (asc_s + h - 1) % 12
        out["houses"][h] = {
            "sign": S[si], "ruler": DOMICILE[si],
            "occupants": [p for p in TRAD if out["planets"][p]["house_whole_sign"] == h],
            "modern_occupants": [p for p, r in out["modern_track"].items() if r["house_whole_sign"] == h],
        }
    for h in range(1, 13):
        rl = out["houses"][h]["ruler"]
        out["houses"][h]["ruler_in_house"] = out["planets"][rl]["house_whole_sign"]
        out["houses"][h]["ruler_sign"] = out["planets"][rl]["sign"]
        out["houses"][h]["ruler_dignity_state"] = _dig_label(out["planets"][rl])

    # dispositor chains
    chains = {}
    for p in TRAD:
        seen, cur, path = set(), p, [p]
        while True:
            nxt = out["planets"][cur]["dignity"]["domicile_lord"]
            if nxt == cur:
                chains[p] = {"path": path, "terminus": cur, "type": "final dispositor (in domicile)"}
                break
            if nxt in seen:
                chains[p] = {"path": path + [nxt], "terminus": nxt, "type": "mutual/looped dispositor cycle"}
                break
            seen.add(cur); path.append(nxt); cur = nxt
    out["dispositor_chains"] = chains

    # ---- aspects (traditional planets + angles)
    pts = {p: out["planets"][p]["lon"] for p in TRAD}
    pts["Ascendant"] = asc; pts["MC"] = mc
    spd = {p: out["planets"][p]["speed"] for p in TRAD}
    asp = []
    names = list(pts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            d = C.sep_deg(pts[a], pts[b])
            for an, ang in ASPECTS.items():
                orb = abs(d - ang)
                if orb <= ASPECT_ORB:
                    sa, sb = int(pts[a] // 30), int(pts[b] // 30)
                    ws = (sb - sa) % 12 in {0: [0], 60: [2, 10], 90: [3, 9], 120: [4, 8], 180: [6]}[ang]
                    applying = None
                    if a in spd and b in spd:
                        va, vb = spd[a], spd[b]
                        f = lambda t: C.sep_deg(pts[a] + va * t, pts[b] + vb * t) - ang
                        applying = abs(f(0.01)) < abs(f(0.0))
                    elif a in spd or b in spd:
                        m = a if a in spd else b
                        o = b if a in spd else a
                        f = lambda t: C.sep_deg(pts[m] + spd[m] * t, pts[o]) - ang
                        applying = abs(f(0.01)) < abs(f(0.0))
                    asp.append({"a": a, "b": b, "aspect": an, "exact_angle": ang,
                                "separation_deg": d, "orb_deg": orb,
                                "applying": applying,
                                "whole_sign_aspect_also": ws,
                                "orb_convention": f"degree-based, single max orb {ASPECT_ORB}° for all "
                                                  f"Ptolemaic aspects; whole-sign flag reported separately"})
    asp.sort(key=lambda x: x["orb_deg"])
    out["aspects"] = asp
    # whole-sign-only aspect grid (the Hellenistic primary form)
    ws_grid = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            sa, sb = int(pts[a] // 30), int(pts[b] // 30)
            d = (sb - sa) % 12
            lbl = {0: "co-present (same sign)", 2: "sextile", 10: "sextile", 3: "square", 9: "square",
                   4: "trine", 8: "trine", 6: "opposition"}.get(d)
            if lbl:
                ws_grid.append({"a": a, "b": b, "whole_sign_relation": lbl, "sign_distance": d})
    out["whole_sign_aspects"] = ws_grid

    # ---- Lots
    moon, sun = B["Moon"]["tropical_lon"], B["Sun"]["tropical_lon"]
    fort = C.norm360(asc + moon - sun) if is_day else C.norm360(asc + sun - moon)
    spir = C.norm360(asc + sun - moon) if is_day else C.norm360(asc + moon - sun)
    for nm, v in (("Lot of Fortune", fort), ("Lot of Spirit", spir)):
        si = int(v // 30)
        out.setdefault("lots", {})[nm] = {
            "lon": v, "sign": S[si], "deg_in_sign": v - 30 * si,
            "house_whole_sign": ((si - asc_s) % 12) + 1, "ruler": DOMICILE[si],
            "ruler_house": out["planets"][DOMICILE[si]]["house_whole_sign"],
            "formula": ("day: Asc + Moon - Sun" if (nm == "Lot of Fortune") == is_day
                        else "day: Asc + Sun - Moon") + f" | sect applied: {sect}"}

    out["not_computed"] = {
        "Zodiacal Releasing": "NOT COMPUTED - materially convention-dependent (year length, "
                              "loosing-of-the-bond handling, L2 restart rules) and no second implementation "
                              "was available here to validate against. Reporting an unvalidated ZR timeline "
                              "would be exactly the kind of false precision this method forbids.",
        "Primary directions": "NOT COMPUTED - key/latitude conventions differ materially between schools.",
        "Placidus house track": "cusps stored raw in the astronomical base for disclosure only; NOT used, "
                                "and not permitted to add votes to the whole-sign Hellenistic cluster.",
        "Modern outer planets / psychological astrology": "held in a separate optional track; contributes no votes.",
    }
    return out


def _dig_label(r):
    d = r["dignity"]
    for k in ("domicile", "exaltation", "detriment", "fall"):
        if d[k]:
            return k
    if d["triplicity_in_sect"]:
        return "triplicity (in sect)"
    if d["in_own_bound"]:
        return "own bound"
    if d["in_own_face"]:
        return "own face"
    return "peregrine (no major dignity in its own place)"


def profection(inp, base, west, as_of_iso):
    birth = datetime.fromisoformat(inp["normalized"]["civil_datetime_local"])
    now = datetime.fromisoformat(as_of_iso)
    age = now.year - birth.year - ((now.month, now.day) < (birth.month, birth.day))
    h = (age % 12) + 1
    hs = west["houses"][h]
    lord = hs["ruler"]
    yr_start = birth.replace(year=birth.year + age)
    yr_end = birth.replace(year=birth.year + age + 1)
    return {"as_of": as_of_iso, "age_completed_years": age, "profected_house": h,
            "profected_sign": hs["sign"], "lord_of_the_year": lord,
            "lord_natal_sign": west["planets"][lord]["sign"],
            "lord_natal_house": west["planets"][lord]["house_whole_sign"],
            "lord_natal_dignity": _dig_label(west["planets"][lord]),
            "lord_retrograde": west["planets"][lord]["retrograde"],
            "year_start": yr_start.isoformat(), "year_end": yr_end.isoformat(),
            "convention": "annual profection, 1 sign per completed year from the natal Ascendant sign, "
                          "whole-sign; year runs birthday to birthday in local civil time of birth"}


def solar_return(inp, base, year, lat, lon, alt, tzname, label):
    """Exact instant the Sun returns to its natal apparent tropical longitude."""
    natal = base["bodies"]["Sun"]["tropical_lon"]
    b = datetime.fromisoformat(inp["normalized"]["civil_datetime_local"])
    guess = C.jd_from_utc(datetime(year, b.month, b.day, 12, tzinfo=timezone.utc))
    jd = guess
    for _ in range(80):
        l = swe.calc_ut(jd, swe.SUN, C.MOD_TROP)[0]
        d = (l[0] - natal + 180) % 360 - 180
        step = -d / l[3]
        jd += step
        if abs(step) < 1e-10:
            break
    dt = C.utc_from_jd(jd)
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SWIEPH)
    asc_s = int(ascmc[0] // 30)
    pl = {}
    for p in TRAD:
        se_id = {"Sun": swe.SUN, "Moon": swe.MOON, "Mercury": swe.MERCURY, "Venus": swe.VENUS,
                 "Mars": swe.MARS, "Jupiter": swe.JUPITER, "Saturn": swe.SATURN}[p]
        x = swe.calc_ut(jd, se_id, C.MOD_TROP)[0]
        si = int(x[0] // 30)
        pl[p] = {"lon": x[0], "sign": S[si], "house_whole_sign": ((si - asc_s) % 12) + 1,
                 "retrograde": x[3] < 0}
    return {"label": label, "location": {"lat": lat, "lon": lon, "tz": tzname},
            "return_utc": dt.isoformat(),
            "return_local": dt.astimezone(ZoneInfo(tzname)).isoformat(),
            "sun_lon_check_deg": swe.calc_ut(jd, swe.SUN, C.MOD_TROP)[0][0],
            "natal_sun_lon": natal,
            "residual_deg": C.sep_deg(swe.calc_ut(jd, swe.SUN, C.MOD_TROP)[0][0], natal),
            "asc": ascmc[0], "asc_sign": S[asc_s], "mc": ascmc[1],
            "planets": pl}
