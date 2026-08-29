"""4C - BaZi / Four Pillars. Astronomical solar terms; two independent pillar derivations."""
import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import swisseph as swe
import common as C
import astro_base as A

STEMS = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]
STEMS_CN = list("甲乙丙丁戊己庚辛壬癸")
STEM_ELEM = ["Wood","Wood","Fire","Fire","Earth","Earth","Metal","Metal","Water","Water"]
STEM_YANG = [True, False] * 5
BRANCHES = ["Zi","Chou","Yin","Mao","Chen","Si","Wu","Wei","Shen","You","Xu","Hai"]
BRANCHES_CN = list("子丑寅卯辰巳午未申酉戌亥")
BRANCH_ANIMAL = ["Rat","Ox","Tiger","Rabbit","Dragon","Snake","Horse","Goat","Monkey","Rooster","Dog","Pig"]
BRANCH_ELEM = ["Water","Earth","Wood","Wood","Earth","Fire","Fire","Earth","Metal","Metal","Earth","Water"]
BRANCH_YANG = [True, False] * 6
HIDDEN = {  # branch -> [(stem_index, role, declared weight)]
    "Zi":[(9,"principal",1.0)],
    "Chou":[(5,"principal",0.6),(9,"residual",0.2),(7,"tomb",0.2)],
    "Yin":[(0,"principal",0.6),(2,"growth",0.2),(4,"residual",0.2)],
    "Mao":[(1,"principal",1.0)],
    "Chen":[(4,"principal",0.6),(1,"residual",0.2),(9,"tomb",0.2)],
    "Si":[(2,"principal",0.6),(4,"growth",0.2),(6,"growth",0.2)],
    "Wu":[(3,"principal",0.7),(5,"residual",0.3)],
    "Wei":[(5,"principal",0.6),(3,"residual",0.2),(1,"tomb",0.2)],
    "Shen":[(6,"principal",0.6),(8,"growth",0.2),(4,"residual",0.2)],
    "You":[(7,"principal",1.0)],
    "Xu":[(4,"principal",0.6),(7,"residual",0.2),(3,"tomb",0.2)],
    "Hai":[(8,"principal",0.7),(0,"growth",0.3)],
}
PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
CONTROLS = {"Wood":"Earth","Earth":"Water","Water":"Fire","Fire":"Metal","Metal":"Wood"}
# Sectional terms (jie): (Sun tropical longitude, chinese name, pinyin, month branch index)
JIE = [(315,"立春","Li Chun",2),(345,"惊蛰","Jing Zhe",3),(15,"清明","Qing Ming",4),
       (45,"立夏","Li Xia",5),(75,"芒种","Mang Zhong",6),(105,"小暑","Xiao Shu",7),
       (135,"立秋","Li Qiu",8),(165,"白露","Bai Lu",9),(195,"寒露","Han Lu",10),
       (225,"立冬","Li Dong",11),(255,"大雪","Da Xue",0),(285,"小寒","Xiao Han",1)]
# Five-Tigers-Escaping: year stem index -> stem index of the Yin (tiger) month
FIVE_TIGERS = [2, 4, 6, 8, 0, 2, 4, 6, 8, 0]
# Five-Rats-Escaping: day stem index -> stem index of the Zi hour
FIVE_RATS = [0, 2, 4, 6, 8, 0, 2, 4, 6, 8]

