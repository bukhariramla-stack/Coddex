"""4F - Maya calendar. Date-based only. No 'Maya zodiac personality' content."""
from convertdate import mayan, gregorian
import common as C

CORRELATION = 584283  # GMT (Goodman-Martinez-Thompson)


def compute(inp):
    n = inp["normalized"]
    y, m, d = (int(x) for x in n["civil_date"].split("-"))
    jd = gregorian.to_jd(y, m, d)
    lc = mayan.from_gregorian(y, m, d)
    back = mayan.to_gregorian(*lc)
    tz_num, tz_name = mayan.lc_to_tzolkin(*lc)
    hb_day, hb_month = mayan.lc_to_haab(*lc)
    # independent path: derive the same two rounds straight from the Julian Day Number
    tz_num2, tz_name2 = mayan.to_tzolkin(jd)
    hb_day2, hb_month2 = mayan.to_haab(jd)
    lc_jd = mayan.to_jd(*lc)
    out = {
        "correlation_constant": CORRELATION,
        "correlation_name": "GMT (Goodman-Martinez-Thompson), 584283",
        "library_correlation_constant": getattr(mayan, "CORRELATION", None),
        "source_gregorian": f"{y:04d}-{m:02d}-{d:02d}",
        "julian_day_number": jd,
        "long_count": {"baktun": lc[0], "katun": lc[1], "tun": lc[2], "uinal": lc[3], "kin": lc[4],
                       "notation": ".".join(str(x) for x in lc)},
        "tzolkin": {"number": tz_num, "day_name": tz_name, "notation": f"{tz_num} {tz_name}"},
        "haab": {"day": hb_day, "month": hb_month, "notation": f"{hb_day} {hb_month}"},
        "calendar_round": f"{tz_num} {tz_name} {hb_day} {hb_month}",
        "roundtrip_gregorian": f"{back[0]:04d}-{back[1]:02d}-{back[2]:02d}",
        "roundtrip_exact": (back == (y, m, d)),
        "long_count_to_jd": lc_jd,
        "jd_roundtrip_exact": (lc_jd == jd),
        "epoch_jd_used_by_library": mayan.EPOCH,
        "epoch_matches_gmt_584283": (mayan.EPOCH == 584283 or abs(mayan.EPOCH - 584283) < 1.0),
        "tzolkin_via_jd": f"{tz_num2} {tz_name2}",
        "haab_via_jd": f"{hb_day2} {hb_month2}",
        "two_path_agreement": (tz_num == tz_num2 and tz_name == tz_name2
                               and hb_day == hb_day2 and hb_month == hb_month2),
        "time_of_day_used": False,
        "notes": [
            "This is a calendar conversion only. It is date-based and does not use the birth time.",
            "No day-sign 'personality' meaning is asserted. Contemporary internet 'Maya zodiac' "
            "descriptions are not computed facts and are excluded entirely.",
            "Consequently this system contributes ZERO domain votes to the synthesis.",
        ],
    }
    # alternative correlations, disclosed
    alts = {}
    for name, const in (("Spinden 489384", 489384), ("GMT+2 584285", 584285)):
        shift = const - CORRELATION
        alts[name] = {"note": "shifts the Long Count by %d days relative to GMT 584283" % shift}
    out["alternative_correlations_not_applied"] = alts
    return out
