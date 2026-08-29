"""Step 7 - projection, domain grading, chronology. No prose interpretation here."""
import json, os
from datetime import datetime, timedelta
import common as C
import western as W
import registry as R

CLUSTER = {"jyotisha": "jyotisha", "western": "western", "bazi": "sinic", "ziwei": "sinic"}
POS, NEG, MIX, NEU = "supportive", "challenging", "mixed", "neutral"


def P(domain, system, prominence, polarity, confidence, basis, rule):
    return {"domain": domain, "system": system, "cluster": CLUSTER[system],
            "prominence": prominence, "polarity": polarity, "confidence": confidence,
            "basis": basis, "mapping_rule": rule}


def project(art):
    J, Wt, B, Z = art["jyotisha"], art["western"], art["bazi"], art["ziwei"]
    stab = art["stability"]
    out = []

    # ---------------- JYOTISHA ----------------
    for h, occ in J["house_occupancy"].items():
        if not occ:
            continue
        d = R.HOUSE_DOMAIN[h]
        real = [g for g in occ if g not in ("Rahu", "Ketu")]
        prom = "high" if len(occ) >= 2 else "medium"
        pols = []
        for g in occ:
            rec = J["grahas"][g]
            if g in ("Rahu", "Ketu"):
                pols.append(MIX); continue
            st = rec["dignity"]["state"]
            ben = rec["natural_benefic"]
            if st in ("exalted", "moolatrikona", "own_sign"):
                pols.append(POS)
            elif st == "debilitated":
                pols.append(NEG)
            elif rec.get("combust"):
                pols.append(NEG)
            else:
                pols.append(POS if ben is True else (NEG if ben is False else MIX))
        pol = POS if all(p == POS for p in pols) else (NEG if all(p == NEG for p in pols) else MIX)
        basis = "; ".join(
            f"{g} in {J['grahas'][g]['sign']} {C.dms(J['grahas'][g]['deg_in_sign'])} "
            f"({J['grahas'][g]['dignity']['state']}"
            + (", combust" if J['grahas'][g].get('combust') else "")
            + (", retrograde" if J['grahas'][g]['retrograde'] else "") + ")" for g in occ)
        out.append(P(d, "jyotisha", prom, pol, "high",
                     f"bhava {h} ({J['house_signs'][h]}) occupied by {', '.join(occ)}: {basis}", "JY-OCC"))

    for h in range(1, 13):
        lord = J["house_lords"][h]
        rec = J["grahas"][lord]
        d = R.HOUSE_DOMAIN[h]
        st = rec["dignity"]["state"]
        if st in ("exalted", "moolatrikona", "own_sign"):
            pol, prom = POS, "high"
        elif st == "debilitated":
            pol, prom = NEG, "medium"
        elif rec.get("combust"):
            pol, prom = NEG, "medium"
        else:
            pol, prom = MIX, "medium"
        if rec["house_whole_sign"] in (6, 8, 12) and h not in (6, 8, 12):
            pol = NEG if pol == POS else MIX if pol == MIX else NEG
            extra = f" - and it falls in the {rec['house_whole_sign']}th (dusthana), which classical " \
                    f"rule treats as weakening what it rules"
        else:
            extra = ""
        out.append(P(d, "jyotisha", prom, pol, "high",
                     f"lord of bhava {h} is {lord}, placed in {rec['sign']} "
                     f"{C.dms(rec['deg_in_sign'])}, bhava {rec['house_whole_sign']}, "
                     f"dignity={st}"
                     + (", retrograde" if rec["retrograde"] else "") + extra, "JY-LORD"))

    if stab["jyotisha.D9_lagna"]["stable_over_stated_uncertainty_pm60s"]:
        v = J["vargas"]["D9_Navamsa"]
        conf = "medium" if stab["jyotisha.D9_lagna"]["stable_over_robustness_probe_pm300s"] else "low"
        sev = [g for g, r in v["grahas"].items() if r["house_from_varga_lagna"] == 7]
        out.append(P("D4", "jyotisha", "medium", MIX, conf,
                     f"D9 Navamsa lagna {v['lagna_sign']}; 7th from D9 lagna occupied by "
                     f"{sev or 'no graha'}; Venus (karaka) in D9 {v['grahas']['Venus']['sign']} "
                     f"(house {v['grahas']['Venus']['house_from_varga_lagna']} from D9 lagna). "
                     f"D9 lagna flips to {stab['jyotisha.D9_lagna']['variants']} at +/-5 min.",
                     "JY-D9"))
    if stab["jyotisha.D10_lagna"]["stable_over_stated_uncertainty_pm60s"]:
        v = J["vargas"]["D10_Dashamsa"]
        conf = "medium" if stab["jyotisha.D10_lagna"]["stable_over_robustness_probe_pm300s"] else "low"
        tenth = [g for g, r in v["grahas"].items() if r["house_from_varga_lagna"] == 10]
        out.append(P("D2", "jyotisha", "medium", MIX, conf,
                     f"D10 Dashamsa lagna {v['lagna_sign']}; 10th from D10 lagna occupied by "
                     f"{tenth or 'no graha'}. NOTE: the D10 lagna sits only 0.65 deg (~2.4 minutes "
                     f"of birth time) from the next division and flips to "
                     f"{stab['jyotisha.D10_lagna']['variants']} at +/-5 min - the single most "
                     f"fragile datum in this chart.", "JY-D10"))

    for y in J["yogas"]:
        key = y["yoga"]
        ent = R.YOGA_DOMAIN.get(key)
        if ent is None:
            for k in R.YOGA_DOMAIN:
                if key.startswith(k):
                    ent = R.YOGA_DOMAIN[k]; break
        if ent is None:
            continue
        doms, pol, note = ent
        for d in doms:
            out.append(P(d, "jyotisha", "medium", pol, "high",
                         f"{key}: {y['rule']} SATISFIED BY: {y['basis']}"
                         + (f" [{note}]" if note else ""), "JY-YOGA"))

    out.append(P("D1", "jyotisha", "medium", NEU, "high",
                 f"Lagna {J['lagna']['sign']} {C.dms(J['lagna']['deg_in_sign'])}, nakshatra "
                 f"{J['lagna']['nakshatra']} pada {J['lagna']['pada']} (lord "
                 f"{J['lagna']['nakshatra_lord']}); Moon in {J['vimshottari']['moon_nakshatra']} "
                 f"(lord {J['vimshottari']['moon_nakshatra_lord']}). Disposition marker only - "
                 f"carries no outcome claim.", "JY-NAK"))

    # ---------------- WESTERN ----------------
    for h in range(1, 13):
        occ = Wt["houses"][h]["occupants"]
        if not occ:
            continue
        d = R.HOUSE_DOMAIN[h]
        prom = "high" if len(occ) >= 2 else "medium"
        pols = []
        for p in occ:
            rec = Wt["planets"][p]
            lbl = W._dig_label(rec)
            if lbl in ("domicile", "exaltation"):
                pols.append(POS)
            elif lbl in ("detriment", "fall"):
                pols.append(NEG)
            elif rec.get("combust"):
                pols.append(NEG)
            elif lbl.startswith("triplicity") or lbl == "own bound":
                pols.append(POS if rec["of_the_sect_in_favour"] else MIX)
            else:
                pols.append(POS if rec["of_the_sect_in_favour"] else MIX)
        pol = POS if all(x == POS for x in pols) else (NEG if all(x == NEG for x in pols) else MIX)
        basis = "; ".join(
            f"{p} in {Wt['planets'][p]['sign']} {C.dms(Wt['planets'][p]['deg_in_sign'])} "
            f"[{W._dig_label(Wt['planets'][p])}, "
            f"{'of the sect in favour' if Wt['planets'][p]['of_the_sect_in_favour'] else 'contrary to sect'}"
            + (", combust" if Wt['planets'][p].get('combust') else "")
            + (", retrograde" if Wt['planets'][p]['retrograde'] else "") + "]" for p in occ)
        out.append(P(d, "western", prom, pol, "high",
                     f"whole-sign house {h} ({Wt['houses'][h]['sign']}) occupied by {', '.join(occ)}: "
                     f"{basis}", "W-OCC"))

    for h in range(1, 13):
        lord = Wt["houses"][h]["ruler"]; rec = Wt["planets"][lord]
        lbl = W._dig_label(rec); d = R.HOUSE_DOMAIN[h]
        if lbl in ("domicile", "exaltation"):
            pol, prom = POS, "high"
        elif lbl in ("detriment", "fall"):
            pol, prom = NEG, "medium"
        else:
            pol, prom = (POS if rec["of_the_sect_in_favour"] else MIX), "medium"
        if rec["house_whole_sign"] in (6, 8, 12) and h not in (6, 8, 12):
            pol = MIX if pol == POS else pol
            ex = f" - and it is cadent/averse in the {rec['house_whole_sign']}th"
        else:
            ex = ""
        out.append(P(d, "western", prom, pol, "high",
                     f"ruler of house {h} is {lord} in {rec['sign']} {C.dms(rec['deg_in_sign'])}, "
                     f"house {rec['house_whole_sign']}, {lbl}, "
                     f"{'of the sect in favour' if rec['of_the_sect_in_favour'] else 'contrary to sect'}"
                     + (", retrograde" if rec["retrograde"] else "") + ex, "W-LORD"))

    for nm, lot in Wt["lots"].items():
        d = R.HOUSE_DOMAIN[lot["house_whole_sign"]]
        rl = Wt["planets"][lot["ruler"]]
        out.append(P(d, "western", "medium",
                     POS if W._dig_label(rl) in ("domicile", "exaltation") else MIX, "high",
                     f"{nm} at {lot['sign']} {C.dms(lot['deg_in_sign'])}, whole-sign house "
                     f"{lot['house_whole_sign']}; its ruler {lot['ruler']} is in house "
                     f"{lot['ruler_house']} ({W._dig_label(rl)}). Formula: {lot['formula']}", "W-LOT"))

    for a in Wt["aspects"]:
        if a["orb_deg"] > 3.0 or not a["whole_sign_aspect_also"]:
            continue
        if a["a"] in ("Ascendant", "MC") or a["b"] in ("Ascendant", "MC"):
            continue
        for who in (a["a"], a["b"]):
            hs = Wt["planets"][who]["house_whole_sign"]
            pol = POS if a["aspect"] in ("trine", "sextile") else (
                NEG if a["aspect"] in ("square", "opposition") else MIX)
            out.append(P(R.HOUSE_DOMAIN[hs], "western", "low", pol, "high",
                         f"{a['a']} {a['aspect']} {a['b']}, orb {a['orb_deg']:.2f} deg, "
                         f"{'applying' if a['applying'] else 'separating'}, also a whole-sign "
                         f"configuration. Polarity modifier only.", "W-ASP"))

    # ---------------- SINIC: BaZi ----------------
    cats = B["element_census"]["ten_god_category_counts"]
    tot = sum(cats.values())
    strong = B["strength"]["verdict"] == "strong"
    for cat, wgt in sorted(cats.items(), key=lambda kv: -kv[1]):
        d, gloss = R.TEN_GOD_DOMAIN[cat]
        share = wgt / tot
        prom = "high" if share >= 0.28 else ("medium" if share >= 0.15 else "low")
        if cat in ("self", "resource"):
            pol = MIX if strong else POS
            why = ("Day Master already computes as STRONG, so more support is treated as excess, "
                   "not as benefit" if strong else "supports a Day Master that needs it")
        else:
            pol = POS if strong else MIX
            why = ("a strong Day Master can carry output/wealth/officer load" if strong
                   else "load on a Day Master that is not computed as strong")
        out.append(P(d, "bazi", prom, pol, "medium",
                     f"Ten-God category '{cat}' ({gloss}) carries {wgt:.2f} of {tot:.2f} weighted "
                     f"units ({share:.0%}) across the four pillars and their hidden stems. "
                     f"Day Master {B['day_master']['stem_cn']} {B['day_master']['stem']} "
                     f"({B['day_master']['polarity']} {B['day_master']['element']}), verdict "
                     f"'{B['strength']['verdict']}' (score {B['strength']['score']:.2f}); {why}. "
                     f"SCHOOL-DEPENDENT rule set.", "BZ-TG"))
        sec = R.TEN_GOD_SECONDARY.get(cat)
        if sec and prom in ("high", "medium"):
            out.append(P(sec, "bazi", "low", pol, "medium",
                         f"secondary routing of Ten-God category '{cat}' ({wgt:.2f} units) declared "
                         f"in the registry.", "BZ-TG"))

    for pk, d in R.PILLAR_DOMAIN.items():
        p = B["pillars"][pk]
        hid = ", ".join(f"{h['stem_cn']} {h['ten_god'].split(' (')[0]} (w={h['weight']})"
                        for h in p["hidden_stems"])
        out.append(P(d, "bazi", "medium", MIX, "medium",
                     f"{pk} pillar {p['stem_cn']}{p['branch_cn']} ({p['stem']}-{p['branch']}, "
                     f"{p['branch_animal']}); stem Ten God = {p['ten_god_of_stem']}; hidden: {hid}. "
                     f"{R.PILLAR_NOTE}", "BZ-PILLAR"))

    for kind in ("clashes", "harms", "punishments", "destructions"):
        for it in B["interactions"][kind]:
            for pk in it.get("pillars", []):
                out.append(P(R.PILLAR_DOMAIN[pk], "bazi", "medium", NEG, "medium",
                             f"branch {kind[:-1]} between the {' and '.join(it['pillars'])} pillars: "
                             f"{' / '.join(it['branches'])}. Structural friction on that pillar's "
                             f"life area.", "BZ-STRUCT"))
    for it in B["interactions"]["branch_three_harmony"]:
        out.append(P("D1", "bazi", "low", MIX, "medium",
                     f"{'complete' if it.get('complete') else 'half'} three-harmony "
                     f"{'/'.join(it['branches'])} -> {it['element']}. Transformation NOT asserted.",
                     "BZ-STRUCT"))

    # ---------------- SINIC: Zi Wei ----------------
    for pal in Z["chart"]["palaces"]:
        d = R.PALACE_DOMAIN[pal["name"]]
        if not pal["majorStars"]:
            out.append(P(d, "ziwei", "low", NEU, "medium",
                         f"palace {pal['name']} ({pal['heavenlyStem']}{pal['earthlyBranch']}) has no "
                         f"major star. Per the registry this is NOT read as negative: the palace "
                         f"borrows from its opposite. Minor stars present: "
                         f"{[s['name'] for s in pal['minorStars']] or 'none'}.", "ZW-EMPTY"))
            continue
        for s in pal["majorStars"]:
            cls, base_pol = R.ZW_STAR_CLASS[s["name"]]
            prom = R.BRIGHTNESS_PROMINENCE.get(s["brightness"], "medium")
            pol = R.SIHUA_POLARITY[s["mutagen"]] if s.get("mutagen") else base_pol
            if s.get("mutagen") == "忌":
                pol = NEG
            out.append(P(d, "ziwei", prom, pol, "medium",
                         f"{s['name']} ({s.get('name_en')}) in palace {pal['name']} "
                         f"({pal['heavenlyStem']}{pal['earthlyBranch']}), brightness "
                         f"{s['brightness']}"
                         + (f", natal 四化 {s['mutagen']}" if s.get("mutagen") else "")
                         + f". Star class: {cls}."
                         + (" [BODY PALACE]" if pal["isBodyPalace"] else ""), "ZW-MAJOR"))
        for s in pal["minorStars"]:
            if s.get("mutagen"):
                out.append(P(d, "ziwei", "low", R.SIHUA_POLARITY[s["mutagen"]], "medium",
                             f"minor star {s['name']} carries 四化 {s['mutagen']} in palace "
                             f"{pal['name']}.", "ZW-SIHUA"))
    return out


