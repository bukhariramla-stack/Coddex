"""Step 6 + 8 - emit every required artefact."""
import json, os, sys
from datetime import datetime, timezone
import common as C
import pipeline
import synthesis as S
import chronology as CH
import registry as R
import western as W

AS_OF = "2026-08-29T12:00:00+05:30"
HORIZON = ("2026-01-01T00:00:00+05:30", "2036-01-01T00:00:00+05:30")
ROOT = C.ROOT


def w(name, text):
    with open(os.path.join(ROOT, name), "w") as f:
        f.write(text)
    return name


def deg(x):
    return C.dms(x)


def main():
    art = pipeline.main()
    proj = S.project(art)
    doms = S.grade(proj)
    div = S.divergence_rates(doms)
    temp = S.temperament(art, proj)
    lanes = CH.build(art, *HORIZON, range(2026, 2037))
    wins = CH.windows(lanes, *HORIZON)
    base, J, Wt, B, Z, M, T = (art["base"], art["jyotisha"], art["western"], art["bazi"],
                               art["ziwei"], art["maya"], art["tibetan"])
    inp = art["input"]; stab = art["stability"]

    # ---------------- claim ledger ----------------
    low = [p for p in proj if p["prominence"] == "low"]
    unavailable = {}
    unavailable.update({f"jyotisha: {k}": v for k, v in J["not_computed"].items()})
    unavailable.update({f"western: {k}": v for k, v in Wt["not_computed"].items()})
    unavailable.update({f"ziwei: {k}": v for k, v in Z["not_computed"].items()})
    unavailable.update({f"tibetan: {k}": v for k, v in T["not_computed"].items()})
    unavailable["maya: day-sign personality meanings"] = (
        "EXCLUDED - no named historical or living Maya source was reachable from this sandbox, so "
        "no symbolic overlay is attached to 11 Manik'. The calendar conversion stands on its own.")
    ledger = {
        "candidate_projections_generated": len(proj),
        "projections_admitted_as_material_evidence":
            sum(v["cluster_view"][c]["n_material"] for v in doms.values() for c in v["cluster_view"]),
        "projections_recorded_but_NOT_material_prominence": len(low),
        "jyotisha_yoga_rules_tested": J["yoga_audit"]["n_rules_tested"],
        "jyotisha_yoga_rules_satisfied": J["yoga_audit"]["n_satisfied"],
        "jyotisha_yoga_rules_rejected_for_no_basis": J["yoga_audit"]["n_rejected_for_no_basis"],
        "domains_dropped_to_INSUFFICIENT": [d for d, v in doms.items() if v["grade"] == "INSUFFICIENT"],
        "methods_declared_unavailable_or_not_computed": len(unavailable),
        "unavailable_detail": unavailable,
        "barnum_policy": "Any statement that would fit most people regardless of chart (e.g. 'you "
                         "have untapped potential', 'you can be both outgoing and reserved') is "
                         "excluded by construction: every sentence in FINAL_READING.md must name a "
                         "computed placement, degree, star, pillar or period. Sentences that could "
                         "not be tied to a projection in SYNTHESIS.json were deleted rather than "
                         "softened.",
        "systems_contributing_zero_domain_votes": {
            "maya": "0 votes - calendar conversion only.",
            "tibetan": "0 votes - single element-animal year, and it duplicates the BaZi year pillar.",
        },
    }

    # ---------------- SYNTHESIS.json ----------------
    syn = {
        "as_of": AS_OF,
        "primary_clusters": ["jyotisha", "western", "sinic (BaZi + Zi Wei = ONE vote)"],
        "non_voting_overlays": ["maya", "tibetan"],
        "domains": R.DOMAINS,
        "mapping_registry": {"rules": R.RULES, "house_domain": R.HOUSE_DOMAIN,
                             "house_domain_notes": R.HOUSE_DOMAIN_NOTE,
                             "palace_domain": R.PALACE_DOMAIN,
                             "palace_domain_notes": R.PALACE_DOMAIN_NOTE,
                             "ten_god_domain": R.TEN_GOD_DOMAIN,
                             "pillar_domain": R.PILLAR_DOMAIN,
                             "yoga_domain": R.YOGA_DOMAIN},
        "projections": proj,
        "domain_grades": doms,
        "divergence": div,
        "temperament": temp,
        "chronology_lanes": lanes,
        "timing_windows": wins,
        "claim_ledger": ledger,
        "grading_rules": {
            "materially_prominent": "a cluster must have at least one HIGH-prominence projection, or "
                                    "at least three MEDIUM ones. Having merely some projection is not "
                                    "evidence.",
            "direction": "a cluster asserts supportive or challenging only with >=2 concurring "
                         "material projections and a 2:1 margin. Otherwise: prominent-but-undirected.",
            "STRONG": "all three primary clusters materially prominent AND >=2 assert the same direction",
            "MODERATE": ">=2 clusters materially prominent (with or without a shared direction)",
            "WEAK": "exactly one cluster materially prominent",
            "DIVERGENT": ">=2 materially prominent clusters point in opposite directions",
            "INSUFFICIENT": "no cluster reaches material prominence",
            "timing_MODERATE": "two primary clusters independently activate the same domain",
            "timing_STRONG": "all three primary clusters activate the same domain",
            "anti_stacking": "multiple techniques inside one cluster (e.g. BaZi Da Yun + Zi Wei "
                             "decadal, or Vimshottari MD + AD) can never manufacture a convergence; "
                             "they are collapsed to that cluster's single vote before counting.",
        },
    }
    C.write_json("SYNTHESIS.json", syn)
    os.replace(os.path.join(C.OUT, "SYNTHESIS.json"), os.path.join(ROOT, "SYNTHESIS.json"))

    # ---------------- MASTER_DATASET.json ----------------
    master = {
        "schema_version": "1.0",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "original_input": inp["original_user_input"],
        "normalized_input": inp["normalized"],
        "location": inp["location"], "current_residence": inp["current_residence"],
        "conventions": art["manifest"]["conventions"],
        "uncertainty_ensemble_definition": inp["uncertainty_ensemble"],
        "raw_calculations": {
            "shared_astronomical_base": base, "jyotisha": J, "western": Wt, "bazi": B,
            "ziwei": Z, "maya": M, "tibetan": T,
            "solar_terms_2000": art["terms"],
            "profections": art["profections"], "profection_now": art["profection_now"],
            "solar_returns": art["solar_returns"], "annual_pillars": art["annual_pillars"],
        },
        "time_uncertainty_alternatives": {
            "fingerprint_stability": stab,
            "summary": art["stability_summary"],
            "vimshottari_timeline_shift_days": art["vimshottari_timeline_shift_days"],
        },
        "boundary_audit": art["boundary_audit"],
        "verification": {"invariants": art["invariants"], "rows": art["verification_rows"],
                         "failures": art["invariant_failures"]},
        "exact_timing_ranges": {"lanes": lanes, "windows": wins},
        "missing_or_excluded_methods": unavailable,
        "note": "This file contains FACTS ONLY. No prose interpretation appears here by design.",
    }
    C.write_json("MASTER_DATASET.json", master)
    os.replace(os.path.join(C.OUT, "MASTER_DATASET.json"), os.path.join(ROOT, "MASTER_DATASET.json"))
    C.write_json("CALCULATION_MANIFEST.json", art["manifest"])
    os.replace(os.path.join(C.OUT, "CALCULATION_MANIFEST.json"),
               os.path.join(ROOT, "CALCULATION_MANIFEST.json"))
    C.write_json("VERIFICATION_REPORT.json",
                 {"thresholds": {"planet_longitude_deg": 0.01, "angle_deg": 0.05,
                                 "solar_term_seconds": 120.0},
                  "invariants": art["invariants"], "rows": art["verification_rows"],
                  "failures": art["invariant_failures"],
                  "independence_disclosure": art["manifest"]["independence_disclosure"]})
    os.replace(os.path.join(C.OUT, "VERIFICATION_REPORT.json"),
               os.path.join(ROOT, "VERIFICATION_REPORT.json"))
    return art, syn, master, doms, div, temp, lanes, wins, ledger, unavailable


if __name__ == "__main__":
    r = main()
    print("SYNTHESIS.json, MASTER_DATASET.json, CALCULATION_MANIFEST.json, "
          "VERIFICATION_REPORT.json written")
    print(json.dumps(r[8], indent=1)[:1400])
