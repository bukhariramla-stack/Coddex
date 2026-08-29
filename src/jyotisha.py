"""4B - Jyotisha (Parasari primary track). Facts only."""
import math
from datetime import datetime, timedelta, timezone
import swisseph as swe
import common as C

SIGNS = C.SIGNS_SID
GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

NAKSHATRAS = [
    ("Ashwini", "Ketu"), ("Bharani", "Venus"), ("Krittika", "Sun"), ("Rohini", "Moon"),
    ("Mrigashira", "Mars"), ("Ardra", "Rahu"), ("Punarvasu", "Jupiter"), ("Pushya", "Saturn"),
    ("Ashlesha", "Mercury"), ("Magha", "Ketu"), ("Purva Phalguni", "Venus"),
    ("Uttara Phalguni", "Sun"), ("Hasta", "Moon"), ("Chitra", "Mars"), ("Swati", "Rahu"),
    ("Vishakha", "Jupiter"), ("Anuradha", "Saturn"), ("Jyeshtha", "Mercury"), ("Mula", "Ketu"),
    ("Purva Ashadha", "Venus"), ("Uttara Ashadha", "Sun"), ("Shravana", "Moon"),
    ("Dhanishta", "Mars"), ("Shatabhisha", "Rahu"), ("Purva Bhadrapada", "Jupiter"),
    ("Uttara Bhadrapada", "Saturn"), ("Revati", "Mercury"),
]
VIM_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
VIM_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
             "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
VIM_YEAR_DAYS = 365.25  # declared convention: Vimshottari 'year' = 365.25 days

SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
             "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
       "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}
EXALT = {"Sun": (0, 10.0), "Moon": (1, 3.0), "Mars": (9, 28.0), "Mercury": (5, 15.0),
         "Jupiter": (3, 5.0), "Venus": (11, 27.0), "Saturn": (6, 20.0)}
MOOLA = {"Sun": (4, 0, 20), "Moon": (1, 4, 30), "Mars": (0, 0, 12), "Mercury": (5, 16, 20),
         "Jupiter": (8, 0, 10), "Venus": (6, 0, 15), "Saturn": (10, 0, 20)}
# Declared combustion (asta) orbs in degrees of longitudinal separation from the Sun.
COMBUST = {"Moon": 12.0, "Mars": 17.0, "Mercury": 14.0, "Mercury_retro": 12.0,
           "Jupiter": 11.0, "Venus": 10.0, "Venus_retro": 8.0, "Saturn": 15.0}
# Special graha drishti (in addition to the universal 7th). Declared Parasari set.
SPECIAL_DRISHTI = {"Mars": [4, 8], "Jupiter": [5, 9], "Saturn": [3, 10]}
NATURAL_BENEFIC = {"Jupiter": True, "Venus": True, "Mercury": None, "Moon": None,
                   "Sun": False, "Mars": False, "Saturn": False, "Rahu": False, "Ketu": False}


