"""4E - Zi Wei Dou Shu via canonical iztro (JS) with a py-iztro serialisation cross-check."""
import json, os, subprocess, sys
import common as C

JSDIR = os.path.join(C.ROOT, "js")
TIME_INDEX_TABLE = {  # iztro timeIndex -> (label, civil hour range)
    0: ("early Zi (早子)", "00:00-00:59"), 1: ("Chou", "01:00-02:59"), 2: ("Yin", "03:00-04:59"),
    3: ("Mao", "05:00-06:59"), 4: ("Chen", "07:00-08:59"), 5: ("Si", "09:00-10:59"),
    6: ("Wu", "11:00-12:59"), 7: ("Wei", "13:00-14:59"), 8: ("Shen", "15:00-16:59"),
    9: ("You", "17:00-18:59"), 10: ("Xu", "19:00-20:59"), 11: ("Hai", "21:00-22:59"),
    12: ("late Zi (晚子)", "23:00-23:59"),
}


def time_index(hour, minute):
    if hour == 23:
        return 12
    return (hour + 1) // 2 % 12 if hour != 0 else 0


def run_js(script):
    p = os.path.join(JSDIR, "_tmp.mjs")
    with open(p, "w") as f:
        f.write(script)
    r = subprocess.run(["node", p], capture_output=True, text=True, cwd=JSDIR)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:2000])
    return json.loads(r.stdout)