MATERIAL = {"high", "medium"}


def _cluster_view(ps):
    """How one cluster reads one domain: is it MATERIALLY prominent, and does it point anywhere?"""
    mat = [p for p in ps if p["prominence"] in MATERIAL]
    high = [p for p in mat if p["prominence"] == "high"]
    # A cluster speaks MATERIALLY only with a high-prominence projection, or >=3 medium ones.
    # Merely having some projection is not evidence - silence and faint signal are not the same
    # thing as a theme.
    material = bool(high) or len(mat) >= 3
    pos = sum(1 for p in mat if p["polarity"] == POS)
    neg = sum(1 for p in mat if p["polarity"] == NEG)
    mix = sum(1 for p in mat if p["polarity"] == MIX)
    neu = sum(1 for p in mat if p["polarity"] == NEU)
    # A direction needs at least two concurring projections AND a 2:1 margin.
    if pos >= 2 and pos >= 2 * max(neg, 1):
        direction = POS
    elif neg >= 2 and neg >= 2 * max(pos, 1):
        direction = NEG
    else:
        direction = None
    return {"materially_prominent": material,
            "n_high_prominence": len(high), "n_material": len(mat), "n_total": len(ps),
            "direction": direction,
            "counts": {"supportive": pos, "challenging": neg, "mixed": mix, "neutral": neu},
            "direction_rule": "a cluster asserts a direction only with >=2 concurring material "
                              "projections and a 2:1 margin over the opposite polarity; otherwise "
                              "it is recorded as prominent-but-undirected"}


