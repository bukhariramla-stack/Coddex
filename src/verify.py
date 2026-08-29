"""Step 5 - verification report with hard invariants, and Step 3 manifest."""
import json, os, sys, platform, hashlib, subprocess
from datetime import datetime, timezone
import swisseph as swe
import common as C

THRESH = {"planet_longitude_deg": 0.01, "angle_deg": 0.05, "solar_term_seconds": 120.0}


def pkg_versions():
    out = {}
    try:
        r = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if "==" in line:
                k, v = line.split("==", 1); out[k] = v
    except Exception as e:
        out["_error"] = str(e)
    return out


def manifest():
    ephe = os.path.join(C.ROOT, "ephe")
    files = {}
    for f in sorted(os.listdir(ephe)):
        p = os.path.join(ephe, f)
        files[f] = {"sha256": C.sha256_file(p), "bytes": os.path.getsize(p)}
    srcs = {}
    sd = os.path.join(C.ROOT, "src")
    for f in sorted(os.listdir(sd)):
        if f.endswith(".py"):
            srcs[f] = C.sha256_file(os.path.join(sd, f))
    try:
        import tzdata
        tzv = tzdata.IANA_VERSION
    except Exception:
        tzv = "unknown"
    node_v = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    iztro_v = None
    try:
        pj = json.load(open(os.path.join(C.ROOT, "js", "node_modules", "iztro", "package.json")))
        iztro_v = pj.get("version")
    except Exception:
        pass
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "node": node_v},
        "packages": pkg_versions(),
        "js_packages": {"iztro": iztro_v},
        "swiss_ephemeris": {"library_version": swe.version,
                            "ephemeris_path": ephe, "files": files,
                            "flags_used": "SEFLG_SWIEPH | SEFLG_SPEED (+ SEFLG_SIDEREAL for Jyotisha)"},
        "jpl_kernel": {"file": "de421.bsp",
                       "note": "DE440/DE441 could not be fetched: naif.jpl.nasa.gov, ssd.jpl.nasa.gov "
                               "and data.astropy.org are all blocked by this sandbox's egress policy "
                               "(HTTP 403 on CONNECT). DE421 was obtained instead and IS a genuinely "
                               "independent JPL ephemeris reached through a separate code path "
                               "(Skyfield/jplephem, not Swiss Ephemeris). For a natal date in 2000 the "
                               "DE421-vs-DE431 difference is far below every threshold used here. "
                               "This substitution is disclosed rather than silently accepted."},
        "tzdata_iana_release": tzv,
        "source_checksums": srcs,
        "conventions": C.CONV,
        "independence_disclosure": {
            "genuinely_independent": [
                "Swiss Ephemeris (compressed JPL DE431) vs JPL DE421 via Skyfield - different kernels, "
                "different code, different authors.",
                "Swiss Ephemeris swe_houses() Asc/MC vs a closed-form Asc/MC derived from Skyfield GAST "
                "and SE true obliquity - shares the Earth-rotation model, so it validates the angle "
                "derivation, not the rotation model. Disclosed as partial.",
                "Four Pillars: an in-repo derivation from JDN arithmetic + Five-Tigers/Five-Rats rules, "
                "vs lunar_python's independent implementation, vs iztro's independent implementation.",
                "Solar terms: SE Newton solve vs Skyfield/DE421 root find.",
                "Maya: Long-Count path vs direct-JDN path inside convertdate (SAME library - a "
                "consistency check, NOT independent corroboration; labelled as such).",
            ],
            "NOT_independent": [
                "py-iztro and canonical iztro run the SAME JavaScript library (py-iztro embeds it via "
                "PythonMonkey). They are ONE method. Agreement between them proves only that nothing "
                "was lost in serialisation.",
                "convertdate's two Maya paths share one epoch constant.",
            ],
        },
    }


def check(system, datum, primary_engine, primary_value, validator, validator_value,
          convention, boundary_distance, stability, threshold=None, note=None):
    if primary_value is None or validator_value is None:
        diff = None; status = "single_engine"
    else:
        try:
            diff = abs(float(primary_value) - float(validator_value))
        except (TypeError, ValueError):
            diff = 0.0 if primary_value == validator_value else None
            status = "pass" if primary_value == validator_value else "FAIL"
            return _rec(system, datum, primary_engine, primary_value, validator, validator_value,
                        diff, convention, boundary_distance, stability, status, note)
        status = "pass" if (threshold is None or diff <= threshold) else "FAIL"
    return _rec(system, datum, primary_engine, primary_value, validator, validator_value,
                diff, convention, boundary_distance, stability, status, note)


def _rec(system, datum, pe, pv, va, vv, diff, conv, bd, stab, status, note):
    if status == "FAIL":
        conf = "unavailable"
    elif stab == "sensitive":
        conf = "low"
    elif status == "single_engine":
        conf = "medium"
    elif stab == "stable (stated) / sensitive (probe)":
        conf = "medium"
    else:
        conf = "high"
    r = {"system": system, "datum": datum, "primary_engine": pe, "primary_value": pv,
         "validator": va, "validator_value": vv, "difference": diff, "convention": conv,
         "boundary_distance": bd, "uncertainty_stability": stab, "confidence": conf, "status": status}
    if note:
        r["note"] = note
    return r