def compute(inp, horoscope_dates):
    n = inp["normalized"]
    date = n["civil_date"]
    hh, mm, ss = (int(x) for x in n["civil_time_24h"].split(":"))
    ti = time_index(hh, mm)
    gender = "男" if n["gender"] == "male" else "女"
    script = """
import { astro } from 'iztro';
const a = astro.bySolar(%s, %d, %s, true, 'zh-CN');
const ae = astro.bySolar(%s, %d, %s, true, 'en-US');
const dates = %s;
const horo = {};
for (const d of dates) {
  const h = a.horoscope(d);
  horo[d] = {
    lunarDate:h.lunarDate, solarDate:h.solarDate,
    age:{index:h.age.index, nominalAge:h.age.nominalAge},
    decadal:{index:h.decadal.index, heavenlyStem:h.decadal.heavenlyStem,
             earthlyBranch:h.decadal.earthlyBranch, palaceNames:h.decadal.palaceNames,
             mutagen:h.decadal.mutagen, stars:h.decadal.stars?.map(s=>s.map(x=>x.name))},
    yearly:{index:h.yearly.index, heavenlyStem:h.yearly.heavenlyStem,
            earthlyBranch:h.yearly.earthlyBranch, palaceNames:h.yearly.palaceNames,
            mutagen:h.yearly.mutagen, stars:h.yearly.stars?.map(s=>s.map(x=>x.name))},
    monthly:{index:h.monthly.index, heavenlyStem:h.monthly.heavenlyStem,
             earthlyBranch:h.monthly.earthlyBranch, palaceNames:h.monthly.palaceNames,
             mutagen:h.monthly.mutagen},
  };
}
const out = {
  version: (await import('iztro/package.json', {with:{type:'json'}})).default.version,
  solarDate:a.solarDate, lunarDate:a.lunarDate, chineseDate:a.chineseDate,
  time:a.time, timeRange:a.timeRange, sign:a.sign, zodiac:a.zodiac,
  earthlyBranchOfSoulPalace:a.earthlyBranchOfSoulPalace,
  earthlyBranchOfBodyPalace:a.earthlyBranchOfBodyPalace,
  soul:a.soul, body:a.body, fiveElementsClass:a.fiveElementsClass,
  soul_en:ae.soul, body_en:ae.body, fiveElementsClass_en:ae.fiveElementsClass,
  palaces: a.palaces.map((p,i)=>({
    index:p.index, name:p.name, name_en:ae.palaces[i].name,
    isBodyPalace:p.isBodyPalace, isOriginalPalace:p.isOriginalPalace,
    heavenlyStem:p.heavenlyStem, earthlyBranch:p.earthlyBranch,
    majorStars:p.majorStars.map((s,j)=>({name:s.name, name_en:ae.palaces[i].majorStars[j].name,
      type:s.type, scope:s.scope, brightness:s.brightness, mutagen:s.mutagen})),
    minorStars:p.minorStars.map((s,j)=>({name:s.name, name_en:ae.palaces[i].minorStars[j].name,
      type:s.type, brightness:s.brightness, mutagen:s.mutagen})),
    adjectiveStars:p.adjectiveStars.map(s=>s.name),
    changsheng12:p.changsheng12, boshi12:p.boshi12,
    decadal:p.decadal, ages:p.ages
  })),
  horoscope: horo
};
console.log(JSON.stringify(out));
""" % (json.dumps(date), ti, json.dumps(gender), json.dumps(date), ti, json.dumps(gender),
       json.dumps(horoscope_dates))
    js = run_js(script)

    # py-iztro serialisation cross-check (SAME library - not independent corroboration)
    try:
        from py_iztro import Astro
        py = Astro().by_solar(date, ti, "男" if gender == "男" else "女", True, "zh-CN").model_dump()
        cross = {
            "checked": True,
            "chineseDate_match": py["chinese_date"].replace(" ", "") == js["chineseDate"].replace(" ", ""),
            "lunarDate_match": py["lunar_date"] == js["lunarDate"],
            "soul_palace_branch_match": py["earthly_branch_of_soul_palace"] == js["earthlyBranchOfSoulPalace"],
            "body_palace_branch_match": py["earthly_branch_of_body_palace"] == js["earthlyBranchOfBodyPalace"],
            "five_elements_match": py["five_elements_class"] == js["fiveElementsClass"],
            "palace_count_match": len(py["palaces"]) == len(js["palaces"]),
            "major_star_sets_match": all(
                sorted(s["name"] for s in py["palaces"][i]["major_stars"]) ==
                sorted(s["name"] for s in js["palaces"][i]["majorStars"]) for i in range(12)),
            "meaning": "py-iztro EMBEDS the same JavaScript iztro library via PythonMonkey. This is a "
                       "serialisation/interface check ONLY. It is NOT independent corroboration and "
                       "counts as ONE method.",
        }
    except Exception as e:
        cross = {"checked": False, "error": str(e)}

    out = {
        "conventions": {
            "implementation": f"iztro {js.get('version')} (canonical JavaScript)",
            "school_configuration": "iztro default (中州派-leaning default star placement set)",
            "lunar_conversion": "iztro internal lunar-solar conversion (lunar-typescript lineage)",
            "leap_month_treatment": "fix_leap = true (a leap month's first half is counted to the "
                                    "preceding month, the second half to the following month). "
                                    "INERT here: the birth lunar month is not a leap month.",
            "day_boundary": "civil midnight (iztro takes a solar date plus a time index)",
            "time_index": f"{ti} = {TIME_INDEX_TABLE[ti][0]}, civil {TIME_INDEX_TABLE[ti][1]}",
            "time_index_basis": "CIVIL clock time (iztro does not apply a longitude/solar-time "
                                "correction). The BaZi track's apparent-solar-time variant also lands "
                                "in the same two-hour branch, so this convention difference is inert here.",
            "gender_encoding": "男 (male) - used by iztro for the decadal direction",
            "direction_rule": "yang-stem year + male -> clockwise/forward decadal progression",
            "age_convention": "iztro decadal/annual ranges use 虚岁 (nominal/Chinese age)",
        },
        "chart": js,
        "py_iztro_cross_check": cross,
        "not_computed": {
            "alternative schools (三合派 / 飞星派 / 钦天四化)":
                "NOT COMPUTED - each would place minor stars and read 四化 differently. Only the "
                "iztro default configuration is asserted, and it is a single implementation, so "
                "nothing here rises above MEDIUM confidence.",
        },
    }
    return out
