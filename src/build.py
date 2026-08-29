"""Steps 2/5/6 - boundary audit, uncertainty ensemble, verification, master dataset."""
import json, os, sys, platform, subprocess, hashlib
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import swisseph as swe
import common as C
import astro_base as A
import jyotisha as JY
import western as W
import bazi as BZ
import maya as MY
import tibetan as TB

OFFS_PRIMARY = [-60, 0, 60]
OFFS_ROBUST = [-300, 300]


def run_all(inp, off, terms):
    I = C.build_instant(inp, off)
    base = A.compute(I)
    return {"instant": I, "base": base,
            "jyotisha": JY.compute(base, I),
            "western": W.compute(base, I, inp),
            "bazi": BZ.compute(base, I, inp, terms)}


def fingerprints(r):
    """Discrete, human-meaningful outputs whose stability we test."""
    J, Wt, B = r["jyotisha"], r["western"], r["bazi"]
    f = {
        "jyotisha.lagna_sign": J["lagna"]["sign"],
        "jyotisha.lagna_nakshatra": J["lagna"]["nakshatra"],
        "jyotisha.lagna_pada": J["lagna"]["pada"],
        "jyotisha.moon_nakshatra": J["vimshottari"]["moon_nakshatra"],
        "jyotisha.mahadasha_lord_at_birth": J["vimshottari"]["mahadashas"][0]["lord"],
        "jyotisha.D9_lagna": J["vargas"]["D9_Navamsa"]["lagna_sign"],
        "jyotisha.D10_lagna": J["vargas"]["D10_Dashamsa"]["lagna_sign"],
        "western.asc_sign": Wt["angles"]["asc_sign"],
        "western.mc_sign": Wt["angles"]["mc_sign"],
        "western.sect": Wt["sect"],
        "western.fortune_sign": Wt["lots"]["Lot of Fortune"]["sign"],
        "western.fortune_house": Wt["lots"]["Lot of Fortune"]["house_whole_sign"],
        "western.spirit_sign": Wt["lots"]["Lot of Spirit"]["sign"],
        "bazi.year_pillar": B["pillars"]["year"]["stem"] + "-" + B["pillars"]["year"]["branch"],
        "bazi.month_pillar": B["pillars"]["month"]["stem"] + "-" + B["pillars"]["month"]["branch"],
        "bazi.day_pillar": B["pillars"]["day"]["stem"] + "-" + B["pillars"]["day"]["branch"],
        "bazi.hour_pillar": B["pillars"]["hour"]["stem"] + "-" + B["pillars"]["hour"]["branch"],
        "bazi.day_master": B["day_master"]["stem"],
        "bazi.strength_verdict": B["strength"]["verdict"],
    }
    for g, rec in J["grahas"].items():
        f[f"jyotisha.house.{g}"] = rec["house_whole_sign"]
        f[f"jyotisha.sign.{g}"] = rec["sign"]
        f[f"jyotisha.nakshatra.{g}"] = rec["nakshatra"]
        f[f"jyotisha.D9.{g}"] = J["vargas"]["D9_Navamsa"]["grahas"][g]["sign"]
        f[f"jyotisha.D10.{g}"] = J["vargas"]["D10_Dashamsa"]["grahas"][g]["sign"]
    for p, rec in Wt["planets"].items():
        f[f"western.house.{p}"] = rec["house_whole_sign"]
        f[f"western.sign.{p}"] = rec["sign"]
        f[f"western.dignity.{p}"] = W._dig_label(rec)
    f["jyotisha.md_boundary_shift_days"] = None  # handled separately (continuous)
    return f