def grade(projections):
    doms = {}
    for d in R.DOMAINS:
        ps = [p for p in projections if p["domain"] == d]
        by_cluster = {}
        for p in ps:
            by_cluster.setdefault(p["cluster"], []).append(p)
        view = {c: _cluster_view(v) for c, v in by_cluster.items()}
        prominent = sorted([c for c, v in view.items() if v["materially_prominent"]])
        dirs = {c: view[c]["direction"] for c in prominent if view[c]["direction"]}
        conflicting = (POS in dirs.values() and NEG in dirs.values())
        agreed = (len(set(dirs.values())) == 1 and len(dirs) >= 2) if dirs else False

        if conflicting:
            g = "DIVERGENT"
            why = ("at least two materially-prominent clusters point in OPPOSITE directions: "
                   + "; ".join(f"{c} -> {dirs[c]}" for c in dirs))
        elif len(prominent) == 3 and agreed:
            g = "STRONG"
            why = ("all three primary clusters are materially prominent AND at least two assert the "
                   "same direction (" + list(set(dirs.values()))[0] + ")")
        elif len(prominent) >= 2 and agreed:
            g = "MODERATE"
            why = (f"{len(prominent)} primary clusters materially prominent, with a shared direction "
                   f"({list(set(dirs.values()))[0]})")
        elif len(prominent) >= 2:
            g = "MODERATE"
            why = ("prominence converges across %d clusters, but NO cluster pair asserts a shared "
                   "direction. This is agreement that the area MATTERS, not agreement about how it "
                   "goes. It is deliberately NOT graded STRONG." % len(prominent))
        elif len(prominent) == 1:
            g = "WEAK"
            why = ("only %s is materially prominent here. The silence of the other two clusters is "
                   "NOT agreement." % prominent[0])
        else:
            g = "INSUFFICIENT"
            why = ("no cluster reaches material prominence (no high-prominence projection and fewer "
                   "than three medium ones anywhere).")

        doms[d] = {"label": R.DOMAINS[d], "grade": g, "grade_reason": why,
                   "clusters_materially_prominent": prominent,
                   "clusters_with_any_projection": sorted(by_cluster),
                   "cluster_view": view, "n_projections": len(ps),
                   "prominence_high": sum(1 for p in ps if p["prominence"] == "high"),
                   "sufficient_evidence": len(prominent) >= 1,
                   "projections": ps}
    return doms


