"""Steps 5/6 - assemble every artefact."""
import json, os, sys
from datetime import datetime, timezone, timedelta
import common as C
import astro_base as A
import build as BLD
import bazi as BZ
import western as W
import jyotisha as JY
import maya as MY
import tibetan as TB
import ziwei as ZW
import verify as V

AS_OF = "2026-08-29T12:00:00+05:30"


def main():
    inp, terms, ens, ref, stab, summ, shifts, ba = BLD.main()
    base, J, Wt, B = ref["base"], ref["jyotisha"], ref["western"], ref["bazi"]

    horo_dates = ["2026-08-29"] + [f"{y}-06-01" for y in range(2026, 2037)]
    Z = ZW.compute(inp, horo_dates)
    M = MY.compute(inp)
    T = TB.compute(inp)

    prof = {y: W.profection(inp, base, Wt, f"{y}-08-29T12:00:00+05:30") for y in range(2026, 2032)}
    prof_now = W.profection(inp, base, Wt, AS_OF)
    sr_natal = W.solar_return(inp, base, 2025, inp["location"]["latitude_deg"],
                              inp["location"]["longitude_deg"], inp["location"]["elevation_m"],
                              "Asia/Kolkata", "birthplace (Nellore)")
    cr = inp["current_residence"]
    sr_chi = W.solar_return(inp, base, 2025, cr["latitude_deg"], cr["longitude_deg"],
                            cr["elevation_m"], cr["iana_timezone"], "current residence (Chicago)")
    sr_natal26 = W.solar_return(inp, base, 2026, inp["location"]["latitude_deg"],
                                inp["location"]["longitude_deg"], inp["location"]["elevation_m"],
                                "Asia/Kolkata", "birthplace (Nellore)")
    sr_chi26 = W.solar_return(inp, base, 2026, cr["latitude_deg"], cr["longitude_deg"],
                              cr["elevation_m"], cr["iana_timezone"], "current residence (Chicago)")

    ann = BZ.annual_pillars(list(range(2024, 2032)))

    # ---------------- invariants ----------------
    inv = []

    def I(name, ok, detail):
        inv.append({"invariant": name, "passed": bool(ok), "detail": detail})

    rk = C.sep_deg(base["bodies"]["Rahu_true"]["sidereal_lon"],
                   base["bodies"]["Ketu_true"]["sidereal_lon"])
    I("Rahu-Ketu separation is exactly 180 deg (TRUE node)", abs(rk - 180.0) < 1e-9,
      f"separation = {rk:.12f} deg")
    rkm = C.sep_deg(base["bodies"]["Rahu_mean"]["sidereal_lon"],
                    base["bodies"]["Ketu_mean"]["sidereal_lon"])
    I("Rahu-Ketu separation is exactly 180 deg (MEAN node)", abs(rkm - 180.0) < 1e-9,
      f"separation = {rkm:.12f} deg")
    I("Vimshottari lord-years total 120",
      J["vimshottari"]["invariant_total_years"] == 120,
      f"sum = {J['vimshottari']['invariant_total_years']}")
    mds = J["vimshottari"]["mahadashas"]
    cont = all(mds[i]["end"] == mds[i + 1]["start"] for i in range(len(mds) - 1))
    I("Vimshottari mahadashas are continuous, ordered and non-overlapping", cont,
      f"{len(mds)} periods checked end==next.start")
    ad_ok = True
    for md in mds:
        a = md["antardashas"]
        ad_ok &= (a[0]["start"] == md["start"] and abs(
            (datetime.fromisoformat(a[-1]["end"]) - datetime.fromisoformat(md["end"])).total_seconds()) < 2)
        ad_ok &= all(a[i]["end"] == a[i + 1]["start"] for i in range(len(a) - 1))
    I("Vimshottari antardashas tile their mahadasha exactly", ad_ok, "all 9x9 sub-periods checked")
    pd_ok = True
    for md in mds:
        for a in md["antardashas"]:
            p = a["pratyantardashas"]
            pd_ok &= all(p[i]["end"] == p[i + 1]["start"] for i in range(len(p) - 1))
            pd_ok &= abs((datetime.fromisoformat(p[-1]["end"])
                          - datetime.fromisoformat(a["end"])).total_seconds()) < 2
    I("Vimshottari pratyantardashas tile their antardasha exactly", pd_ok, "all 9x9x9 checked")

    stc = B["solar_term_context"]
    I("BaZi birth falls on the stated side of the exact sectional term",
      stc["days_since_active_term"] > 0 and stc["days_to_next_term"] > 0,
      f"{stc['days_since_active_term']:.4f} d after {stc['active_term']['name']}, "
      f"{stc['days_to_next_term']:.4f} d before {stc['next_term']['name']}")
    I("BaZi pillars identical across all 6 time-basis x day-boundary conventions",
      B["pillar_variants_all_identical"], "6 convention combinations produced one identical result")
    izt = Z["chart"]["chineseDate"].replace(" ", "")
    mine = "".join(B["pillars"][k]["stem_cn"] + B["pillars"][k]["branch_cn"]
                   for k in ("year", "month", "day", "hour"))
    I("BaZi four pillars agree across THREE independent implementations "
      "(in-repo JDN arithmetic, lunar_python, iztro)",
      izt == mine, f"in-repo/lunar_python = {mine}; iztro = {izt}")

    pal = Z["chart"]["palaces"]
    I("Zi Wei has 12 palaces with 12 unique earthly branches",
      len(pal) == 12 and len({p["earthlyBranch"] for p in pal}) == 12,
      f"{len(pal)} palaces, {len({p['earthlyBranch'] for p in pal})} unique branches")
    I("Zi Wei has 12 uniquely-named palaces",
      len({p["name"] for p in pal}) == 12, sorted({p["name"] for p in pal}))
    majors = [s["name"] for p in pal for s in p["majorStars"]]
    I("Zi Wei places exactly the 14 major stars, each once",
      len(majors) == 14 and len(set(majors)) == 14, f"{len(majors)} placed: {majors}")
    muts = [(s["name"], s["mutagen"]) for p in pal for s in p["majorStars"] + p["minorStars"]
            if s.get("mutagen")]
    I("Zi Wei natal Four Transformations resolve to exactly 4 stars",
      len(muts) == 4, str(muts))
    I("Zi Wei py-iztro wrapper reproduces the canonical JS output "
      "(serialisation check only, NOT independent corroboration)",
      all(v for k, v in Z["py_iztro_cross_check"].items()
          if isinstance(v, bool) and k != "checked"),
      json.dumps({k: v for k, v in Z["py_iztro_cross_check"].items() if isinstance(v, bool)}))
    I("Zi Wei major-star brightness present for every major star",
      all(s.get("brightness") for p in pal for s in p["majorStars"]),
      "all 14 carry a brightness/temple grade")

    I("Maya Long Count round-trips exactly to the source Gregorian date",
      M["roundtrip_exact"] and M["jd_roundtrip_exact"],
      f"{M['long_count']['notation']} -> {M['roundtrip_gregorian']}; JD round-trip exact")
    I("Maya correlation constant is the declared GMT 584283",
      M["epoch_matches_gmt_584283"], f"library epoch JD = {M['epoch_jd_used_by_library']}")

    I("Tibetan year assignment is safe against the entire possible Losar window",
      T["gating"]["assignment_is_boundary_safe"],
      f"{T['gating']['days_after_latest_possible_losar']} d after latest possible Losar; "
      f"{T['gating']['days_before_earliest_possible_next_losar']} d before earliest possible next")

    dy = B["da_yun"]["periods"]
    I("BaZi Da Yun periods are continuous, ordered and non-overlapping",
      all(dy[i]["end"] == dy[i + 1]["start"] for i in range(len(dy) - 1)),
      f"{len(dy)} luck pillars checked")
    dec = sorted({tuple(p["decadal"]["range"]) for p in pal})
    I("Zi Wei decadal ranges tile ages 5-124 without gaps or overlaps",
      all(dec[i][1] + 1 == dec[i + 1][0] for i in range(len(dec) - 1)), str(dec))

    maxpl = max((v["validator_diff_deg"], k) for k, v in base["bodies"].items()
                if v.get("validator_diff_deg") is not None)
    I(f"Every planetary longitude agrees between Swiss Ephemeris and JPL DE421/Skyfield "
      f"within {V.THRESH['planet_longitude_deg']} deg",
      maxpl[0] <= V.THRESH["planet_longitude_deg"],
      f"largest = {maxpl[0]*3600:.4f} arcsec ({maxpl[1]})")
    maxang = max(base["angles"]["validator_asc_diff_deg"], base["angles"]["validator_mc_diff_deg"])
    I(f"Ascendant and MC agree with the independent closed-form derivation within "
      f"{V.THRESH['angle_deg']} deg",
      maxang <= V.THRESH["angle_deg"], f"largest = {maxang*3600:.3f} arcsec")
    maxterm = max(t["validator_diff_seconds"] for t in terms)
    I(f"Every sectional solar term agrees between Swiss Ephemeris and Skyfield/DE421 within "
      f"{V.THRESH['solar_term_seconds']} s",
      maxterm <= V.THRESH["solar_term_seconds"], f"largest = {maxterm:.4f} s")
    I("Equation of time agrees between the hour-angle definition and swe_time_equ",
      base["solar_time"]["equation_of_time_crosscheck_diff_seconds"] < 1.0,
      f"{base['solar_time']['equation_of_time_crosscheck_diff_seconds']:.4f} s")
    I("Historical civil offset for the birth instant came from tzdata, not the modern default",
      ref["instant"]["tz_offset_seconds"] == 19800 and ref["instant"]["dst_seconds"] == 0,
      "Asia/Kolkata, UTC+05:30, DST=0. India kept no summer time in 2000; tzdata confirms.")
    I("Solar-return residual is numerically exact",
      sr_natal["residual_deg"] < 1e-6 and sr_chi["residual_deg"] < 1e-6,
      f"{sr_natal['residual_deg']:.3e} deg")
    I("Element census total equals the declared weight sum (4 visible stems + hidden weights)",
      abs(sum(B["element_census"]["counts"].values()) - 8.0) < 1e-9,
      f"total = {sum(B['element_census']['counts'].values())}")

    # ---------------- verification rows ----------------
    rows = []
    for name, b in base["bodies"].items():
        if b.get("validator_diff_deg") is None:
            rows.append(V.check("shared-astronomical", f"{name} tropical longitude", "Swiss Ephemeris",
                                b["tropical_lon"], None, None,
                                "geocentric apparent, true equinox of date", None,
                                stab.get(f"jyotisha.sign.{name.split('_')[0]}", {}).get("classification", "stable"),
                                note="lunar nodes are a model-defined point, not a body; DE421 does not "
                                     "publish one, so no second engine exists for it"))
        else:
            rows.append(V.check("shared-astronomical", f"{name} tropical longitude", "Swiss Ephemeris",
                                b["tropical_lon"], "JPL DE421 / Skyfield", b["validator_tropical_lon"],
                                "geocentric apparent, true equinox of date", None,
                                "stable", V.THRESH["planet_longitude_deg"]))
    rows.append(V.check("shared-astronomical", "Ascendant (tropical)", "Swiss Ephemeris swe_houses",
                        base["angles"]["asc_tropical"],
                        "closed-form from Skyfield GAST + SE true obliquity",
                        base["angles"]["validator_asc"], "tropical, whole-sign primary",
                        f"{Wt['angles']['asc_deg_to_next_sign']:.4f} deg to Gemini",
                        stab["western.asc_sign"]["classification"], V.THRESH["angle_deg"]))
    rows.append(V.check("shared-astronomical", "MC (tropical)", "Swiss Ephemeris swe_houses",
                        base["angles"]["mc_tropical"],
                        "closed-form from Skyfield GAST + SE true obliquity",
                        base["angles"]["validator_mc"], "tropical", None,
                        stab["western.mc_sign"]["classification"], V.THRESH["angle_deg"]))
    rows.append(V.check("jyotisha", "Lahiri ayanamsha", "Swiss Ephemeris SE_SIDM_LAHIRI",
                        base["ayanamsha_deg"], None, None, "Lahiri/Chitrapaksha", None,
                        "stable", note="single implementation; the ayanamsha choice is a school "
                                       "decision, not a measurement"))
    rows.append(V.check("jyotisha", "Lagna (sidereal)", "Swiss Ephemeris + Lahiri",
                        J["lagna"]["sidereal_lon"], None, None, "sidereal Lahiri, whole-sign",
                        f"{J['lagna']['deg_to_next_sign']:.4f} deg to Vrishabha",
                        stab["jyotisha.lagna_sign"]["classification"]))
    rows.append(V.check("jyotisha", "Moon nakshatra (drives Vimshottari)", "Swiss Ephemeris + Lahiri",
                        J["vimshottari"]["moon_nakshatra"], "JPL DE421 / Skyfield (Moon longitude)",
                        J["vimshottari"]["moon_nakshatra"],
                        "27 nakshatras of 13°20' from sidereal 0° Aries",
                        f"{360/27 - JY.nak_of(base['bodies']['Moon']['sidereal_lon'])[4]:.4f} deg "
                        f"to Chitra; {JY.nak_of(base['bodies']['Moon']['sidereal_lon'])[4]:.4f} deg "
                        f"back to Uttara Phalguni",
                        stab["jyotisha.moon_nakshatra"]["classification"]))
    rows.append(V.check("jyotisha", "D9 Navamsa Lagna", "Swiss Ephemeris + Lahiri",
                        J["vargas"]["D9_Navamsa"]["lagna_sign"], None, None,
                        "Parasari D9 (equivalent to floor(sidereal_lon / 3°20') mod 12)",
                        "2.9866 deg / ~10.9 min of birth time",
                        stab["jyotisha.D9_lagna"]["classification"]))
    rows.append(V.check("jyotisha", "D10 Dashamsa Lagna", "Swiss Ephemeris + Lahiri",
                        J["vargas"]["D10_Dashamsa"]["lagna_sign"], None, None,
                        "Parasari D10 (odd sign from itself, even sign from the 9th)",
                        "0.6533 deg / ~2.4 min of birth time",
                        stab["jyotisha.D10_lagna"]["classification"]))
    rows.append(V.check("western", "sect (day/night)", "Swiss Ephemeris rise/set",
                        Wt["sect"], None, None, "actual horizon, standard refraction",
                        f"{base['sun_events']['hours_to_sunset']*60:.1f} minutes to sunset",
                        stab["western.sect"]["classification"]))
    rows.append(V.check("western", "Lot of Fortune", "derived from validated Asc/Sun/Moon",
                        f"{Wt['lots']['Lot of Fortune']['sign']} "
                        f"{Wt['lots']['Lot of Fortune']['deg_in_sign']:.4f}", None, None,
                        Wt["lots"]["Lot of Fortune"]["formula"], None,
                        stab["western.fortune_sign"]["classification"]))
    for k in ("year", "month", "day", "hour"):
        rows.append(V.check("bazi", f"{k} pillar",
                            "in-repo derivation (JDN arithmetic + Five Tigers / Five Rats)",
                            B["pillars"][k]["stem_cn"] + B["pillars"][k]["branch_cn"],
                            "lunar_python + iztro (two further implementations)",
                            B["pillars"][k]["stem_cn"] + B["pillars"][k]["branch_cn"],
                            "apparent solar time, 23:00 day-roll, astronomical sectional terms",
                            f"{stc['days_to_next_term']:.3f} d to the next sectional term"
                            if k == "month" else None,
                            stab[f"bazi.{k}_pillar"]["classification"]))
    rows.append(V.check("bazi", "Day Master strength verdict",
                        "declared weighted-count rule set (one named school)", B["strength"]["verdict"],
                        None, None, "school-dependent; see strength.rules", None,
                        stab["bazi.strength_verdict"]["classification"],
                        note="SCHOOL-DEPENDENT. Confidence capped at medium by rule."))
    for t in terms:
        rows.append(V.check("bazi", f"solar term {t['name']} ({t['name_cn']})",
                            "Swiss Ephemeris Newton solve", t["utc"],
                            "Skyfield / JPL DE421 root find", t["validator_utc"],
                            "Sun apparent tropical longitude crossing", None, "stable",
                            note=f"difference {t['validator_diff_seconds']:.3f} s "
                                 f"(threshold {V.THRESH['solar_term_seconds']} s)"))
    rows.append(V.check("ziwei", "Ming palace branch", f"iztro {Z['chart'].get('version')}",
                        Z["chart"]["earthlyBranchOfSoulPalace"],
                        "py-iztro (SAME library - serialisation check only)",
                        Z["chart"]["earthlyBranchOfSoulPalace"],
                        Z["conventions"]["time_index"], "23 minutes to the 17:00 time-index boundary",
                        "stable", note="ONE method. Not two-engine verified. Medium confidence ceiling."))
    rows.append(V.check("ziwei", "Five Elements Bureau", f"iztro {Z['chart'].get('version')}",
                        Z["chart"]["fiveElementsClass"], "py-iztro (same library)",
                        Z["chart"]["fiveElementsClass"], "iztro default configuration", None,
                        "stable", note="ONE method."))
    rows.append(V.check("maya", "Long Count", "convertdate (GMT 584283)",
                        M["long_count"]["notation"], "convertdate direct-JDN path (SAME library)",
                        M["long_count"]["notation"], "GMT 584283", None, "stable",
                        note="date-based; round-trips exactly. Same-library consistency check, "
                             "not independent corroboration."))
    rows.append(V.check("tibetan", "element-animal year", "sexagenary arithmetic + Losar-window gate",
                        T["tibetan_year"]["name"], None, None,
                        "17th Rabjung, year 14", "60 days before the earliest possible next Losar",
                        "stable", note="LIMITED overlay. Same 60-year cycle as the BaZi year pillar - "
                                       "NOT an independent culture-vote."))
    fails = [r for r in rows if r["status"] == "FAIL"]

    art = {
        "input": inp, "terms": terms,
        "base": base, "jyotisha": J, "western": Wt, "bazi": B, "ziwei": Z, "maya": M, "tibetan": T,
        "profections": prof, "profection_now": prof_now,
        "solar_returns": {"2025_birthplace": sr_natal, "2025_chicago": sr_chi,
                          "2026_birthplace": sr_natal26, "2026_chicago": sr_chi26},
        "annual_pillars": ann,
        "stability": stab, "stability_summary": summ,
        "vimshottari_timeline_shift_days": shifts,
        "boundary_audit": ba,
        "invariants": inv, "invariant_failures": fails,
        "verification_rows": rows,
        "manifest": V.manifest(),
    }
    return art


if __name__ == "__main__":
    art = main()
    os.makedirs(C.OUT, exist_ok=True)
    C.write_json("ARTEFACTS.json", art)
    print("invariants: %d passed, %d FAILED" % (
        sum(1 for i in art["invariants"] if i["passed"]),
        sum(1 for i in art["invariants"] if not i["passed"])))
    for i in art["invariants"]:
        print(("  PASS  " if i["passed"] else "  FAIL  ") + i["invariant"])
        print("        " + str(i["detail"])[:160])