def boundary_audit(r, inp, terms):
    base, J, Wt, B = r["base"], r["jyotisha"], r["western"], r["bazi"]
    items = []

    def add(system, boundary, distance, unit, time_equiv_min, changes, note=""):
        items.append({"system": system, "boundary": boundary, "distance": distance, "unit": unit,
                      "time_equivalent_minutes": time_equiv_min, "would_change": changes, "note": note})

    # Ascendant speed (deg/min) measured numerically
    I0 = C.build_instant(inp, 0); I1 = C.build_instant(inp, 60)
    a0 = A.compute(I0)["angles"]["asc_tropical"]; a1 = A.compute(I1)["angles"]["asc_tropical"]
    asc_speed = ((a1 - a0) % 360)  # deg per minute
    add("Western (tropical)", "Ascendant -> next sign (Gemini)",
        Wt["angles"]["asc_deg_to_next_sign"], "deg",
        Wt["angles"]["asc_deg_to_next_sign"] / asc_speed,
        ["Ascendant sign", "all 12 whole-sign house cusps", "Lots' house placements"])
    add("Jyotisha (sidereal)", "Lagna -> next rasi (Vrishabha)",
        J["lagna"]["deg_to_next_sign"], "deg", J["lagna"]["deg_to_next_sign"] / asc_speed,
        ["Lagna rasi", "all bhava assignments", "house lordships", "most yogas"])
    nk_span = 360.0 / 27
    lag_nk_left = nk_span - JY.nak_of(J["lagna"]["sidereal_lon"])[4]
    add("Jyotisha (sidereal)", "Lagna -> next nakshatra", lag_nk_left, "deg",
        lag_nk_left / asc_speed, ["Lagna nakshatra and pada"])
    d9_span = 30.0 / 9
    d9_left = d9_span - (J["lagna"]["sidereal_lon"] % d9_span)
    add("Jyotisha (sidereal)", "Lagna -> next D9 (Navamsa) division", d9_left, "deg",
        d9_left / asc_speed, ["D9 Navamsa Lagna and every D9 house-from-lagna"])
    d10_span = 3.0
    d10_left = d10_span - (J["lagna"]["sidereal_lon"] % d10_span)
    add("Jyotisha (sidereal)", "Lagna -> next D10 (Dashamsa) division", d10_left, "deg",
        d10_left / asc_speed, ["D10 Dashamsa Lagna and every D10 house-from-lagna"])

    # Moon nakshatra (drives the whole Vimshottari timeline)
    mn = JY.nak_of(base["bodies"]["Moon"]["sidereal_lon"])
    moon_spd = base["bodies"]["Moon"]["lon_speed"] / 1440.0  # deg per minute
    add("Jyotisha (sidereal)", "Moon -> next nakshatra (changes the entire Vimshottari sequence)",
        nk_span - mn[4], "deg", (nk_span - mn[4]) / moon_spd,
        ["Vimshottari starting lord and every dasha date"])
    add("Jyotisha (sidereal)", "Moon -> back into the previous nakshatra", mn[4], "deg",
        mn[4] / moon_spd, ["Vimshottari starting lord and every dasha date"],
        "distance BACKWARD from the current nakshatra's start")

    # Sect
    add("Western (Hellenistic)", "sunset (day/night sect flip)",
        base["sun_events"]["hours_to_sunset"] * 60, "minutes",
        base["sun_events"]["hours_to_sunset"] * 60,
        ["sect", "which planets are of the sect in favour", "triplicity rulers in sect",
         "the Lot of Fortune / Lot of Spirit formulae (they swap)"])

    # Sun sign / ingress: a DATE risk, not a time risk
    sun = base["bodies"]["Sun"]
    sun_left = 30 - (sun["tropical_lon"] % 30)
    add("Western (tropical)", "Sun -> Sagittarius ingress", sun_left, "deg",
        sun_left / (sun["lon_speed"] / 1440.0),
        ["Sun sign", "Sun's house", "dignity of the Sun", "Lot formulae inputs"],
        "NOT a birth-time risk (far beyond the stated uncertainty) but a BIRTH-DATE risk: "
        "one calendar day later and the Sun sign changes.")
    suns = sun["sidereal_lon"]
    add("Jyotisha (sidereal)", "Sun -> next rasi (Dhanu)", 30 - (suns % 30), "deg",
        (30 - (suns % 30)) / (sun["lon_speed"] / 1440.0), ["Sun's rasi and bhava"],
        "date-scale, not time-scale")

    # BaZi
    stc = B["solar_term_context"]
    add("BaZi", f"previous sectional term {stc['active_term']['name']} ({stc['active_term']['name_cn']})",
        stc["days_since_active_term"], "days", stc["days_since_active_term"] * 1440,
        ["month pillar"], "birth is AFTER this term")
    add("BaZi", f"next sectional term {stc['next_term']['name']} ({stc['next_term']['name_cn']})",
        stc["days_to_next_term"], "days", stc["days_to_next_term"] * 1440,
        ["month pillar", "Da Yun start age (forward direction)"])
    lat_dt = datetime.fromisoformat(base["solar_time"]["local_apparent_time"])
    civ_dt = datetime.fromisoformat(r["instant"]["local_iso"]).replace(tzinfo=None)
    lmt_dt = datetime.fromisoformat(base["solar_time"]["local_mean_time"])
    for lbl, t in (("local apparent solar time", lat_dt), ("civil clock time", civ_dt),
                   ("local mean solar time", lmt_dt)):
        nxt_h = ((t.hour + 1) // 2) * 2 + 1
        bnd = t.replace(minute=0, second=0, microsecond=0).replace(hour=nxt_h % 24)
        if bnd <= t:
            bnd += timedelta(hours=2)
        add("BaZi", f"two-hour branch boundary (17:00, Shen -> You) in {lbl}",
            (bnd - t).total_seconds() / 60, "minutes", (bnd - t).total_seconds() / 60,
            ["hour pillar", "hour-pillar Ten God", "Zi Wei time index"])
    add("BaZi", "23:00 late-Zi day-roll boundary",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(hours=23)
         - civ_dt).total_seconds() / 60, "minutes",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(hours=23)
         - civ_dt).total_seconds() / 60, ["day pillar", "hour stem"])
    add("BaZi", "00:00 civil-midnight day boundary",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(days=1)
         - civ_dt).total_seconds() / 60, "minutes",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(days=1)
         - civ_dt).total_seconds() / 60, ["day pillar", "hour stem"])
    lichun_next = [t for t in terms if t["name"] == "Li Chun"][0]
    add("BaZi", "Li Chun (sexagenary year boundary)",
        abs(r["instant"]["jd_ut"] - lichun_next["jd_ut"]), "days",
        abs(r["instant"]["jd_ut"] - lichun_next["jd_ut"]) * 1440, ["year pillar"],
        "birth is well after Li Chun 2000 and well before Li Chun 2001")

    # Zi Wei
    add("Zi Wei Dou Shu", "two-hour time index boundary (index 8 Shen -> index 9 You at 17:00 civil)",
        (civ_dt.replace(hour=17, minute=0, second=0, microsecond=0) - civ_dt).total_seconds() / 60,
        "minutes",
        (civ_dt.replace(hour=17, minute=0, second=0, microsecond=0) - civ_dt).total_seconds() / 60,
        ["Ming palace", "Body palace", "every palace assignment", "all 14 major star placements"])
    add("Zi Wei Dou Shu", "civil-day boundary (lunar day 廿六 -> 廿七)",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(days=1)
         - civ_dt).total_seconds() / 60, "minutes",
        (datetime.combine(civ_dt.date(), datetime.min.time()) + timedelta(days=1)
         - civ_dt).total_seconds() / 60,
        ["lunar day", "Ming palace", "all star placements"])
    add("Zi Wei Dou Shu", "leap-month ambiguity", None, None, None, [],
        "Chinese year 2000 (Geng-Chen) has NO leap month in the 10th month region; "
        "lunar date is the 26th day of the (non-leap) 10th month. fix_leap flag is therefore inert.")

    # Tibetan
    tb = TB.compute(inp)
    add("Tibetan", "Losar (Tibetan New Year) window",
        tb["gating"]["days_before_earliest_possible_next_losar"], "days",
        tb["gating"]["days_before_earliest_possible_next_losar"] * 1440,
        ["element-animal year"],
        f"{tb['gating']['days_after_latest_possible_losar']} days after the latest possible Losar "
        f"of its own year; assignment is boundary-safe against the whole window")

    # Calendar adoption
    add("Calendar", "Julian/Gregorian adoption boundary", None, None, None, [],
        "Not applicable: 2000 CE is centuries after Gregorian adoption in British India (1752). "
        "No calendar conversion was applied to the birth date.")
    return {"ascendant_speed_deg_per_minute": asc_speed, "items": items}


