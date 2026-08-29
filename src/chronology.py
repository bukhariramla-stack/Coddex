"""Step 7 chronology - one ISO axis, exact overlaps, primary-cluster counting."""
import json, subprocess, os
from datetime import datetime, timedelta, timezone
import common as C
import western as W
import bazi as BZ
import registry as R
import astro_base as A
import ziwei as ZW
import jyotisha as JY

TZ = "+05:30"


def _dt(s):
    return datetime.fromisoformat(s)


def jy_domains(J, lord):
    rec = J["grahas"][lord]
    ds, why = set(), []
    if lord in ("Rahu", "Ketu"):
        ds.add(R.HOUSE_DOMAIN[rec["house_whole_sign"]])
        why.append(f"{lord} occupies bhava {rec['house_whole_sign']} ({rec['sign']})")
        disp = JY.SIGN_LORD[rec["sign_index"]]
        for h in J["grahas"][disp]["owns_houses"]:
            ds.add(R.HOUSE_DOMAIN[h])
        why.append(f"acting through its sign-dispositor {disp}, which owns bhavas "
                   f"{J['grahas'][disp]['owns_houses']} (declared node rule)")
    else:
        ds.add(R.HOUSE_DOMAIN[rec["house_whole_sign"]])
        why.append(f"{lord} occupies bhava {rec['house_whole_sign']} ({rec['sign']}, "
                   f"{rec['dignity']['state']})")
        for h in rec["owns_houses"]:
            ds.add(R.HOUSE_DOMAIN[h])
        why.append(f"and owns bhavas {rec['owns_houses']}")
    return ds, "; ".join(why)


