# Input audit

## 1. What you gave me, unmodified

| field | value as supplied |
|---|---|
| date of birth | `21/11/2000` |
| time of birth | `4:37 pm` |
| time certainty | `100% certain` |
| birthplace | `Nellore, Andhra Pradesh, India` |
| gender | `Male` |
| current residence | `Chicago` |
| calendar statement | not stated (assumed Gregorian - see below) |
| DST / time-zone statement | not stated (resolved from tzdata - see below) |

## 2. Normalised

| field | value |
|---|---|
| calendar | Gregorian. You did not flag a non-Gregorian record, and 2000 CE is centuries after Gregorian adoption in British India (1752), so **no calendar conversion was applied**. |
| civil date | `2000-11-21` |
| civil time (24h) | `16:37:00` |
| local civil datetime | `2000-11-21T16:37:00+05:30` |
| UTC instant | `2000-11-21T11:07:00+00:00` |
| IANA time zone | `Asia/Kolkata` |
| tzdata release used | `2026c` |
| UTC offset applied | +05:30 (19800 s), **read from tzdata at that instant, not assumed from today's offset** |
| DST in force | **No.** India has kept no summer time since 1945; tzdata returns `dst=0` for this instant. |
| civil weekday | **Tuesday** |
| local mean solar time | `16:26:56` (civil clock runs 10.1 min ahead of local mean time) |
| local apparent solar time | `16:41:00` (equation of time +14.06 min) |
| sunrise (that day, Nellore) | `2000-11-21T00:43:27.134000+00:00` = 06:13:27 IST |
| sunset (that day, Nellore) | `2000-11-21T12:08:19.214000+00:00` = 17:38:19 IST |
| birth is | **10.39 h after sunrise, 61.3 min before sunset -> a DAY birth** |

### Coordinates

`14.4426, 79.9865`, elevation 18 m.
Source: city-centre gazetteer coordinates entered manually (no online geocoder reachable from this sandbox); district/hospital not supplied.
Stated positional uncertainty: about 8 km. At this latitude that is worth
roughly 20 seconds of Ascendant motion - **far below anything that changes a result here**. A hospital
or district name would tighten it but would not change any output in this report.

## 3. Uncertainty ensemble actually run

You said the time is 100% certain. I have taken that at face value and have **not** rectified
anything. But a time written to the whole minute is, by its own resolution, a one-minute window.
So the primary ensemble is **T-60s, T, T+60s**. A secondary **±5 minute** probe is run *separately*
and is explicitly **not** a statement about your certainty - it exists only to show you which
results would be fragile if a clock had been misread.

## 4. Result of the ensemble

- Discrete outputs tested: **86**
- Stable across your stated ±60 s: **86 / 86 (100%)**
- Still stable across the ±5 min probe: **83 / 86**

Nothing at all flips inside your stated certainty. Three things flip under the ±5 min probe:

| output | value at T | alternatives under ±5 min |
|---|---|---|
| jyotisha.D10_lagna | Tula | Tula / Vrischika |
| jyotisha.D9_lagna | Tula | Kanya / Tula |
| jyotisha.lagna_pada | 3 | 2 / 3 |

The Vimshottari dasha timeline is continuous rather than discrete, so it shifts rather than flips:
**±2.56 days** at ±60 s, and **±12.82 days** at ±5 min.
Every dasha date in this report therefore carries a **±2.6 day** honest error bar even on your stated
certainty. I have not rounded that away.

## 5. Full boundary audit

Distance from every relevant boundary, with the birth-time equivalent:

| system | boundary | distance | in birth-time terms | what would change |
|---|---|---|---|---|
| Western (tropical) | Ascendant -> next sign (Gemini) | 15.7837 deg | 57.4 min | Ascendant sign, all 12 whole-sign house cusps, Lots' house placements |
| Jyotisha (sidereal) | Lagna -> next rasi (Vrishabha) | 9.6533 deg | 35.1 min | Lagna rasi, all bhava assignments, house lordships, most yogas |
| Jyotisha (sidereal) | Lagna -> next nakshatra | 6.3199 deg | 23.0 min | Lagna nakshatra and pada |
| Jyotisha (sidereal) | Lagna -> next D9 (Navamsa) division | 2.9866 deg | 10.9 min | D9 Navamsa Lagna and every D9 house-from-lagna |
| Jyotisha (sidereal) | Lagna -> next D10 (Dashamsa) division | 0.6533 deg | 2.4 min | D10 Dashamsa Lagna and every D10 house-from-lagna |
| Jyotisha (sidereal) | Moon -> next nakshatra (changes the entire Vimshottari sequence) | 11.8252 deg | 1262.8 min | Vimshottari starting lord and every dasha date |
| Jyotisha (sidereal) | Moon -> back into the previous nakshatra | 1.5081 deg | 161.0 min | Vimshottari starting lord and every dasha date |
| Western (Hellenistic) | sunset (day/night sect flip) | 61.3202 minutes | 61.3 min | sect, which planets are of the sect in favour, triplicity rulers in sect, the Lot of Fortune / Lot of Spirit formulae (they swap) |
| Western (tropical) | Sun -> Sagittarius ingress | 0.5560 deg | 792.4 min | Sun sign, Sun's house, dignity of the Sun, Lot formulae inputs |
| Jyotisha (sidereal) | Sun -> next rasi (Dhanu) | 24.4206 deg | 24.2 days | Sun's rasi and bhava |
| BaZi | previous sectional term Li Dong (立冬) | 14.3465 days | 14.3 days | month pillar |
| BaZi | next sectional term Da Xue (大雪) | 15.3542 days | 15.4 days | month pillar, Da Yun start age (forward direction) |
| BaZi | two-hour branch boundary (17:00, Shen -> You) in local apparent solar time | 18.9934 minutes | 19.0 min | hour pillar, hour-pillar Ten God, Zi Wei time index |
| BaZi | two-hour branch boundary (17:00, Shen -> You) in civil clock time | 23.0000 minutes | 23.0 min | hour pillar, hour-pillar Ten God, Zi Wei time index |
| BaZi | two-hour branch boundary (17:00, Shen -> You) in local mean solar time | 33.0540 minutes | 33.1 min | hour pillar, hour-pillar Ten God, Zi Wei time index |
| BaZi | 23:00 late-Zi day-roll boundary | 383.0000 minutes | 383.0 min | day pillar, hour stem |
| BaZi | 00:00 civil-midnight day boundary | 443.0000 minutes | 443.0 min | day pillar, hour stem |
| BaZi | Li Chun (sexagenary year boundary) | 290.9352 days | 290.9 days | year pillar |
| Zi Wei Dou Shu | two-hour time index boundary (index 8 Shen -> index 9 You at 17:00 civil) | 23.0000 minutes | 23.0 min | Ming palace, Body palace, every palace assignment, all 14 major star placements |
| Zi Wei Dou Shu | civil-day boundary (lunar day 廿六 -> 廿七) | 443.0000 minutes | 443.0 min | lunar day, Ming palace, all star placements |
| Zi Wei Dou Shu | leap-month ambiguity | n/a | n/a | - |
| Tibetan | Losar (Tibetan New Year) window | 60.0000 days | 60.0 days | element-animal year |
| Calendar | Julian/Gregorian adoption boundary | n/a | n/a | - |

### The three that matter

1. **D10 Dashamsa Lagna is 2.4 minutes away from flipping.** This is the single most fragile
   computed value in the chart, and it is the classical career divisional. Any career claim resting
   on D10 is marked **low confidence** throughout.
2. **Sunset is 61 minutes after birth.** You were born a little over an hour before
   sunset, so the chart is diurnal - but not by a wide margin. If the recorded time were wrong by an
   hour in one direction, the entire Hellenistic sect analysis inverts, and the Lot of Fortune and
   Lot of Spirit swap places.
3. **The Sun is at Scorpio 29.44°, 0.56° from Sagittarius.** That is not a
   time risk - it is about 13 hours of solar motion. It is a **date** risk. If the recorded calendar
   date were off by one day forward, the Sun changes sign in the Western chart. You gave the date as
   certain, so this is recorded rather than acted on, but it is the one place where a one-day
   clerical error would be materially visible.