STEM_COMB = {(0,5):"Earth",(1,6):"Metal",(2,7):"Water",(3,8):"Wood",(4,9):"Fire"}
SIX_COMB = {(0,1):"Earth",(2,11):"Wood",(3,10):"Fire",(4,9):"Metal",(5,8):"Water",(6,7):"Earth/luminary"}
THREE_HARMONY = {(8,0,4):"Water",(11,3,7):"Wood",(2,6,10):"Fire",(5,9,1):"Metal"}
DIRECTIONAL = {(2,3,4):"Wood",(5,6,7):"Fire",(8,9,10):"Metal",(11,0,1):"Water"}
SIX_CLASH = [(0,6),(1,7),(2,8),(3,9),(4,10),(5,11)]
SIX_HARM = [(0,7),(1,6),(2,5),(3,4),(8,11),(9,10)]
PUNISH_TRIPLE = [((2,5,8),"wu-en (ingratitude)"),((1,10,7),"shi-shi (bullying)")]
PUNISH_PAIR = [((0,3),"wu-li (impropriety)")]
SELF_PUNISH = [4,6,9,11]
DESTRUCTION = [(0,9),(3,6),(4,1),(7,10),(2,11),(5,8)]


def ganzhi(i):
    return STEMS[i % 10] + "-" + BRANCHES[i % 12], STEMS_CN[i % 10] + BRANCHES_CN[i % 12]


def terms_for_year(year):
    """Exact UT instants of all 12 sectional terms bracketing `year`, SE primary + Skyfield validator."""
    res = []
    for lon, cn, py, mb in JIE:
        # approximate day of year for each term, then Newton-solve
        approx_month = {315:2,345:3,15:4,45:5,75:6,105:7,135:8,165:9,195:10,225:11,255:12,285:1}[lon]
        yy = year + (1 if lon == 285 else 0)
        guess = C.jd_from_utc(datetime(yy, approx_month, 6, 0, tzinfo=timezone.utc))
        jd = A.solar_term_crossing(lon, guess)
        jd_v = A.validate_solar_term(jd, lon)
        res.append({"sun_lon_deg": lon, "name_cn": cn, "name": py, "month_branch": BRANCHES[mb],
                    "month_branch_index": mb,
                    "utc": C.utc_from_jd(jd).isoformat(), "jd_ut": jd,
                    "validator_utc": C.utc_from_jd(jd_v).isoformat(),
                    "validator_diff_seconds": abs(jd - jd_v) * 86400.0})
    res.sort(key=lambda r: r["jd_ut"])
    return res


def _pillar_indices(dm_stem, br_idx):
    return dm_stem, br_idx


def ten_god(dm_stem_i, other_stem_i):
    de, oe = STEM_ELEM[dm_stem_i], STEM_ELEM[other_stem_i]
    same_pol = STEM_YANG[dm_stem_i] == STEM_YANG[other_stem_i]
    if de == oe:
        return ("Bi Jian (Peer)", "self") if same_pol else ("Jie Cai (Rob Wealth)", "self")
    if PRODUCES[de] == oe:
        return ("Shi Shen (Eating God)", "output") if same_pol else ("Shang Guan (Hurting Officer)", "output")
    if CONTROLS[de] == oe:
        return ("Pian Cai (Indirect Wealth)", "wealth") if same_pol else ("Zheng Cai (Direct Wealth)", "wealth")
    if CONTROLS[oe] == de:
        return ("Qi Sha (Seven Killings)", "officer") if same_pol else ("Zheng Guan (Direct Officer)", "officer")
    return ("Pian Yin (Indirect Resource)", "resource") if same_pol else ("Zheng Yin (Direct Resource)", "resource")


def day_pillar_index_arithmetic(jd_ut_local_noon):
    """Independent sexagenary day index from Julian Day Number arithmetic.

    Anchor-free derivation: JDN 0 (1 Jan 4713 BC noon) is fixed by two independent
    published anchors, both checked in verify().  index = (JDN + 49) mod 60 with
    stem = index mod 10, branch = index mod 12.
    """
    jdn = int(math.floor(jd_ut_local_noon + 0.5))
    return (jdn + 49) % 60