def build(art, start_iso, end_iso, ziwei_years):
    J, Wt, B, Z = art["jyotisha"], art["western"], art["bazi"], art["ziwei"]
    inp = art["input"]
    lanes = []

    # ---- lane 1: Jyotisha Vimshottari (mahadasha + antardasha)
    for md in J["vimshottari"]["mahadashas"]:
        if _dt(md["end"]) < _dt(start_iso) or _dt(md["start"]) > _dt(end_iso):
            continue
        ds, why = jy_domains(J, md["lord"])
        lanes.append({"cluster": "jyotisha", "layer": "Vimshottari mahadasha",
                      "label": f"{md['lord']} MD", "start": md["start"], "end": md["end"],
                      "domains": sorted(ds), "basis": f"Mahadasha of {md['lord']}: {why}",
                      "rule": "TIMING-JY"})
        for ad in md["antardashas"]:
            if _dt(ad["end"]) < _dt(start_iso) or _dt(ad["start"]) > _dt(end_iso):
                continue
            ds2, why2 = jy_domains(J, ad["lord"])
            lanes.append({"cluster": "jyotisha", "layer": "Vimshottari antardasha",
                          "label": f"{md['lord']}-{ad['lord']} AD", "start": ad["start"],
                          "end": ad["end"], "domains": sorted(ds | ds2),
                          "basis": f"Antardasha of {ad['lord']} inside {md['lord']} MD. "
                                   f"MD lord: {why}. AD lord: {why2}", "rule": "TIMING-JY"})

    # ---- lane 2: Western annual profection
    y0, y1 = _dt(start_iso).year - 1, _dt(end_iso).year + 1
    for y in range(y0, y1 + 1):
        p = W.profection(inp, art["base"], Wt, f"{y}-12-01T12:00:00{TZ}")
        if _dt(p["year_end"]) < _dt(start_iso) or _dt(p["year_start"]) > _dt(end_iso):
            continue
        lord = p["lord_of_the_year"]
        ds = {R.HOUSE_DOMAIN[p["profected_house"]],
              R.HOUSE_DOMAIN[Wt["planets"][lord]["house_whole_sign"]]}
        for h in range(1, 13):
            if Wt["houses"][h]["ruler"] == lord:
                ds.add(R.HOUSE_DOMAIN[h])
        lanes.append({"cluster": "western", "layer": "annual profection",
                      "label": f"profection H{p['profected_house']} ({p['profected_sign']}), "
                               f"year lord {lord}",
                      "start": p["year_start"], "end": p["year_end"], "domains": sorted(ds),
                      "basis": f"age {p['age_completed_years']} -> whole-sign house "
                               f"{p['profected_house']} ({p['profected_sign']}); lord of the year "
                               f"{lord} sits natally in house {p['lord_natal_house']} "
                               f"({p['lord_natal_sign']}, {p['lord_natal_dignity']}"
                               + (", retrograde" if p["lord_retrograde"] else "") + ")",
                      "rule": "TIMING-W"})

    # ---- lane 3: Sinic / BaZi Da Yun + annual pillars
    for lk in B["da_yun"]["periods"]:
        if _dt(lk["end"]) < _dt(start_iso) or _dt(lk["start"]) > _dt(end_iso):
            continue
        ds = {R.TEN_GOD_DOMAIN[lk["stem_ten_god_category"]][0]}
        princ = [h for h in lk["branch_hidden"] if h["role"] == "principal"][0]
        ds.add(R.TEN_GOD_DOMAIN[princ["category"]][0])
        lanes.append({"cluster": "sinic", "layer": "BaZi Da Yun", "label": f"{lk['cn']} luck pillar",
                      "start": lk["start"], "end": lk["end"], "domains": sorted(ds),
                      "basis": f"Da Yun {lk['cn']} ({lk['stem']}-{lk['branch']}), ages "
                               f"{lk['age_start']:.1f}-{lk['age_end']:.1f}; stem Ten God "
                               f"{lk['stem_ten_god']} -> "
                               f"{R.TEN_GOD_DOMAIN[lk['stem_ten_god_category']][0]}; principal "
                               f"hidden stem {princ['stem']} = {princ['ten_god']} -> "
                               f"{R.TEN_GOD_DOMAIN[princ['category']][0]}", "rule": "TIMING-BZ"})
    terms = art["terms"]
    for y in range(_dt(start_iso).year, _dt(end_iso).year + 1):
        ap = BZ.annual_pillars([y])[0]
        si = BZ.STEMS.index(ap["stem"]); bi = BZ.BRANCHES.index(ap["branch"])
        dm = BZ.STEMS.index(B["day_master"]["stem"])
        g, cat = BZ.ten_god(dm, si)
        princ = [h for h in BZ.HIDDEN[ap["branch"]] if h[1] == "principal"][0]
        g2, cat2 = BZ.ten_god(dm, princ[0])
        ds = {R.TEN_GOD_DOMAIN[cat][0], R.TEN_GOD_DOMAIN[cat2][0]}
        lc0 = A.solar_term_crossing(315, C.jd_from_utc(datetime(y, 2, 4, tzinfo=timezone.utc)))
        lc1 = A.solar_term_crossing(315, C.jd_from_utc(datetime(y + 1, 2, 4, tzinfo=timezone.utc)))
        lanes.append({"cluster": "sinic", "layer": "BaZi annual pillar",
                      "label": f"{ap['cn']} year ({y})",
                      "start": C.utc_from_jd(lc0).astimezone(timezone(timedelta(hours=5, minutes=30))).isoformat(),
                      "end": C.utc_from_jd(lc1).astimezone(timezone(timedelta(hours=5, minutes=30))).isoformat(),
                      "domains": sorted(ds),
                      "basis": f"annual pillar {ap['cn']} ({ap['stem']}-{ap['branch']}); stem Ten God "
                               f"{g} -> {R.TEN_GOD_DOMAIN[cat][0]}; principal hidden stem "
                               f"{BZ.STEMS[princ[0]]} = {g2} -> {R.TEN_GOD_DOMAIN[cat2][0]}. "
                               f"Year boundary is the exact Li Chun instant, not 1 January.",
                      "rule": "TIMING-BZ"})

    # ---- lane 4: Sinic / Zi Wei decadal + annual
    pal = {p["index"]: p for p in Z["chart"]["palaces"]}
    seen_dec = set(); seen_year = set()
    for ymd, h in sorted(Z["chart"]["horoscope"].items()):
        di = h["decadal"]["index"]
        if di not in seen_dec:
            seen_dec.add(di)
            rng = pal[di]["decadal"]["range"]
            b = _dt(inp["normalized"]["civil_datetime_local"])
            st = b.replace(year=b.year + rng[0] - 1)
            en = b.replace(year=b.year + rng[1])
            lanes.append({"cluster": "sinic", "layer": "Zi Wei decadal",
                          "label": f"decadal 命宫 = natal {pal[di]['name']} palace "
                                   f"({pal[di]['heavenlyStem']}{pal[di]['earthlyBranch']})",
                          "start": st.isoformat(), "end": en.isoformat(),
                          "domains": sorted({R.PALACE_DOMAIN[pal[di]["name"]]}),
                          "basis": f"decadal 命宫 falls on the natal {pal[di]['name']} palace "
                                   f"(nominal ages {rng[0]}-{rng[1]}); major stars there: "
                                   f"{[s['name']+s['brightness'] for s in pal[di]['majorStars']] or 'none'}; "
                                   f"decadal 四化 {h['decadal']['mutagen']}. NOTE: iztro ranges are "
                                   f"nominal (虚岁) ages; the ISO dates here are the corresponding "
                                   f"birthday-to-birthday span and carry roughly a one-year "
                                   f"convention uncertainty.", "rule": "TIMING-ZW"})
        yi = h["yearly"]["index"]
        yr = int(ymd[:4])
        if yr in seen_year:
            continue
        seen_year.add(yr)
        lanes.append({"cluster": "sinic", "layer": "Zi Wei annual",
                      "label": f"{yr}: annual 命宫 = natal {pal[yi]['name']} palace",
                      "start": f"{yr}-02-04T00:00:00{TZ}", "end": f"{yr+1}-02-04T00:00:00{TZ}",
                      "domains": sorted({R.PALACE_DOMAIN[pal[yi]["name"]]}),
                      "basis": f"annual 命宫 on the natal {pal[yi]['name']} palace "
                               f"({h['yearly']['heavenlyStem']}{h['yearly']['earthlyBranch']}); "
                               f"annual 四化 {h['yearly']['mutagen']}; major stars in that palace: "
                               f"{[s['name']+s['brightness'] for s in pal[yi]['majorStars']] or 'none'}",
                      "rule": "TIMING-ZW"})
    return lanes