def divergence_rates(doms):
    div = [d for d, v in doms.items() if v["grade"] == "DIVERGENT"]
    suff = [d for d, v in doms.items() if v["sufficient_evidence"]]
    return {"divergent_domains": div,
            "over_all_nine_domains": f"{len(div)}/9 = {len(div)/9:.0%}",
            "over_domains_with_sufficient_evidence":
                (f"{len(div)}/{len(suff)} = {len(div)/len(suff):.0%}" if suff else "0/0"),
            "domains_with_sufficient_evidence": suff,
            "domains_without_sufficient_evidence": [d for d in doms if d not in suff]}


def temperament(art, projections):
    J, Wt, B, Z = art["jyotisha"], art["western"], art["bazi"], art["ziwei"]
    ax = {"T1": "Leadership / visibility", "T2": "Drive / initiative", "T3": "Nurturing / service",
          "T4": "Intellect / craft", "T5": "Adaptability", "T6": "Discipline / structure"}
    ev = {k: [] for k in ax}

    def add(k, system, val, basis):
        ev[k].append({"system": system, "cluster": CLUSTER[system], "reading": val, "basis": basis})

    sun = J["grahas"]["Sun"]; mars = J["grahas"]["Mars"]; sat = J["grahas"]["Saturn"]
    merc = J["grahas"]["Mercury"]; moon = J["grahas"]["Moon"]
    add("T1", "jyotisha", "muted-to-mixed",
        f"Sun in bhava {sun['house_whole_sign']} ({sun['sign']}), dignity {sun['dignity']['state']}; "
        f"lord of bhava 5. Not in a kendra.")
    add("T2", "jyotisha", "high",
        f"Mars (Lagna lord AND 8th lord) in bhava {mars['house_whole_sign']} conjunct the Moon in "
        f"{mars['sign']}; Chandra-Mangala present.")
    add("T3", "jyotisha", "high",
        f"Moon in bhava 6 ({moon['sign']}, {moon['nakshatra']}) - the service/daily-work bhava; "
        f"Moon is 4th lord.")
    add("T4", "jyotisha", "high",
        f"Mercury in bhava {merc['house_whole_sign']} ({merc['sign']}, {merc['nakshatra']}), not "
        f"combust (Sun separation {merc['sun_separation_deg']:.2f} deg > {merc['combustion_orb_used_deg']} "
        f"deg orb); Mercury is 3rd and 6th lord.")
    add("T5", "jyotisha", "mixed",
        f"Moon and Mercury both in dual/common signs (Kanya, Tula is cardinal) - Moon and Mars in "
        f"Kanya, a dual sign; Lagna Mesha is cardinal.")
    add("T6", "jyotisha", "high",
        f"Saturn in bhava {sat['house_whole_sign']} ({sat['sign']}), retrograde, with Jupiter; "
        f"Saturn is 10th and 11th lord.")

    wsun = Wt["planets"]["Sun"]; wsat = Wt["planets"]["Saturn"]; wmars = Wt["planets"]["Mars"]
    wmer = Wt["planets"]["Mercury"]; wmoon = Wt["planets"]["Moon"]; wjup = Wt["planets"]["Jupiter"]
    add("T1", "western", "mixed",
        f"Sun in house {wsun['house_whole_sign']} ({wsun['sign']} "
        f"{C.dms(wsun['deg_in_sign'])}), {W._dig_label(wsun)}, of the sect in favour in a day chart; "
        f"opposed by Saturn (orb 2.11 deg, separating).")
    add("T2", "western", "mixed-to-strained",
        f"Mars in {wmars['sign']} - {W._dig_label(wmars)} - house {wmars['house_whole_sign']}, "
        f"contrary to sect in a day chart, and square Venus (orb 0.65 deg, applying).")
    add("T3", "western", "medium",
        f"Moon in house {wmoon['house_whole_sign']} ({wmoon['sign']}), {W._dig_label(wmoon)}, "
        f"contrary to sect by day; trine Jupiter (orb 1.68 deg, applying) and trine the MC "
        f"(orb 0.23 deg).")
    add("T4", "western", "high",
        f"Mercury in {wmer['sign']} {C.dms(wmer['deg_in_sign'])}, {W._dig_label(wmer)}, "
        f"{wmer['mercury_phase']} so of the sect in favour by day; sextile Venus (orb 1.54 deg); "
        f"opposite the Ascendant (orb 2.66 deg, applying).")
    add("T5", "western", "medium",
        f"Ascendant {Wt['angles']['asc_sign']} (fixed) with Saturn in the 1st; Mercury opposite "
        f"the Ascendant. Fixity plus a mercurial counterweight.")
    add("T6", "western", "high",
        f"Saturn in house 1 ({wsat['sign']} {C.dms(wsat['deg_in_sign'])}), {W._dig_label(wsat)}, "
        f"retrograde, of the sect in favour in a day chart, opposite the Sun.")

    dm = B["day_master"]; cats = B["element_census"]["ten_god_category_counts"]
    add("T1", "bazi", "structural rather than frontal",
        f"officer category (官杀) {cats.get('officer',0):.2f} units; Day Master "
        f"{dm['stem_cn']} {dm['stem']} is {dm['polarity']} {dm['element']}.")
    add("T2", "bazi", "medium",
        f"self category (比劫) {cats.get('self',0):.2f} units; strength verdict "
        f"'{B['strength']['verdict']}' with the Day Master in season ({B['strength']['seasonal_state']}).")
    add("T4", "bazi", "high",
        f"resource category (印) {cats.get('resource',0):.2f} units - the single largest category, "
        f"driven by two 庚 Geng stems (year and hour).")
    add("T5", "bazi", "high",
        f"Day Master is yin Water (癸) - the most adaptive of the ten stems by classical "
        f"description; month branch 亥 Hai is also Water.")
    add("T6", "bazi", "medium",
        f"officer/structure category {cats.get('officer',0):.2f} units, mostly hidden 戊 in 辰 and 申 "
        f"rather than exposed on a stem.")
    add("T3", "bazi", "low-to-medium",
        f"output category (食伤) {cats.get('output',0):.2f} units - the smallest category in the chart.")

    pal = {p["name"]: p for p in Z["chart"]["palaces"]}
    ming = pal["命宫"]; guan = pal["官禄"]
    add("T1", "ziwei", "mixed",
        f"命宫 in {ming['heavenlyStem']}{ming['earthlyBranch']} with "
        f"{', '.join(s['name']+s['brightness'] for s in ming['majorStars'])} - a 廉贞/破军 Ming, "
        f"both at low brightness (平/陷).")
    add("T2", "ziwei", "high",
        f"body palace is 官禄 with 武曲{[s['brightness'] for s in guan['majorStars'] if s['name']=='武曲'][0]}"
        f"化权 and 贪狼{[s['brightness'] for s in guan['majorStars'] if s['name']=='贪狼'][0]}.")
    add("T6", "ziwei", "high",
        f"武曲 (execution/metal) at 庙 with 化权 in the career palace.")
    add("T4", "ziwei", "medium",
        f"命主 {Z['chart']['soul']} / 身主 {Z['chart']['body']} (both literary stars); "
        f"文昌 and 文曲 are placed in 兄弟 and 子女 respectively, not in 命宫.")
    add("T5", "ziwei", "high",
        f"破军 in 命宫 - the breaking-and-rebuilding star; 贪狼 in the body palace.")

    tb = art["tibetan"]; my = art["maya"]
    overlay = [
        {"system": "tibetan", "status": "ATTRIBUTED SYMBOLISM - NOT COMPUTED TEMPERAMENT",
         "content": f"Tibetan sexagenary year: {tb['tibetan_year']['name']} "
                    f"(17th Rabjung, year {tb['tibetan_year']['rabjung_year']}).",
         "weight": "may corroborate or dissent only; can never upgrade a domain grade. Note this is "
                   "the SAME 60-year cycle as the BaZi year pillar 庚辰, so it is not new evidence."},
        {"system": "maya", "status": "CALENDAR CONVERSION ONLY - NO MEANING ASSERTED",
         "content": f"Long Count {my['long_count']['notation']}, Calendar Round "
                    f"{my['calendar_round']}.",
         "weight": "zero. No day-sign personality reading is offered, because no verifiable source "
                   "for one was available."},
    ]
    return {"axes": ax, "evidence": ev, "attributed_overlay": overlay}
