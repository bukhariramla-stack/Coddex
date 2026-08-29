"""4G - Tibetan elemental astrology, strictly gated.

Only the sexagenary element-animal YEAR is asserted, and only because the birth
date is months away from any possible Losar boundary. Mewa, Parkha and the five
personal forces are DELIBERATELY OMITTED: no validated lineage implementation or
anchor was available here, and inventing one is forbidden.
"""
from datetime import date
import common as C

ELEMENTS = ["Wood", "Fire", "Earth", "Iron", "Water"]     # Tibetan 5, in cycle order
ANIMALS = ["Mouse", "Ox", "Tiger", "Rabbit", "Dragon", "Snake",
           "Horse", "Sheep", "Monkey", "Bird", "Dog", "Pig"]
# Losar (Tibetan New Year, 1st day of the 1st Tibetan month) always falls between
# roughly 20 January and 20 March in the Gregorian year. Published Losar dates for
# the surrounding years, used ONLY as a boundary-distance sanity gate:
LOSAR_WINDOW = {"earliest_possible": "01-20", "latest_possible": "03-20"}


def compute(inp):
    n = inp["normalized"]
    y, m, d = (int(x) for x in n["civil_date"].split("-"))
    birth = date(y, m, d)

    # --- boundary gate: is the year assignment safe against ANY Losar date in the window?
    lo_e = date(y, 1, 20); lo_l = date(y, 3, 20)
    nxt_e = date(y + 1, 1, 20); nxt_l = date(y + 1, 3, 20)
    after_all = birth > lo_l
    before_all = birth < nxt_e
    safe = after_all and before_all
    days_after_latest = (birth - lo_l).days
    days_before_earliest = (nxt_e - birth).days

    # --- sexagenary year (shared with the Chinese cycle; 1984 = Wood Mouse)
    idx = (y - 1984) % 60
    elem = ELEMENTS[(idx // 2) % 5]
    animal = ANIMALS[idx % 12]
    polarity = "male (yang)" if idx % 2 == 0 else "female (yin)"
    # Rabjung: 1st Rabjung began 1027 CE
    rab_cycle = (y - 1027) // 60 + 1
    rab_year = (y - 1027) % 60 + 1

    out = {
        "gating": {
            "method": "Tibetan-year assignment is accepted only if the birth date is unambiguous "
                      "against the FULL possible Losar window, not against one looked-up date.",
            "losar_window_used": LOSAR_WINDOW,
            "birth_after_latest_possible_losar_of_its_year": after_all,
            "birth_before_earliest_possible_losar_of_next_year": before_all,
            "days_after_latest_possible_losar": days_after_latest,
            "days_before_earliest_possible_next_losar": days_before_earliest,
            "assignment_is_boundary_safe": safe,
        },
        "tibetan_year": {
            "element": elem, "animal": animal, "polarity": polarity,
            "name": f"{elem} {polarity.split()[0].capitalize()} {animal}",
            "sexagenary_index_from_1984_wood_mouse": idx,
            "rabjung_cycle": rab_cycle, "rabjung_year": rab_year,
        } if safe else None,
        "not_computed": {
            "Mewa (sme ba, 9-square)": "OMITTED - requires a lineage-specific anchor and counting "
                                       "direction that could not be validated here.",
            "Parkha (spar kha, 8 trigrams)": "OMITTED - gender-dependent counting rule and anchor "
                                             "could not be validated here.",
            "Five personal forces (srog / lus / dbang thang / klung rta / bla)":
                "OMITTED - the per-animal force tables could not be cross-checked against a second "
                "source in this environment.",
            "Annual relations and obstacle years (lo skag etc.)":
                "OMITTED - depends on the omitted Parkha/Mewa layer.",
        },
        "status": "LIMITED SYMBOLIC OVERLAY ONLY",
        "domain_votes_contributed": 0,
        "why_zero_votes": "No complete, sourced Tibetan life-domain method was computed. A single "
                          "element-animal year label cannot carry a domain grade, and a different "
                          "cultural label is not by itself evidence of independence - the Tibetan "
                          "sexagenary year is the SAME 60-year cycle as the BaZi year pillar, so "
                          "counting it as a separate culture would be double-counting one datum.",
    }
    return out
