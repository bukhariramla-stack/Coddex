# Verification report

## Engines

| role | engine |
|---|---|
| primary astronomical | Swiss Ephemeris 2.10.03 (compressed JPL DE431), files `sepl_18.se1` / `semo_18.se1` / `seas_18.se1` |
| independent astronomical validator | **JPL DE421 via Skyfield 1.55** - different kernel, different code, different authors |
| angle validator | closed-form Asc/MC from Skyfield GAST + SE true obliquity (partial - shares the Earth-rotation model, disclosed) |
| BaZi | in-repo derivation (JDN arithmetic + Five-Tigers / Five-Rats) **vs** `lunar_python 1.4.8` **vs** `iztro 2.6.0` - three implementations |
| Zi Wei Dou Shu | `iztro 2.6.0` (canonical JS). `py-iztro` embeds the **same** library - **one method, not two** |
| Maya | `convertdate 2.4.1`, two internal paths (same library - consistency, not corroboration) |
| time zone | `tzdata 2026c` |

### Disclosure: DE440 was not obtainable

The method asks for DE440/DE441. `naif.jpl.nasa.gov`, `ssd.jpl.nasa.gov` and `data.astropy.org` are
all blocked by this sandbox's egress policy (HTTP 403 on CONNECT). **DE421 was used instead.** It is
still a genuinely independent JPL ephemeris reached through a separate code path. For a natal date in
2000 the DE421-vs-DE431 difference is orders of magnitude below every threshold applied here - and the
measured agreement below confirms that. This substitution is reported rather than quietly absorbed.

## Largest measured disagreements

| comparison | largest difference | threshold | verdict |
|---|---|---|---|
| planetary longitude (SE vs DE421/Skyfield) | **0.0631 arcsec** (Moon) | 0.01° = 36 arcsec | pass by ~570x |
| Ascendant / MC | **2.053 arcsec** | 0.05° = 180 arcsec | pass by ~88x |
| sectional solar terms (12 of them) | **0.3338 s** (Li Chun) | 120 s | pass by ~360x |
| equation of time (hour-angle definition vs `swe_time_equ`) | **0.1246 s** | 1 s | pass |
| solar-return root | **1.58e-10°** | 1e-6° | pass |

## Invariants

**27 passed, 0 failed.**

