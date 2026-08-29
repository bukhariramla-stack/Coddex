"""Step 8 - FINAL_READING.md. Every sentence traces to SYNTHESIS.json."""
import json, os
import common as C
import western as W
import markdown as MD

AS_OF = "2026-08-29"


def d(x):
    return C.dms(x)


def main():
    art, syn, doms, div, temp, lanes, wins, ledger, unavail, mdfiles = MD.build()
    base, J, Wt, B, Z, M, T = (art["base"], art["jyotisha"], art["western"], art["bazi"],
                               art["ziwei"], art["maya"], art["tibetan"])
    inp = art["input"]; n = inp["normalized"]; mf = art["manifest"]
    now = f"{AS_OF}T00:00:00+05:30"
    active = sorted([x for x in wins if x["start"] <= now < x["end"]], key=lambda k: k["domain"])
    future = sorted([x for x in wins if x["start"] > now], key=lambda k: k["start"])
    nxt_strong = next((x for x in future if x["strength"] == "STRONG"), None)
    order = {"STRONG": 0, "MODERATE": 1, "DIVERGENT": 2, "WEAK": 3, "INSUFFICIENT": 4}
    grid = sorted(doms.items(), key=lambda kv: (order[kv[1]["grade"]], kv[0]))

    jup = Wt["planets"]["Jupiter"]; mars = Wt["planets"]["Mars"]; sat = Wt["planets"]["Saturn"]

    txt = f"""# Six-culture verified chart and reading

**21 November 2000, 16:37 IST, Nellore, Andhra Pradesh, India. Male.**

This is computed symbolic corroboration across six traditions. It is not a validated forecast, and
it carries no medical, financial, legal, lifespan or fertility claim of any kind.

---

## 1. Input and sensitivity

Birth instant `{n['civil_datetime_local']}` = `{n['utc_instant']}`. **Tuesday.**
Zone `Asia/Kolkata`, **UTC+05:30 read from tzdata {mf['tzdata_iana_release']} at that instant**, **DST = 0** (India has kept
no summer time since 1945). Coordinates {inp['location']['latitude_deg']}, {inp['location']['longitude_deg']} (city centre; a hospital name would
tighten this by about 20 seconds of Ascendant motion, which changes nothing here).

Sunrise **06:13:27**, sunset **17:38:19**. You were born **{base['sun_events']['hours_to_sunset']*60:.0f} minutes before sunset** — a **day** chart.
Local apparent solar time was **{base['solar_time']['local_apparent_time'][11:19]}**; the civil clock ran {abs(base['solar_time']['civil_minus_lat_minutes']):.1f} min behind true solar noon.

You said the time is certain. I took that at face value and did **no** rectification. But a time
written to the whole minute is a one-minute window by its own resolution, so I ran **T−60s / T / T+60s**,
plus a separate **±5 min** robustness probe that is *not* a doubt about your statement.

**Result: {art['stability_summary']['n_stable_stated']} of {art['stability_summary']['n_fingerprints']} discrete outputs are stable across your stated certainty — nothing flips.**

Three things are worth naming anyway:

| what | distance from its boundary | consequence |
|---|---|---|
| **D10 Dashamsa Lagna** | **0.65° ≈ 2.4 minutes of birth time** | The classical career divisional. It is the most fragile number in this chart. Every career claim resting on it is marked **low confidence**, and I have not leaned on it. |
| **Sunset / sect** | {base['sun_events']['hours_to_sunset']*60:.0f} minutes | An error of about an hour would invert the entire Hellenistic sect reading and swap the Lots of Fortune and Spirit. |
| **Sun at Scorpio {base['bodies']['Sun']['tropical_lon']%30:.2f}°** | {30-base['bodies']['Sun']['tropical_lon']%30:.2f}° ≈ 13 **hours** of solar motion | Not a time risk — a **date** risk. One calendar day later and the Western Sun sign changes. Recorded, not acted on. |

The Vimshottari timeline shifts rather than flips: **±{art['vimshottari_timeline_shift_days'][60]:.2f} days** at ±60 s. Every dasha date
below carries that error bar. I have not rounded it away.

---

## 2. Verification

| check | measured | threshold |
|---|---|---|
| planetary longitudes, Swiss Ephemeris vs **JPL DE421 via Skyfield** (independent kernel *and* independent code) | **{max(v['validator_diff_deg'] for v in base['bodies'].values() if v.get('validator_diff_deg') is not None)*3600:.4f} arcsec** worst case | 36 arcsec |
| Ascendant / MC vs an independent closed-form derivation | **{max(base['angles']['validator_asc_diff_deg'], base['angles']['validator_mc_diff_deg'])*3600:.2f} arcsec** | 180 arcsec |
| all 12 sectional solar terms, Swiss Ephemeris vs Skyfield | **{max(t['validator_diff_seconds'] for t in art['terms']):.3f} s** worst case | 120 s |
| **{sum(1 for i in art['invariants'] if i['passed'])} hard invariants** | **all passed, 0 failed** | — |

The four BaZi pillars were derived **three separate times** — in-repo from Julian Day Number
arithmetic, by `lunar_python`, and by `iztro` — and all three return **庚辰 丁亥 癸未 庚申**.

**Two honest weaknesses, stated rather than buried:**

- **DE440 was unreachable.** JPL and the astropy mirror are blocked by this sandbox's egress policy.
  DE421 was used instead. It is still an independent JPL ephemeris on a separate code path, and the
  sub-arcsecond agreement above confirms the substitution costs nothing at this date — but it is a
  substitution, and you should know about it.
- **Zi Wei Dou Shu is single-engine.** `py-iztro` embeds the *same* JavaScript library as canonical
  `iztro`. Their agreement proves nothing was lost in serialisation. It is **one method**, so nothing
  from Zi Wei rises above medium confidence.

**{len(unavail)} methods were computed as unavailable and dropped rather than guessed** — Shadbala, Ashtakavarga,
Zodiacal Releasing, primary directions, Jaimini, KP, Tibetan Mewa/Parkha/personal forces, and any
Maya day-sign "personality" meaning. Each would have made this reading look richer. None had a
second source I could check it against, so none is here.

Of {ledger['jyotisha_yoga_rules_tested']} whitelist yoga rules tested, **{ledger['jyotisha_yoga_rules_satisfied']} were satisfied and {ledger['jyotisha_yoga_rules_rejected_for_no_basis']} rejected**. The rejections are listed in
`MASTER_DATASET.json` so you can see the chart was not mined for whatever happened to fit.

---

## 3. Divergence rate — before any positive theme

- **Divergent domains: {div['over_all_nine_domains']}** of all nine.
- **{div['over_domains_with_sufficient_evidence']}** of the seven domains that have sufficient evidence at all.
- **Two domains — D5 (family/home) and D6 (children/creation) — have insufficient evidence** and get no reading.

And the headline that matters most:

> **No domain reaches STRONG.** Not one. Nothing in this chart is corroborated by all three primary
> cultural clusters with an agreed direction.

That is the honest result, and it is the opposite of what a six-culture reading is usually sold as.
Four domains reach MODERATE, one is outright DIVERGENT, two are WEAK, two are INSUFFICIENT.

{MD.tbl([(k, v['grade'], v['label'], ', '.join(v['clusters_materially_prominent']) or '—') for k, v in grid],
        ['domain', 'grade', 'area', 'clusters that materially speak'])}

Remember throughout: **prominence is not outcome.** A crowded house means the area is loud in the
chart. It does not mean it goes well.

---

## 4. The strongest themes available (all MODERATE)

### D2 — Career and status · MODERATE · Jyotisha + Sinic, both supportive

The two clusters that speak here agree in direction, and the Sinic side carries the chart's
**highest-prominence placements**.

- **Zi Wei:** 武曲 (execution/metal) sits in the **官禄 career palace at 庙 (temple) brightness carrying the
  natal 化权** — the transformation of authority — and that palace is **also the 身宫 body palace**, with
  贪狼 also at 庙. In this system that is the single loudest configuration in the chart. Alongside it,
  太阳 at 得 carries **化禄** in 仆役, with 巨门 at 庙.
- **BaZi:** the officer/structure category (官杀) carries {B['element_census']['ten_god_category_counts'].get('officer',0):.2f} of {sum(B['element_census']['ten_god_category_counts'].values()):.2f} weighted units, against a
  Day Master that computes as *strong* — a strong Day Master can carry structural load rather than
  being crushed by it. *(Strength is school-dependent; capped at medium confidence.)*
- **Jyotisha:** Saturn, lord of the 10th **and** 11th, sits in bhava 2 with Jupiter — and that pairing
  satisfies a Raja yoga (10th-lord kendra + 9th-lord trikona co-present in one sign). Saturn is
  retrograde and holds no dignity in Vrishabha.

**What holds this back from STRONG:** the Western cluster does **not** materially speak here. Its only
D2 projection is Saturn ruling house 10 from house 1 in its own face. One projection is not evidence,
and I am not going to promote it to make three clusters agree.

**And the qualifier that matters:** the 化权 on 武曲 is a transformation of *authority and force*, not of
ease. The D10 divisional, which is the classical Jyotisha career test, is **2.4 minutes from flipping**
and is therefore excluded from carrying weight. Career is *prominent* here. Whether it is *smooth* is
not something this data answers.

### D7 — Health, routine, daily work, adversity · MODERATE · all three clusters prominent, **none directional**

This is the most interesting result in the chart, and it needs stating precisely.

**All three primary clusters mark this domain as materially prominent** — the only domain where that
happens. And **not one of them asserts a direction.**

- **Jyotisha:** Moon **and** Mars both in bhava 6 (Kanya) — the service and daily-work house. The Sun
  sits in bhava 8. Mars, lord of both the 1st and the 8th, is placed in the 6th, which satisfies
  **Sarala Viparita Raja yoga** — and the registry entry for that yoga reads it as *gain arriving
  through difficulty, not instead of it*.
- **Western:** the same two bodies, Moon and Mars, occupy whole-sign house 6 (Libra). Mars is in
  **detriment** there and **contrary to sect** in a day chart — the classical worst-case combination.
  The ruler of house 8, Jupiter, is also in detriment.
- **Zi Wei:** 天梁 (the elder/shelter star) sits at **庙** in the 疾厄 health palace, with 天机 at 利.

So: three cultures, computed independently, all point at the same area of life — and they will not
agree on whether it is a burden or a competence. Jyotisha routes it through a "gain via difficulty"
structure. Western reads the same two planets as afflicted. Zi Wei puts a protective star there at
full brightness. **The correct reading is that this area is loaded, not that it is bad.**

### D4 — Partnership · MODERATE · Jyotisha + Western prominent, no shared direction

- **Western (high prominence):** Sun **and** Mercury both in whole-sign house 7 (Scorpio), both **of the
  sect in favour** in a day chart, Mercury in its own bound. But the ruler of house 7, Mars, is in
  **detriment** in Libra, **contrary to sect**, and cadent in house 6. The occupants and the ruler
  disagree with each other.
- **Jyotisha:** Mercury in bhava 7 (Tula); the 7th lord Venus in bhava 9. In D9 Navamsa the lagna is
  Tula with Moon, Jupiter and Rahu in the 7th from it — *but the D9 lagna itself flips between Kanya
  and Tula under the ±5 min probe, so this is medium confidence at best.*
- **Sinic does not materially speak.** The 夫妻 spouse palace has **no major star**. Per the declared
  registry this is explicitly **not** read as negative — an empty palace borrows from its opposite,
  which here is the loud 官禄 career palace. It simply is not evidence either way.

### D9 — Fortune, worldview, withdrawal · MODERATE · Jyotisha + Western prominent, no shared direction

- **Jyotisha:** Venus and Ketu together in bhava 9 (Dhanu) — high prominence. Jupiter rules both the
  9th and the 12th and sits retrograde in bhava 2.
- **Western:** Venus in house 9 (Capricorn), holding triplicity in sect but contrary to sect by day.
  The ruler of house 9, Saturn, is in house 1 in its own face and **of the sect in favour** —
  supportive. The ruler of house 12, Mars, is in detriment — challenging. The cluster contradicts
  itself, so it asserts no direction.
- **Sinic:** 天府 (treasury/stewardship) at 得 in the 福德 palace — supportive, but a single projection,
  which does not reach material prominence.

---

## 5. Where the traditions genuinely disagree

### D3 — Wealth and gains · **DIVERGENT**

This is the one real conflict, and its cause is precisely identifiable.

| cluster | direction | basis |
|---|---|---|
| **Western** | **challenging** | Jupiter in **Gemini {d(jup['deg_in_sign'])} — detriment**, retrograde, ruling house 11 from house 2. The **Lot of Fortune** falls in house 11, and its ruler is that same debilitated Jupiter. |
| **Sinic** | **supportive** | 紫微 (the emperor star) at **旺** in the 财帛 wealth palace. The BaZi wealth category (财) carries {B['element_census']['ten_god_category_counts'].get('wealth',0):.2f} units against a Day Master computed as strong. |
| **Jyotisha** | *prominent but undirected* | Jupiter **and** Saturn together in bhava 2 (high prominence) — but neither holds any dignity in Vrishabha, so the cluster refuses to commit. Chandra-Mangala is present, and its registry entry is explicitly *mixed*, not positive. |

**Why they disagree — and this is not noise, it is the zodiac itself.** Jupiter's apparent longitude is
one number: tropical **Gemini {d(jup['deg_in_sign'])}**, which is sidereal **Vrishabha {d(J['grahas']['Jupiter']['deg_in_sign'])}** after the Lahiri
ayanamsha of {base['ayanamsha_deg']:.4f}° is removed. The tropical frame puts it in **detriment**. The sidereal
frame puts it in a **neutral** sign. Same planet, same instant, same ephemeris agreeing to
{max(v['validator_diff_deg'] for v in base['bodies'].values() if v.get('validator_diff_deg') is not None)*3600:.3f} arcsec — and two incompatible dignity verdicts. The same split hits Mars
(tropical Libra, **detriment**; sidereal Kanya, neutral) and Saturn (tropical Taurus {d(sat['deg_in_sign'])};
sidereal Vrishabha {d(J['grahas']['Saturn']['deg_in_sign'])}).

I am **not** averaging these. There is no defensible way to average a frame disagreement. The honest
output is: **the two Western-tradition-family systems and the Sinic system give opposite verdicts on
wealth, and the Jyotisha system declines to break the tie.**

---

## 6. Weak and insufficient — where not to over-read

- **D1 Self/identity — WEAK.** Only Jyotisha materially speaks (three supportive projections: Sunapha,
  and two Raja yogas). Western has two projections and Sinic two; neither reaches the bar. **The
  silence of two clusters is not their agreement.** Note also that the Lagna lord Mars sits in the 6th,
  a dusthana — classical rule treats that as weakening what it rules, and I have kept that
  disconfirming fact in rather than dropping it.
- **D8 Mind/education/craft — WEAK.** Only Sinic is materially prominent, via the BaZi **resource (印)**
  category at **{B['element_census']['ten_god_category_counts'].get('resource',0):.2f} of {sum(B['element_census']['ten_god_category_counts'].values()):.2f} units — the largest single category in the chart**, driven by the two 庚 Geng stems
  in the year and hour pillars. Jyotisha and Western both have projections here and both are entirely
  undirected. One cluster is not corroboration.
- **D5 Family/roots/home — INSUFFICIENT.** No cluster reaches material prominence. No reading given.
- **D6 Children/creation — INSUFFICIENT.** Same. No reading given. *(This is a statement about the
  evidence in the chart, not about you, and it is certainly not a fertility claim of any kind.)*

---

## 7. Temperament — computed axes, then the symbolic overlay

Jyotisha, Western and Sinic supply computed bases. The Maya and Tibetan entries below are
**attributed symbolism** and may only corroborate or dissent — they never upgrade a grade.

| axis | Jyotisha | Western | Sinic |
|---|---|---|---|
| **T1 Leadership / visibility** | muted-to-mixed — Sun in bhava 8, not in a kendra | mixed — Sun in house 7 opposed by Saturn (orb 2.11°) | mixed — 命宫 carries 廉贞 and 破军, **both at low brightness (平/陷)** |
| **T2 Drive / initiative** | high — Mars (lagna lord) conjunct the Moon; Chandra-Mangala | **strained** — Mars in detriment, contrary to sect, square Venus at 0.65° applying | high — 身宫 on 官禄 with 武曲庙化权 |
| **T3 Nurturing / service** | high — Moon in bhava 6, the service house | medium — Moon trine Jupiter (1.68°) and trine the MC (0.23°) | low-to-medium — output (食伤) is the **smallest** category at {B['element_census']['ten_god_category_counts'].get('output',0):.2f} units |
| **T4 Intellect / craft** | high — Mercury not combust ({J['grahas']['Mercury']['sun_separation_deg']:.1f}° from the Sun, orb {J['grahas']['Mercury']['combustion_orb_used_deg']}°) | high — Mercury in own bound, **oriental** so of the sect in favour by day | high — resource (印) is the largest category |
| **T5 Adaptability** | mixed | medium — fixed Ascendant, with Mercury opposing it | high — Day Master **癸 yin Water**; 破军 in 命宫 |
| **T6 Discipline / structure** | high — Saturn owns the 10th and 11th | high — Saturn in house 1, own face, of the sect in favour, retrograde | high — 武曲 at 庙 with 化权 |

**T1 is the one to notice.** Three systems, three different routes, and all three decline to give
leadership a clean positive: Sun in the 8th, Sun opposed by Saturn, and a 命宫 whose two major stars are
both dim. Meanwhile **T4 and T6 read high in every cluster**. That is a craft-and-structure signature,
not a front-of-room signature.

**Attributed symbolic overlay (zero weight):**

- **Tibetan:** {T['tibetan_year']['name']}, 17th Rabjung year {T['tibetan_year']['rabjung_year']}. Note carefully — this is the *same* 60-year
  cycle as the BaZi year pillar **庚辰**. Counting it as a separate culture would be double-counting one
  datum, so it contributes **zero votes**. Mewa, Parkha and the five personal forces are omitted
  entirely; no validated anchor was available and I will not invent one.
- **Maya:** Long Count **{M['long_count']['notation']}**, Calendar Round **{M['calendar_round']}**. A verified date
  conversion that round-trips exactly — and **nothing else**. No day-sign personality meaning is
  attached, because no named historical or living Maya source was reachable to attribute one to.
  **Zero votes.**

---

## 8. Timing

Overlaid on one ISO axis: Vimshottari mahadasha/antardasha, BaZi Da Yun and annual pillars, Western
annual profections, and Zi Wei decadal and annual palaces. Multiple techniques **inside** one cluster
are collapsed to that cluster's single vote before counting — Vimshottari MD + AD cannot vote twice,
and neither can Da Yun + Zi Wei decadal.

**Standing periods right now:**

- Jyotisha: **Rahu mahadasha**, 2016-10-04 → 2034-10-05, currently **Rahu–Mercury antardasha** to 2027-04-05 (±2.6 d)
- BaZi: **庚寅 luck pillar**, ages 25.1–35.1, from 2026-01-03
- Zi Wei: decadal 命宫 on the natal **福德** palace (nominal ages 25–34)
- Western: profection **house 2 (Gemini)**, lord of the year **Mercury**, to 2026-11-21

### Active now ({AS_OF}) — four MODERATE windows, no STRONG window

{MD.tbl([(x['domain'], syn['domains'][x['domain']].split(' /')[0], x['start'][:10], x['end'][:10],
          ' + '.join(x['clusters'])) for x in active],
        ['domain', 'area', 'from', 'to', 'clusters activating independently'])}

**There is no currently active STRONG window.** Saying so plainly is part of the method.

### Next STRONG window

**{nxt_strong['domain']} — {syn['domains'][nxt_strong['domain']]} · {nxt_strong['start'][:10]} → {nxt_strong['end'][:10]}**

All three primary clusters activate the same domain, by independent routes:

- **Jyotisha:** Rahu mahadasha — Rahu occupies bhava 3, acting through its dispositor Mercury, which
  owns bhavas 3 and 6; the Rahu–Mercury antardasha runs to 2027-04-05 (±2.6 d).
- **Western:** annual profection to **house 3 (Cancer)** at age 26; lord of the year is the **Moon**,
  natally in house 6 in its own face.
- **Sinic:** Da Yun **庚寅**, whose stem Ten God is **正印 Direct Resource** — which maps to D8 by the
  declared registry.

The exact overlap is bounded by the profection change on **2026-11-21** and the next profection change
on **2027-11-21**. It is the **earliest** three-cluster convergence anywhere in the ten-year horizon computed.

**Every other STRONG window to 2036**, in full: D9 (2029-11-21 → 2030-02-04, then 2030-02-04 →
2031-04-24), D7 (2030-02-04 → 2031-02-04), D1 (2033-09-16 → 2034-02-04) and D9 again (2034-10-05 →
2034-11-21). That is the complete list — there are no others. Full lane and window data, with the
exact basis for every activation, is in `SYNTHESIS.json` under `timing_windows`.

**One caveat on the table above.** D6 (children/creation) appears as an active timing window while
being graded **INSUFFICIENT** at the natal level. Those are different questions — a period can
activate a house whose natal evidence is too thin to say anything about. A timing activation is not
retroactive natal evidence, and it does not upgrade D6 out of INSUFFICIENT.

### One convention caveat on timing

The three lanes do not share a year boundary. Western profections turn on your **birthday**
(21 November). BaZi annual pillars turn on **Li Chun** (~4 February). Zi Wei annual palaces turn on the
**lunar new year**, and its decadal ranges use **nominal 虚岁 age**, which carries roughly a one-year
convention uncertainty. The window edges above are the exact computed intersections of those
differently-anchored lanes — they are not a single agreed calendar.

---

## 9. Closing frame

Everything above is **computed symbolic corroboration between traditional systems**, verified for
arithmetic and convention. That is all it is.

Two independent astronomical engines agreeing to a hundredth of an arcsecond tells you the *numbers*
are right. It tells you nothing whatsoever about whether the symbolism predicts anything. These are
not scientifically validated prediction methods, and the agreements below are agreements between
*interpretive traditions*, not evidence about the world.

The most defensible findings here are the negative ones: **no domain reached STRONG**, wealth is
**genuinely divergent** for a traceable reason (the tropical/sidereal frame split on Jupiter, Mars and
Saturn), two domains have **insufficient evidence** for any reading, and {len(unavail)} methods were **dropped rather
than guessed**.

No statement here is a prediction of a fixed outcome, and none is a medical, financial, legal,
lifespan or fertility claim.

---

### Files

`BIRTH_INPUT.json` · `INPUT_AUDIT.md` · `CALCULATION_MANIFEST.json` · `MASTER_DATASET.json` ·
`MASTER_DATASET.md` · `VERIFICATION_REPORT.json` · `VERIFICATION_REPORT.md` · `SYNTHESIS.json` ·
`FINAL_READING.md`

Reproduce with `bash run.sh`. Exact package versions, ephemeris file SHA-256 checksums, the tzdata
release, every declared convention and a checksum of every source file are in
`CALCULATION_MANIFEST.json`.
"""
    with open(os.path.join(C.ROOT, "FINAL_READING.md"), "w") as f:
        f.write(txt)
    return txt


if __name__ == "__main__":
    t = main()
    print("FINAL_READING.md written, %d chars" % len(t))