def main():
    inp = C.load_input()
    terms = BZ.terms_for_year(2000)
    ens = {}
    for off in OFFS_PRIMARY + OFFS_ROBUST:
        ens[off] = run_all(inp, off, terms)
    ref = ens[0]

    fps = {off: fingerprints(r) for off, r in ens.items()}
    keys = sorted(fps[0])
    stability = {}
    for k in keys:
        prim = {str(fps[o][k]) for o in OFFS_PRIMARY}
        rob = {str(fps[o][k]) for o in OFFS_PRIMARY + OFFS_ROBUST}
        stability[k] = {
            "value": fps[0][k],
            "stable_over_stated_uncertainty_pm60s": len(prim) == 1,
            "stable_over_robustness_probe_pm300s": len(rob) == 1,
            "variants": sorted(rob) if len(rob) > 1 else None,
            "classification": "stable" if len(rob) == 1 else ("stable (stated) / sensitive (probe)"
                                                              if len(prim) == 1 else "sensitive"),
        }
    n_stable = sum(1 for v in stability.values() if v["stable_over_stated_uncertainty_pm60s"])
    n_rob = sum(1 for v in stability.values() if v["stable_over_robustness_probe_pm300s"])

    # Vimshottari timeline shift under the ensemble (continuous, not discrete)
    md0 = ens[0]["jyotisha"]["vimshottari"]["mahadashas"]
    shifts = {}
    for off in OFFS_PRIMARY + OFFS_ROBUST:
        m = ens[off]["jyotisha"]["vimshottari"]["mahadashas"]
        shifts[off] = max(abs((datetime.fromisoformat(a["start"])
                               - datetime.fromisoformat(b["start"])).total_seconds())
                          for a, b in zip(m, md0)) / 86400.0
    ba = boundary_audit(ref, inp, terms)
    return inp, terms, ens, ref, stability, {"n_fingerprints": len(keys),
                                             "n_stable_stated": n_stable,
                                             "n_stable_probe": n_rob}, shifts, ba


if __name__ == "__main__":
    inp, terms, ens, ref, stab, summ, shifts, ba = main()
    print(json.dumps(summ, indent=1))
    print("sensitive under stated +/-60s:",
          [k for k, v in stab.items() if not v["stable_over_stated_uncertainty_pm60s"]])
    print("sensitive under +/-300s probe:",
          [(k, v["variants"]) for k, v in stab.items() if not v["stable_over_robustness_probe_pm300s"]])
    print("vimshottari max MD-start shift (days):", {k: round(v, 4) for k, v in shifts.items()})
    print("\nBOUNDARY AUDIT (asc speed %.5f deg/min):" % ba["ascendant_speed_deg_per_minute"])
    for it in ba["items"]:
        d = "n/a" if it["distance"] is None else f"{it['distance']:.4f} {it['unit']}"
        t = "n/a" if it["time_equivalent_minutes"] is None else f"{it['time_equivalent_minutes']:10.1f} min"
        print(f"  [{it['system']:20s}] {it['boundary'][:60]:62s} {d:22s} {t}")
