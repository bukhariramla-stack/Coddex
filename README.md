# Six-culture verified chart

Computed, independently verified, uncertainty-tested and synthesised birth chart across six
traditions: **Jyotisha**, **BaZi**, **Western/Hellenistic**, **Zi Wei Dou Shu**, the **Maya calendar**
and **Tibetan elemental** astrology.

> This is corroboration or disagreement among traditional symbolic systems. It is **not** a
> scientifically validated prediction method, and it carries no medical, financial, legal, lifespan
> or fertility claim.

## Read this first

| file | what it is |
|---|---|
| **`FINAL_READING.md`** | The reading. Start here. |
| `INPUT_AUDIT.md` | Time normalisation, historical civil offset, full boundary audit, uncertainty ensemble |
| `MASTER_DATASET.md` | Every computed placement, in tables. Facts only. |
| `VERIFICATION_REPORT.md` | Engines, measured cross-engine differences, 27 invariants, what was *not* computed |
| `SYNTHESIS.json` | Mapping registry, every projection with its exact basis, domain grades, timing windows |
| `MASTER_DATASET.json` | Complete raw dataset including the uncertainty ensemble |
| `CALCULATION_MANIFEST.json` | Package versions, ephemeris checksums, tzdata release, every declared convention, source checksums |
| `BIRTH_INPUT.json` | Original input, unmodified, plus the normalisation |

## Headline results

- **27 hard invariants pass, 0 fail.**
- Swiss Ephemeris vs **JPL DE421 through Skyfield** — genuinely independent kernel and code — agree to
  **0.063 arcsec** worst case on planetary longitude, and **0.33 s** on all twelve sectional solar terms.
- The four BaZi pillars were derived **three independent ways** and all return **庚辰 丁亥 癸未 庚申**.
- **86 of 86** discrete outputs are stable across the stated birth-time certainty.
- **No domain reaches STRONG.** Four are MODERATE, one (wealth) is **DIVERGENT**, two are WEAK, two
  have **INSUFFICIENT** evidence and get no reading.
- **14 methods were declared unavailable and dropped rather than guessed** — Shadbala, Ashtakavarga,
  Zodiacal Releasing, Tibetan Mewa/Parkha/personal forces, Maya day-sign meanings, and others.

## Reproduce

```bash
./run.sh
```

Downloads the Swiss Ephemeris data files and the JPL DE421 kernel, installs pinned dependencies and
the canonical `iztro` JavaScript library, and regenerates every artefact from `BIRTH_INPUT.json`.
Nothing about the subject is hardcoded in the calculation logic.

## Design rules the code enforces

- **No fabrication.** A datum that cannot be computed or cross-checked is marked unavailable and
  omitted from the reading, never estimated.
- **No fake independence.** `py-iztro` embeds the same JavaScript library as `iztro`; that pair is
  recorded as **one** method. `convertdate`'s two Maya paths share an epoch constant and are recorded
  as a consistency check, not corroboration.
- **No averaging** of conflicting engines or schools. Disagreements are preserved and explained.
- **One vote per culture.** BaZi and Zi Wei may corroborate each other internally but together
  contribute at most one cross-cultural vote. Multiple techniques inside a cluster cannot manufacture
  a timing convergence.
- **Prominence is separated from polarity.** A crowded house makes an area loud, not successful.
- **Silence is not agreement**, and an empty Zi Wei palace is not automatically negative.