def nak_of(lon):
    span = 360.0 / 27
    i = int(C.norm360(lon) // span)
    within = C.norm360(lon) - i * span
    pada = int(within // (span / 4)) + 1
    return i, NAKSHATRAS[i][0], NAKSHATRAS[i][1], pada, within


def varga(lon, n):
    """Standard Parasari divisional sign index for D-n."""
    s = int(C.norm360(lon) // 30)
    deg = C.norm360(lon) - 30 * s
    part = int(deg // (30.0 / n))
    if n == 9:
        return (int(C.norm360(lon) // (30.0 / 9))) % 12
    if n == 10:
        start = s if s % 2 == 0 else (s + 8) % 12
        return (start + part) % 12
    if n == 7:
        start = s if s % 2 == 0 else (s + 6) % 12
        return (start + part) % 12
    if n == 12:
        return (s + part) % 12
    if n == 3:
        return (s + 4 * part) % 12
    raise ValueError(n)


def dignity(planet, lon):
    s = int(C.norm360(lon) // 30); deg = C.norm360(lon) - 30 * s
    if planet in ("Rahu", "Ketu"):
        return {"state": "school_dependent",
                "note": "node exaltation/own-sign attributions differ by school; deliberately not asserted"}
    d = {"sign_index": s, "deg_in_sign": deg, "state": "neutral"}
    ex_s, ex_d = EXALT[planet]
    deb_s = (ex_s + 6) % 12
    m = MOOLA[planet]
    if s == ex_s:
        d["state"] = "exalted"; d["exact_exaltation_deg"] = ex_d
        d["deg_from_exact_exaltation"] = abs(deg - ex_d)
    elif s == deb_s:
        d["state"] = "debilitated"; d["exact_debilitation_deg"] = ex_d
        d["deg_from_exact_debilitation"] = abs(deg - ex_d)
    elif s == m[0] and m[1] <= deg < m[2]:
        d["state"] = "moolatrikona"
    elif s in OWN[planet]:
        d["state"] = "own_sign"
    d["dispositor"] = SIGN_LORD[s]
    return d


def compute(base, instant):
    B = base["bodies"]; ay = base["ayanamsha_deg"]
    asc = base["angles"]["asc_sidereal"]
    asc_sign = int(asc // 30)
    out = {"ayanamsha_deg": ay, "ayanamsha_name": "Lahiri",
           "lagna": {"sidereal_lon": asc, "sign_index": asc_sign, "sign": SIGNS[asc_sign],
                     "deg_in_sign": asc - 30 * asc_sign,
                     "deg_to_next_sign": 30 - (asc - 30 * asc_sign),
                     "lord": SIGN_LORD[asc_sign]},
           "node_convention": "TRUE node", "grahas": {}, "vargas": {}, "yogas": [],
           "not_computed": {}}
    nk = nak_of(asc)
    out["lagna"].update({"nakshatra": nk[1], "nakshatra_lord": nk[2], "pada": nk[3]})

    sun_lon = B["Sun"]["sidereal_lon"]
    for g in GRAHAS:
        key = {"Rahu": "Rahu_true", "Ketu": "Ketu_true"}.get(g, g)
        b = B[key]
        lon = b["sidereal_lon"]; s = int(lon // 30)
        n_i, n_name, n_lord, pada, within = nak_of(lon)
        house = ((s - asc_sign) % 12) + 1
        rec = {
            "sidereal_lon": lon, "tropical_lon": b["tropical_lon"],
            "sign_index": s, "sign": SIGNS[s], "deg_in_sign": lon - 30 * s,
            "deg_to_next_sign": 30 - (lon - 30 * s),
            "house_whole_sign": house,
            "nakshatra": n_name, "nakshatra_index": n_i + 1, "nakshatra_lord": n_lord,
            "pada": pada, "deg_into_nakshatra": within,
            "deg_to_next_nakshatra": 360.0 / 27 - within,
            "speed_deg_per_day": b["lon_speed"], "retrograde": bool(b["retrograde"]),
            "dignity": dignity(g, lon),
            "natural_benefic": NATURAL_BENEFIC[g],
            "owns_houses": sorted(((si - asc_sign) % 12) + 1 for si in range(12)
                                  if SIGN_LORD[si] == g) if g not in ("Rahu", "Ketu") else [],
            "validator_diff_deg": b.get("validator_diff_deg"),
        }
        if g not in ("Sun", "Rahu", "Ketu"):
            sep = C.sep_deg(lon, sun_lon)
            orb = COMBUST.get(g + "_retro" if b["retrograde"] and (g + "_retro") in COMBUST else g)
            rec["sun_separation_deg"] = sep
            rec["combust"] = sep < orb
            rec["combustion_orb_used_deg"] = orb
        out["grahas"][g] = rec

    # ---- graha drishti (declared Parasari rule set)
    for g, rec in out["grahas"].items():
        src = rec["sign_index"]
        aspects = {7}
        aspects |= set(SPECIAL_DRISHTI.get(g, []))
        if g in ("Rahu", "Ketu"):
            rec["drishti_note"] = "5/7/9 node aspect is school-dependent; only the universal 7th asserted here"
        rec["aspects_signs"] = sorted(SIGNS[(src + a - 1) % 12] for a in aspects)
        rec["aspects_houses_from_lagna"] = sorted(((src + a - 1) % 12 - asc_sign) % 12 + 1 for a in aspects)

    # ---- house occupancy
    occ = {h: [] for h in range(1, 13)}
    for g, rec in out["grahas"].items():
        occ[rec["house_whole_sign"]].append(g)
    out["house_occupancy"] = occ
    out["house_signs"] = {h: SIGNS[(asc_sign + h - 1) % 12] for h in range(1, 13)}
    out["house_lords"] = {h: SIGN_LORD[(asc_sign + h - 1) % 12] for h in range(1, 13)}

    # ---- vargas
    for n, label in ((9, "D9_Navamsa"), (10, "D10_Dashamsa"), (7, "D7_Saptamsa"), (12, "D12_Dwadashamsa")):
        v = {"lagna_sign": SIGNS[varga(asc, n)], "lagna_sign_index": varga(asc, n), "grahas": {}}
        vl = varga(asc, n)
        for g, rec in out["grahas"].items():
            vs = varga(rec["sidereal_lon"], n)
            v["grahas"][g] = {"sign": SIGNS[vs], "sign_index": vs,
                              "house_from_varga_lagna": ((vs - vl) % 12) + 1}
        out["vargas"][label] = v

    # ---- Vimshottari
    out["vimshottari"] = vimshottari(B["Moon"]["sidereal_lon"], instant)

    # ---- declared yoga whitelist
    sat, tested = yogas(out)
    out["yogas"] = sat
    out["yogas_tested"] = tested
    out["yoga_audit"] = {
        "n_rules_tested": len(tested), "n_satisfied": len(sat),
        "n_rejected_for_no_basis": len(tested) - len(sat),
        "note": "A fixed whitelist is evaluated. Rules that are NOT satisfied are recorded here so "
                "the reader can see that the chart was not mined for whatever happened to fit.",
        "rejected": [t for t in tested if not t["satisfied"]]}

    out["not_computed"] = {
        "Shadbala": "UNAVAILABLE - no implementation in this environment that could be validated against a "
                    "second independent source; the six-bala component weights and units vary materially "
                    "between published implementations. Encoding one unverified table would violate the "
                    "anti-fabrication rule.",
        "Ashtakavarga (BAV/SAV)": "UNAVAILABLE - the Parasari benefic-place contribution tables could not be "
                                  "cross-checked against a second offline source in this sandbox. Reproducing "
                                  "them from memory would be fabrication. Omitted rather than guessed.",
        "Jaimini chara dasha / karakas": "NOT COMPUTED - separate school; would be a separate track, not a vote.",
        "KP / sub-lord analysis": "NOT COMPUTED - separate school.",
    }
    return out


def vimshottari(moon_lon, instant):
    span = 360.0 / 27
    i = int(C.norm360(moon_lon) // span)
    within = C.norm360(moon_lon) - i * span
    lord = NAKSHATRAS[i][1]
    frac_elapsed = within / span
    start_idx = VIM_ORDER.index(lord)
    total_days = VIM_YEARS[lord] * VIM_YEAR_DAYS
    elapsed_days = frac_elapsed * total_days
    birth = datetime.fromisoformat(instant["local_iso"])
    md_start = birth - timedelta(days=elapsed_days)

    res = {"moon_nakshatra": NAKSHATRAS[i][0], "moon_nakshatra_lord": lord,
           "fraction_elapsed_at_birth": frac_elapsed,
           "balance_years_at_birth": VIM_YEARS[lord] * (1 - frac_elapsed),
           "year_definition_days": VIM_YEAR_DAYS,
           "mahadashas": []}
    t = md_start
    for k in range(9 + 1):
        L = VIM_ORDER[(start_idx + k) % 9]
        dur = VIM_YEARS[L] * VIM_YEAR_DAYS
        md = {"lord": L, "start": t.isoformat(), "end": (t + timedelta(days=dur)).isoformat(),
              "years": VIM_YEARS[L], "antardashas": []}
        at = t
        for j in range(9):
            AL = VIM_ORDER[(VIM_ORDER.index(L) + j) % 9]
            adur = dur * VIM_YEARS[AL] / 120.0
            ad = {"lord": AL, "start": at.isoformat(), "end": (at + timedelta(days=adur)).isoformat(),
                  "days": adur, "pratyantardashas": []}
            pt = at
            for m in range(9):
                PL = VIM_ORDER[(VIM_ORDER.index(AL) + m) % 9]
                pdur = adur * VIM_YEARS[PL] / 120.0
                ad["pratyantardashas"].append(
                    {"lord": PL, "start": pt.isoformat(), "end": (pt + timedelta(days=pdur)).isoformat()})
                pt += timedelta(days=pdur)
            md["antardashas"].append(ad)
            at += timedelta(days=adur)
        res["mahadashas"].append(md)
        t += timedelta(days=dur)
    res["invariant_total_years"] = sum(VIM_YEARS.values())
    return res


def kendra_from(a, b):
    return ((a - b) % 12) in (0, 3, 6, 9)


def yogas(J):
    G = J["grahas"]; out = []; tested = []
    asc_s = J["lagna"]["sign_index"]

    def add(name, rule, satisfied, basis):
        tested.append({"yoga": name, "rule": rule, "satisfied": bool(satisfied), "basis": basis})
        if satisfied:
            out.append({"yoga": name, "rule": rule, "basis": basis})

    # 1 Gajakesari
    add("Gajakesari",
        "Jupiter occupies a kendra (1/4/7/10) counted from the Moon's sign.",
        kendra_from(G["Jupiter"]["sign_index"], G["Moon"]["sign_index"]),
        f"Jupiter in {G['Jupiter']['sign']}, Moon in {G['Moon']['sign']}, "
        f"distance {((G['Jupiter']['sign_index']-G['Moon']['sign_index'])%12)+1}th from Moon")

    # 2 Chandra-Mangala
    add("Chandra-Mangala",
        "Moon and Mars occupy the same sign (strict conjunction form only).",
        G["Moon"]["sign_index"] == G["Mars"]["sign_index"],
        f"Moon {G['Moon']['sign']} / Mars {G['Mars']['sign']}")

    # 3 Budha-Aditya
    add("Budha-Aditya",
        "Sun and Mercury occupy the same sign. Combustion state recorded separately, not used to veto.",
        G["Sun"]["sign_index"] == G["Mercury"]["sign_index"],
        f"Sun {G['Sun']['sign']} / Mercury {G['Mercury']['sign']}; "
        f"Mercury combust={G['Mercury'].get('combust')}")

    # 4 Pancha Mahapurusha
    MP = {"Mars": "Ruchaka", "Mercury": "Bhadra", "Jupiter": "Hamsa", "Venus": "Malavya", "Saturn": "Sasa"}
    for p, nm in MP.items():
        st = G[p]["dignity"]["state"]
        ok = st in ("own_sign", "moolatrikona", "exalted") and kendra_from(G[p]["sign_index"], asc_s)
        add(nm + " (Pancha Mahapurusha)",
            f"{p} in own sign / moolatrikona / exaltation AND in a kendra from the Lagna.",
            ok, f"{p} in {G[p]['sign']} ({st}), house {G[p]['house_whole_sign']}")

    # 5 Sunapha / Anapha / Durudhura / Kemadruma
    moon_s = G["Moon"]["sign_index"]
    second = [g for g in G if g not in ("Moon", "Sun", "Rahu", "Ketu")
              and (G[g]["sign_index"] - moon_s) % 12 == 1]
    twelfth = [g for g in G if g not in ("Moon", "Sun", "Rahu", "Ketu")
               and (G[g]["sign_index"] - moon_s) % 12 == 11]
    add("Sunapha", "A planet other than the Sun/nodes occupies the 2nd sign from the Moon.",
        bool(second) and not twelfth, f"2nd from Moon: {second}")
    add("Anapha", "A planet other than the Sun/nodes occupies the 12th sign from the Moon.",
        bool(twelfth) and not second, f"12th from Moon: {twelfth}")
    add("Durudhura", "Planets other than Sun/nodes occupy BOTH the 2nd and the 12th from the Moon.",
        bool(second) and bool(twelfth), f"2nd: {second}; 12th: {twelfth}")
    add("Kemadruma", "NO planet other than Sun/nodes occupies the 2nd or 12th sign from the Moon "
                     "(strict form; broader variants exist and are not applied).",
        not second and not twelfth, f"2nd: {second}; 12th: {twelfth}")

    # 6 Raja yoga (association of a kendra lord and a trikona lord)
    kend = {J["house_lords"][h] for h in (1, 4, 7, 10)}
    trik = {J["house_lords"][h] for h in (1, 5, 9)}
    for a in kend:
        for b in trik:
            if a == b or a in ("Rahu", "Ketu") or b in ("Rahu", "Ketu"):
                continue
            if G[a]["sign_index"] == G[b]["sign_index"]:
                add(f"Raja yoga ({a}+{b})",
                    "A lord of a kendra (1/4/7/10) and a lord of a trikona (1/5/9) occupy the same sign.",
                    True, f"{a} and {b} both in {G[a]['sign']} (house {G[a]['house_whole_sign']}). "
                          f"Full house-lordships: {a} owns {G[a]['owns_houses']}, {b} owns {G[b]['owns_houses']} "
                          f"- dusthana co-lordship, where present, is a classical qualifier and is NOT netted out here.")

    # 7 Dhana yoga (2nd and 11th lords in the same sign)
    l2, l11 = J["house_lords"][2], J["house_lords"][11]
    add(f"Dhana yoga ({l2}+{l11})",
        "The lord of the 2nd and the lord of the 11th occupy the same sign (conjunction form only).",
        l2 != l11 and G[l2]["sign_index"] == G[l11]["sign_index"],
        f"2nd lord {l2} in {G[l2]['sign']}, 11th lord {l11} in {G[l11]['sign']}")

    # 8 Viparita Raja yoga
    for h, nm in ((6, "Harsha"), (8, "Sarala"), (12, "Vimala")):
        L = J["house_lords"][h]
        if L in ("Rahu", "Ketu"):
            continue
        add(f"Viparita Raja yoga - {nm}",
            f"The lord of the {h}th house is itself placed in the 6th, 8th or 12th house.",
            G[L]["house_whole_sign"] in (6, 8, 12),
            f"{h}th lord {L} in house {G[L]['house_whole_sign']} ({G[L]['sign']})")

    # 9 Neechabhanga (one declared variant)
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        if G[p]["dignity"]["state"] != "debilitated":
            continue
        disp = G[p]["dignity"]["dispositor"]
        ok = kendra_from(G[disp]["sign_index"], asc_s) or kendra_from(G[disp]["sign_index"], G["Moon"]["sign_index"])
        add(f"Neechabhanga ({p})",
            "A debilitated planet whose sign-dispositor occupies a kendra from the Lagna or from the Moon "
            "(single declared variant; other variants not applied).",
            ok, f"{p} debilitated in {G[p]['sign']}; dispositor {disp} in {G[disp]['sign']}")
    return out, tested