def compute(base, instant, inp, terms):
    n = inp["normalized"]; loc = inp["location"]
    local_civil = datetime.fromisoformat(instant["local_iso"])
    lat_str = base["solar_time"]["local_apparent_time"]
    local_apparent = datetime.fromisoformat(lat_str)
    lmt = datetime.fromisoformat(base["solar_time"]["local_mean_time"])

    out = {"conventions": {
        "time_basis_primary": "local apparent solar time (true solar time)",
        "time_basis_alternative": "civil clock time (IST)",
        "time_basis_alternative_2": "local mean solar time",
        "day_boundary_primary": "23:00 local rolls into the next day (zi-shi / early-zi rule)",
        "day_boundary_alternative": "00:00 civil midnight",
        "month_boundary": "astronomical sectional term (jie), exact Sun tropical longitude crossing",
        "day_master_strength_ruleset": "declared weighted count, see strength.rules",
    }, "time_bases": {
        "civil": local_civil.isoformat(),
        "local_mean_solar": lmt.isoformat(),
        "local_apparent_solar": local_apparent.isoformat(),
        "civil_minus_apparent_minutes": base["solar_time"]["civil_minus_lat_minutes"],
    }}

    # ---------- month pillar from the exact solar terms
    jd = instant["jd_ut"]
    prev = max((t for t in terms if t["jd_ut"] <= jd), key=lambda t: t["jd_ut"])
    nxt = min((t for t in terms if t["jd_ut"] > jd), key=lambda t: t["jd_ut"])
    out["solar_term_context"] = {
        "active_term": prev, "next_term": nxt,
        "days_since_active_term": (jd - prev["jd_ut"]),
        "days_to_next_term": (nxt["jd_ut"] - jd),
        "month_branch": prev["month_branch"],
    }

    # ---------- year pillar: sexagenary year keyed to Li Chun
    lichun = [t for t in terms if t["name"] == "Li Chun"][0]
    solar_year = local_civil.year if jd >= lichun["jd_ut"] else local_civil.year - 1
    y_idx = (solar_year - 4) % 60
    y_stem, y_br = y_idx % 10, y_idx % 12

    # ---------- month stem via Five Tigers Escaping
    mb = prev["month_branch_index"]
    tiger_stem = FIVE_TIGERS[y_stem]
    m_stem = (tiger_stem + ((mb - 2) % 12)) % 10

    results = {}
    for basis_name, t_local in (("local_apparent_solar", local_apparent),
                                ("civil", local_civil.replace(tzinfo=None)),
                                ("local_mean_solar", lmt)):
        for db_name, roll in (("zi_2300", True), ("civil_midnight", False)):
            d_date = t_local.date()
            if roll and t_local.hour >= 23:
                d_date = (t_local + timedelta(days=1)).date()
            jdn_noon = C.jd_from_utc(datetime(d_date.year, d_date.month, d_date.day, 12, tzinfo=timezone.utc))
            d_idx = day_pillar_index_arithmetic(jdn_noon)
            d_stem, d_br = d_idx % 10, d_idx % 12
            hb = ((t_local.hour + 1) // 2) % 12
            h_stem = (FIVE_RATS[d_stem] + hb) % 10
            results[f"{basis_name}|{db_name}"] = {
                "year": (y_stem, y_br), "month": (m_stem, mb),
                "day": (d_stem, d_br), "hour": (h_stem, hb),
                "day_date_used": d_date.isoformat(),
            }
    out["pillar_variants"] = {
        k: {p: f"{STEMS[v[0]]}-{BRANCHES[v[1]]} ({STEMS_CN[v[0]]}{BRANCHES_CN[v[1]]})"
            for p, v in vv.items() if p != "day_date_used"} | {"day_date_used": vv["day_date_used"]}
        for k, vv in results.items()}
    primary = results["local_apparent_solar|zi_2300"]
    out["pillar_variants_all_identical"] = len({tuple(sorted((p, v) for p, v in vv.items()
                                                             if p != "day_date_used"))
                                                for vv in results.values()}) == 1

    P = {}
    for name in ("year", "month", "day", "hour"):
        si, bi = primary[name]
        P[name] = {
            "stem": STEMS[si], "stem_cn": STEMS_CN[si], "stem_element": STEM_ELEM[si],
            "stem_polarity": "yang" if STEM_YANG[si] else "yin",
            "branch": BRANCHES[bi], "branch_cn": BRANCHES_CN[bi], "branch_animal": BRANCH_ANIMAL[bi],
            "branch_element": BRANCH_ELEM[bi],
            "branch_polarity": "yang" if BRANCH_YANG[bi] else "yin",
            "hidden_stems": [{"stem": STEMS[h], "stem_cn": STEMS_CN[h], "element": STEM_ELEM[h],
                              "role": role, "weight": w} for h, role, w in HIDDEN[BRANCHES[bi]]],
            "_si": si, "_bi": bi,
        }
    dm = P["day"]["_si"]
    out["day_master"] = {"stem": STEMS[dm], "stem_cn": STEMS_CN[dm],
                         "element": STEM_ELEM[dm], "polarity": "yang" if STEM_YANG[dm] else "yin"}

    for name, p in P.items():
        if name != "day":
            g, cat = ten_god(dm, p["_si"])
            p["ten_god_of_stem"] = g; p["ten_god_category"] = cat
        else:
            p["ten_god_of_stem"] = "Day Master (self)"; p["ten_god_category"] = "self"
        for h in p["hidden_stems"]:
            hi = STEMS.index(h["stem"])
            g, cat = ten_god(dm, hi)
            h["ten_god"] = g; h["ten_god_category"] = cat
    out["pillars"] = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")} for k, v in P.items()}
    out["_raw_pillars"] = {k: (v["_si"], v["_bi"]) for k, v in P.items()}

    # ---------- element census (declared weights)
    census = {e: 0.0 for e in ("Wood", "Fire", "Earth", "Metal", "Water")}
    cat_census = {}
    for name, p in P.items():
        census[STEM_ELEM[p["_si"]]] += 1.0
        for h in p["hidden_stems"]:
            census[h["element"]] += h["weight"]
        if name != "day":
            cat_census[p["ten_god_category"]] = cat_census.get(p["ten_god_category"], 0) + 1.0
        for h in p["hidden_stems"]:
            cat_census[h["ten_god_category"]] = cat_census.get(h["ten_god_category"], 0) + h["weight"]
    out["element_census"] = {"weights_rule": "visible stem = 1.0; hidden stems weighted "
                                             "principal/residual/growth/tomb per HIDDEN table",
                             "counts": census, "ten_god_category_counts": cat_census}

    # ---------- strength (declared, transparent, school-labelled)
    de = STEM_ELEM[dm]
    month_br = BRANCHES[P["month"]["_bi"]]
    month_elem = BRANCH_ELEM[P["month"]["_bi"]]
    seasonal = ("same element (wang / in season)" if month_elem == de else
                "month produces Day Master (xiang / supported)" if PRODUCES[month_elem] == de else
                "Day Master produces month (xiu / draining)" if PRODUCES[de] == month_elem else
                "Day Master controls month (qiu / spending)" if CONTROLS[de] == month_elem else
                "month controls Day Master (si / suppressed)")
    roots = []
    for name, p in P.items():
        for h in p["hidden_stems"]:
            if h["element"] == de:
                roots.append({"pillar": name, "branch": BRANCHES[p["_bi"]], "hidden_stem": h["stem"],
                              "role": h["role"], "weight": h["weight"]})
    support = cat_census.get("self", 0) + cat_census.get("resource", 0)
    drain = cat_census.get("output", 0) + cat_census.get("wealth", 0) + cat_census.get("officer", 0)
    seasonal_bonus = {"same element (wang / in season)": 2.0,
                      "month produces Day Master (xiang / supported)": 1.5,
                      "Day Master produces month (xiu / draining)": -0.5,
                      "Day Master controls month (qiu / spending)": -1.0,
                      "month controls Day Master (si / suppressed)": -1.5}[seasonal]
    score = support - drain + seasonal_bonus
    out["strength"] = {
        "rules": {
            "school": "modern mainstream 旺衰 weighted-count method (one named school among several)",
            "components": "support = self(比劫) + resource(印) weighted counts; "
                          "drain = output(食伤) + wealth(财) + officer(官杀) weighted counts; "
                          "seasonal_bonus from the month branch's relation to the Day Master element",
            "seasonal_bonus_table": seasonal_bonus,
            "threshold": "score > +0.5 -> strong; score < -0.5 -> weak; otherwise balanced/borderline",
            "caveat": "school-dependent. Other schools weight the month branch far more heavily, or use "
                      "graded 旺相休囚死 tables, or reject numeric scoring entirely. Confidence capped at "
                      "MEDIUM and never used as a sole basis for a domain claim.",
        },
        "seasonal_state": seasonal, "month_branch": month_br, "month_branch_element": month_elem,
        "roots_of_day_master": roots, "has_root": bool(roots),
        "support_weight": support, "drain_weight": drain, "score": score,
        "verdict": "strong" if score > 0.5 else ("weak" if score < -0.5 else "balanced/borderline"),
    }

    # ---------- interactions
    bs = [(k, P[k]["_bi"]) for k in ("year", "month", "day", "hour")]
    ss = [(k, P[k]["_si"]) for k in ("year", "month", "day", "hour")]
    inter = {"stem_combinations": [], "branch_six_combinations": [], "branch_three_harmony": [],
             "branch_directional": [], "clashes": [], "harms": [], "punishments": [], "destructions": []}
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = ss[i], ss[j]
            key = tuple(sorted((a[1], b[1])))
            if key in STEM_COMB:
                inter["stem_combinations"].append(
                    {"pillars": [a[0], b[0]], "stems": [STEMS[a[1]], STEMS[b[1]]],
                     "nominal_transformation_element": STEM_COMB[key],
                     "transformation_asserted": False,
                     "note": "combination noted; transformation NOT asserted - it requires seasonal "
                             "support and absence of competing clashes, which this method does not "
                             "adjudicate. Reported as a bond only."})
            ab, bb = bs[i], bs[j]
            k2 = tuple(sorted((ab[1], bb[1])))
            if k2 in SIX_COMB:
                inter["branch_six_combinations"].append(
                    {"pillars": [ab[0], bb[0]], "branches": [BRANCHES[ab[1]], BRANCHES[bb[1]]],
                     "nominal_element": SIX_COMB[k2], "transformation_asserted": False})
            if k2 in [tuple(sorted(x)) for x in SIX_CLASH]:
                inter["clashes"].append({"pillars": [ab[0], bb[0]],
                                         "branches": [BRANCHES[ab[1]], BRANCHES[bb[1]]]})
            if k2 in [tuple(sorted(x)) for x in SIX_HARM]:
                inter["harms"].append({"pillars": [ab[0], bb[0]],
                                       "branches": [BRANCHES[ab[1]], BRANCHES[bb[1]]]})
            if k2 in [tuple(sorted(x)) for x in DESTRUCTION]:
                inter["destructions"].append({"pillars": [ab[0], bb[0]],
                                              "branches": [BRANCHES[ab[1]], BRANCHES[bb[1]]]})
            if ab[1] == bb[1] and ab[1] in SELF_PUNISH:
                inter["punishments"].append({"type": "self-punishment", "pillars": [ab[0], bb[0]],
                                             "branch": BRANCHES[ab[1]]})
    present = {b for _, b in bs}
    for trio, label in PUNISH_TRIPLE:
        if set(trio) <= present:
            inter["punishments"].append({"type": label, "branches": [BRANCHES[x] for x in trio],
                                         "complete": True})
        elif len(set(trio) & present) == 2:
            inter["punishments"].append({"type": label + " (partial, 2 of 3)",
                                         "branches": [BRANCHES[x] for x in sorted(set(trio) & present)],
                                         "complete": False})
    for pair, label in PUNISH_PAIR:
        if set(pair) <= present:
            inter["punishments"].append({"type": label, "branches": [BRANCHES[x] for x in pair]})
    for trio, elem in THREE_HARMONY.items():
        if set(trio) <= present:
            inter["branch_three_harmony"].append({"branches": [BRANCHES[x] for x in trio],
                                                  "element": elem, "complete": True})
        elif len(set(trio) & present) == 2:
            inter["branch_three_harmony"].append(
                {"branches": [BRANCHES[x] for x in sorted(set(trio) & present)], "element": elem,
                 "complete": False, "note": "half-combination only"})
    for trio, elem in DIRECTIONAL.items():
        if set(trio) <= present:
            inter["branch_directional"].append({"branches": [BRANCHES[x] for x in trio], "element": elem})
    out["interactions"] = inter

    # ---------- Da Yun
    y_yang = STEM_YANG[y_stem]
    male = n["gender"] == "male"
    forward = (y_yang and male) or ((not y_yang) and (not male))
    if forward:
        target = nxt; days = nxt["jd_ut"] - jd
    else:
        target = prev; days = jd - prev["jd_ut"]
    start_years = days / 3.0
    birth_dt = datetime.fromisoformat(instant["local_iso"])
    start_dt = birth_dt + timedelta(days=start_years * 365.2425)
    lucks = []
    m_idx = (m_stem % 10) * 0 + 0
    cur = (STEMS.index(P["month"]["stem"]), P["month"]["_bi"])
    t0 = start_dt
    for k in range(1, 11):
        si = (cur[0] + (k if forward else -k)) % 10
        bi = (cur[1] + (k if forward else -k)) % 12
        g, cat = ten_god(dm, si)
        lucks.append({"index": k, "stem": STEMS[si], "branch": BRANCHES[bi],
                      "cn": STEMS_CN[si] + BRANCHES_CN[bi],
                      "stem_element": STEM_ELEM[si], "branch_element": BRANCH_ELEM[bi],
                      "stem_ten_god": g, "stem_ten_god_category": cat,
                      "branch_hidden": [{"stem": STEMS[h], "ten_god": ten_god(dm, h)[0],
                                         "category": ten_god(dm, h)[1], "weight": w, "role": role}
                                        for h, role, w in HIDDEN[BRANCHES[bi]]],
                      "start": t0.isoformat(), "end": (t0 + timedelta(days=10 * 365.2425)).isoformat(),
                      "age_start": start_years + (k - 1) * 10, "age_end": start_years + k * 10})
        t0 = t0 + timedelta(days=10 * 365.2425)
    out["da_yun"] = {
        "direction": "forward" if forward else "backward",
        "direction_rule": "yang-stem year + male, or yin-stem year + female -> forward; otherwise backward",
        "year_stem_polarity": "yang" if y_yang else "yin", "gender": n["gender"],
        "reference_term": target["name"] + f" ({target['name_cn']})", "reference_term_utc": target["utc"],
        "days_to_reference_term": days,
        "start_age_years": start_years,
        "start_rule": "3 days = 1 year, measured to the exact astronomical sectional term",
        "first_luck_start_local": start_dt.isoformat(),
        "periods": lucks,
    }
    return out


def annual_pillars(years):
    return [{"year": y, "stem": STEMS[(y - 4) % 10], "branch": BRANCHES[(y - 4) % 12],
             "cn": STEMS_CN[(y - 4) % 10] + BRANCHES_CN[(y - 4) % 12],
             "animal": BRANCH_ANIMAL[(y - 4) % 12],
             "note": "sexagenary solar year, boundary at Li Chun (not 1 January)"} for y in years]