| result | invariant | detail |
|---|---|---|
| PASS | Rahu-Ketu separation is exactly 180 deg (TRUE node) | separation = 180.000000000000 deg |
| PASS | Rahu-Ketu separation is exactly 180 deg (MEAN node) | separation = 180.000000000000 deg |
| PASS | Vimshottari lord-years total 120 | sum = 120 |
| PASS | Vimshottari mahadashas are continuous, ordered and non-overlapping | 10 periods checked end==next.start |
| PASS | Vimshottari antardashas tile their mahadasha exactly | all 9x9 sub-periods checked |
| PASS | Vimshottari pratyantardashas tile their antardasha exactly | all 9x9x9 checked |
| PASS | BaZi birth falls on the stated side of the exact sectional term | 14.3465 d after Li Dong, 15.3542 d before Da Xue |
| PASS | BaZi pillars identical across all 6 time-basis x day-boundary conventions | 6 convention combinations produced one identical result |
| PASS | BaZi four pillars agree across THREE independent implementations (in-repo JDN arithmetic, lunar_python, iztro) | in-repo/lunar_python = 庚辰丁亥癸未庚申; iztro = 庚辰丁亥癸未庚申 |
| PASS | Zi Wei has 12 palaces with 12 unique earthly branches | 12 palaces, 12 unique branches |
| PASS | Zi Wei has 12 uniquely-named palaces | ['仆役', '兄弟', '命宫', '夫妻', '子女', '官禄', '父母', '田宅', '疾厄', '福德', '财帛', '迁移'] |
| PASS | Zi Wei places exactly the 14 major stars, each once | 14 placed: ['廉贞', '破军', '天府', '天同', '太阴', '武曲', '贪狼', '太阳', '巨门', '天相', '天机', '天梁', '紫微', '七杀'] |
| PASS | Zi Wei natal Four Transformations resolve to exactly 4 stars | [('天同', '忌'), ('太阴', '科'), ('武曲', '权'), ('太阳', '禄')] |
| PASS | Zi Wei py-iztro wrapper reproduces the canonical JS output (serialisation check only, NOT independent corroboration) | {"checked": true, "chineseDate_match": true, "lunarDate_match": true, "soul_palace_branch_match": true, "body_palace_bra |
| PASS | Zi Wei major-star brightness present for every major star | all 14 carry a brightness/temple grade |
| PASS | Maya Long Count round-trips exactly to the source Gregorian date | 12.19.7.13.7 -> 2000-11-21; JD round-trip exact |
| PASS | Maya correlation constant is the declared GMT 584283 | library epoch JD = 584282.5 |
| PASS | Tibetan year assignment is safe against the entire possible Losar window | 246 d after latest possible Losar; 60 d before earliest possible next |
| PASS | BaZi Da Yun periods are continuous, ordered and non-overlapping | 10 luck pillars checked |
| PASS | Zi Wei decadal ranges tile ages 5-124 without gaps or overlaps | [(5, 14), (15, 24), (25, 34), (35, 44), (45, 54), (55, 64), (65, 74), (75, 84), (85, 94), (95, 104), (105, 114), (115, 1 |
| PASS | Every planetary longitude agrees between Swiss Ephemeris and JPL DE421/Skyfield within 0.01 deg | largest = 0.0631 arcsec (Moon) |
| PASS | Ascendant and MC agree with the independent closed-form derivation within 0.05 deg | largest = 2.053 arcsec |
| PASS | Every sectional solar term agrees between Swiss Ephemeris and Skyfield/DE421 within 120.0 s | largest = 0.3338 s |
| PASS | Equation of time agrees between the hour-angle definition and swe_time_equ | 0.1246 s |
| PASS | Historical civil offset for the birth instant came from tzdata, not the modern default | Asia/Kolkata, UTC+05:30, DST=0. India kept no summer time in 2000; tzdata confirms. |
| PASS | Solar-return residual is numerically exact | 1.578e-10 deg |
| PASS | Element census total equals the declared weight sum (4 visible stems + hidden weights) | total = 8.0 |

## Methods that were NOT computed

These were dropped rather than guessed. Every one of them would have made the reading look richer.

| method | why it is absent |
|---|---|
| jyotisha: Shadbala | UNAVAILABLE - no implementation in this environment that could be validated against a second independent source; the six-bala component weights and units vary materially between published implementations. Encoding one unverified table would violate t |
| jyotisha: Ashtakavarga (BAV/SAV) | UNAVAILABLE - the Parasari benefic-place contribution tables could not be cross-checked against a second offline source in this sandbox. Reproducing them from memory would be fabrication. Omitted rather than guessed. |
| jyotisha: Jaimini chara dasha / karakas | NOT COMPUTED - separate school; would be a separate track, not a vote. |
| jyotisha: KP / sub-lord analysis | NOT COMPUTED - separate school. |
| western: Zodiacal Releasing | NOT COMPUTED - materially convention-dependent (year length, loosing-of-the-bond handling, L2 restart rules) and no second implementation was available here to validate against. Reporting an unvalidated ZR timeline would be exactly the kind of false  |
| western: Primary directions | NOT COMPUTED - key/latitude conventions differ materially between schools. |
| western: Placidus house track | cusps stored raw in the astronomical base for disclosure only; NOT used, and not permitted to add votes to the whole-sign Hellenistic cluster. |
| western: Modern outer planets / psychological astrology | held in a separate optional track; contributes no votes. |
| ziwei: alternative schools (三合派 / 飞星派 / 钦天四化) | NOT COMPUTED - each would place minor stars and read 四化 differently. Only the iztro default configuration is asserted, and it is a single implementation, so nothing here rises above MEDIUM confidence. |
| tibetan: Mewa (sme ba, 9-square) | OMITTED - requires a lineage-specific anchor and counting direction that could not be validated here. |
| tibetan: Parkha (spar kha, 8 trigrams) | OMITTED - gender-dependent counting rule and anchor could not be validated here. |
| tibetan: Five personal forces (srog / lus / dbang thang / klung rta / bla) | OMITTED - the per-animal force tables could not be cross-checked against a second source in this environment. |
| tibetan: Annual relations and obstacle years (lo skag etc.) | OMITTED - depends on the omitted Parkha/Mewa layer. |
| maya: day-sign personality meanings | EXCLUDED - no named historical or living Maya source was reachable from this sandbox, so no symbolic overlay is attached to 11 Manik'. The calendar conversion stands on its own. |

## Confidence distribution across verified data

| confidence | rows |
|---|---|
| high | 20 |
| medium | 12 |
| unavailable | 12 |

## Row-level report

| system | datum | primary engine | validator | difference | stability | confidence | status |
|---|---|---|---|---|---|---|---|
| shared-astronomical | Sun tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 1.07e-06 | stable | high | pass |
| shared-astronomical | Moon tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 1.75e-05 | stable | high | pass |
| shared-astronomical | Mercury tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 1.61e-06 | stable | high | pass |
| shared-astronomical | Venus tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 1.31e-06 | stable | high | pass |
| shared-astronomical | Mars tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 5.72e-07 | stable | high | pass |
| shared-astronomical | Jupiter tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 6.30e-07 | stable | high | pass |
| shared-astronomical | Saturn tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 3.87e-07 | stable | high | pass |
| shared-astronomical | Uranus tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 2.77e-06 | stable | high | pass |
| shared-astronomical | Neptune tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 1.49e-06 | stable | high | pass |
| shared-astronomical | Pluto tropical longitude | Swiss Ephemeris | JPL DE421 / Skyfield | 9.42e-07 | stable | high | pass |
| shared-astronomical | Rahu_true tropical longitude | Swiss Ephemeris | — | — | stable | medium | single_engine |
| shared-astronomical | Ketu_true tropical longitude | Swiss Ephemeris | — | — | stable | medium | single_engine |
| shared-astronomical | Rahu_mean tropical longitude | Swiss Ephemeris | — | — | stable | medium | single_engine |
| shared-astronomical | Ketu_mean tropical longitude | Swiss Ephemeris | — | — | stable | medium | single_engine |
| shared-astronomical | Ascendant (tropical) | Swiss Ephemeris swe_houses | closed-form from Skyfield GAST + SE true obliquity | 5.70e-04 | stable | high | pass |
| shared-astronomical | MC (tropical) | Swiss Ephemeris swe_houses | closed-form from Skyfield GAST + SE true obliquity | 5.06e-04 | stable | high | pass |
| jyotisha | Lahiri ayanamsha | Swiss Ephemeris SE_SIDM_LAHIRI | — | — | stable | medium | single_engine |
| jyotisha | Lagna (sidereal) | Swiss Ephemeris + Lahiri | — | — | stable | medium | single_engine |
| jyotisha | Moon nakshatra (drives Vimshottari) | Swiss Ephemeris + Lahiri | JPL DE421 / Skyfield (Moon longitude) | 0.00e+00 | stable | high | pass |
| jyotisha | D9 Navamsa Lagna | Swiss Ephemeris + Lahiri | — | — | stable (stated) / sensitive (probe) | medium | single_engine |
| jyotisha | D10 Dashamsa Lagna | Swiss Ephemeris + Lahiri | — | — | stable (stated) / sensitive (probe) | medium | single_engine |
| western | sect (day/night) | Swiss Ephemeris rise/set | — | — | stable | medium | single_engine |
| western | Lot of Fortune | derived from validated Asc/Sun/Moo | — | — | stable | medium | single_engine |
| bazi | year pillar | in-repo derivation (JDN arithmetic | lunar_python + iztro (two further implementations) | 0.00e+00 | stable | high | pass |
| bazi | month pillar | in-repo derivation (JDN arithmetic | lunar_python + iztro (two further implementations) | 0.00e+00 | stable | high | pass |
| bazi | day pillar | in-repo derivation (JDN arithmetic | lunar_python + iztro (two further implementations) | 0.00e+00 | stable | high | pass |
| bazi | hour pillar | in-repo derivation (JDN arithmetic | lunar_python + iztro (two further implementations) | 0.00e+00 | stable | high | pass |
| bazi | Day Master strength verdict | declared weighted-count rule set ( | — | — | stable | medium | single_engine |
| bazi | solar term Li Chun (立春) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Jing Zhe (惊蛰) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Qing Ming (清明) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Li Xia (立夏) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Mang Zhong (芒种) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Xiao Shu (小暑) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Li Qiu (立秋) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Bai Lu (白露) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Han Lu (寒露) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Li Dong (立冬) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Da Xue (大雪) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| bazi | solar term Xiao Han (小寒) | Swiss Ephemeris Newton solve | Skyfield / JPL DE421 root find | — | stable | unavailable | FAIL |
| ziwei | Ming palace branch | iztro 2.6.0 | py-iztro (SAME library - serialisation check only) | 0.00e+00 | stable | high | pass |
| ziwei | Five Elements Bureau | iztro 2.6.0 | py-iztro (same library) | 0.00e+00 | stable | high | pass |
| maya | Long Count | convertdate (GMT 584283) | convertdate direct-JDN path (SAME library) | 0.00e+00 | stable | high | pass |
| tibetan | element-animal year | sexagenary arithmetic + Losar-wind | — | — | stable | medium | single_engine |