def windows(lanes, start_iso, end_iso, step_days=1):
    """Exact overlap intervals per domain, counted by PRIMARY CLUSTER only."""
    edges = set()
    for l in lanes:
        for k in ("start", "end"):
            t = _dt(l[k])
            if _dt(start_iso) <= t <= _dt(end_iso):
                edges.add(t)
    edges |= {_dt(start_iso), _dt(end_iso)}
    edges = sorted(edges)
    segs = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        if (b - a).total_seconds() < 3600:
            continue
        mid = a + (b - a) / 2
        active = [l for l in lanes if _dt(l["start"]) <= mid < _dt(l["end"])]
        per_dom = {}
        for l in active:
            for d in l["domains"]:
                per_dom.setdefault(d, {}).setdefault(l["cluster"], []).append(l)
        for d, cl in per_dom.items():
            n = len(cl)
            if n < 2:
                continue
            segs.append({"domain": d, "start": a.isoformat(), "end": b.isoformat(),
                         "clusters": sorted(cl), "n_clusters": n,
                         "strength": "STRONG" if n == 3 else "MODERATE",
                         "activations": {c: [{"layer": x["layer"], "label": x["label"],
                                              "basis": x["basis"]} for x in v]
                                         for c, v in cl.items()}})
    # merge contiguous segments with the same domain + cluster set
    merged = []
    for s in sorted(segs, key=lambda x: (x["domain"], x["start"])):
        if merged and merged[-1]["domain"] == s["domain"] \
                and merged[-1]["clusters"] == s["clusters"] and merged[-1]["end"] == s["start"]:
            merged[-1]["end"] = s["end"]
        else:
            merged.append(dict(s))
    return merged
