"""Predeclared mapping registry. Every projection MUST cite a rule id defined here.

Nothing may be remapped to manufacture agreement. Disconfirming projections are required.
"""
DOMAINS = {
    "D1": "Self / identity / body / disposition",
    "D2": "Career / status / public role",
    "D3": "Wealth / income / gains",
    "D4": "Partnership / marriage / one-to-one bonds",
    "D5": "Family / roots / home / property",
    "D6": "Children / creation / output",
    "D7": "Health / routine / daily work / adversity",
    "D8": "Mind / education / craft / communication",
    "D9": "Fortune / worldview / spirituality / withdrawal",
}

# --- house -> domain, used identically by the Jyotisha and Western clusters
HOUSE_DOMAIN = {1: "D1", 2: "D3", 3: "D8", 4: "D5", 5: "D6", 6: "D7",
                7: "D4", 8: "D7", 9: "D9", 10: "D2", 11: "D3", 12: "D9"}
HOUSE_DOMAIN_NOTE = {
    3: "3rd -> D8: initiative, hands, near communication. (Its classical sibling signification is "
       "not carried into a nine-domain scheme.)",
    8: "8th -> D7: crisis, chronic matters, other people's resources routed to the adversity domain. "
       "Deliberately NOT routed to D3, to avoid inflating the wealth domain.",
    12: "12th -> D9: loss, retreat, foreign residence, moksha.",
    11: "11th -> D3: gains and networks routed to wealth, not to partnership.",
}

# --- Zi Wei palace -> domain
PALACE_DOMAIN = {"命宫": "D1", "兄弟": "D5", "夫妻": "D4", "子女": "D6", "财帛": "D3",
                 "疾厄": "D7", "迁移": "D1", "仆役": "D2", "官禄": "D2", "田宅": "D5",
                 "福德": "D9", "父母": "D5"}
PALACE_DOMAIN_NOTE = {
    "迁移": "Migration/outer environment -> D1 (the self as it appears away from home), NOT D2.",
    "仆役": "Friends/subordinates -> D2 (working network). A defensible alternative is D4; that "
            "alternative is recorded here and NOT used, so the choice is visible rather than hidden.",
    "父母": "Parents -> D5 (roots). Its secondary 'documents/authority' reading is not used.",
}

# --- BaZi Ten God category -> domain
TEN_GOD_DOMAIN = {
    "self": ("D1", "peers, self-assertion, autonomy"),
    "resource": ("D8", "learning, mentors, absorption, credentials"),
    "output": ("D6", "what is produced and expressed"),
    "wealth": ("D3", "income, resources handled, material grip"),
    "officer": ("D2", "structure, office, being answerable, status"),
}
TEN_GOD_SECONDARY = {"output": "D8", "resource": "D9"}

# --- BaZi pillar position -> life area
PILLAR_DOMAIN = {"year": "D5", "month": "D2", "day": "D4", "hour": "D6"}
PILLAR_NOTE = ("Classical palace reading: year = ancestry/early environment, month = parents and "
               "career gate, day branch = the spouse palace, hour = children and late life.")

RULES = {
    "JY-OCC": "Jyotisha: a graha occupies a whole-sign bhava -> prominence in that bhava's domain. "
              "Polarity from the graha's natural benefic/malefic class AND its computed dignity.",
    "JY-LORD": "Jyotisha: the lord of a bhava, wherever it sits, carries that bhava's domain. "
               "Polarity from the lord's dignity, combustion and retrogradation.",
    "JY-D9": "Jyotisha: D9 Navamsa placement -> D4 only. Applied ONLY if the D9 result is stable "
             "across the uncertainty ensemble.",
    "JY-D10": "Jyotisha: D10 Dashamsa placement -> D2 only. Applied ONLY if the D10 result is stable "
              "across the uncertainty ensemble.",
    "JY-YOGA": "Jyotisha: a yoga from the declared whitelist -> the domain(s) named in its own entry.",
    "JY-NAK": "Jyotisha: Moon and Lagna nakshatra -> D1 (disposition) only. Never a domain outcome.",
    "W-OCC": "Western: a traditional planet occupies a whole-sign house -> prominence in that domain. "
             "Polarity from essential dignity + sect status + solar visibility.",
    "W-LORD": "Western: the domicile lord of a house, wherever it sits -> that house's domain. "
              "Polarity from its dignity, sect and angularity.",
    "W-LOT": "Western: the Lot of Fortune's house -> that domain (embodied fortune); the Lot of "
             "Spirit's house -> that domain (chosen action).",
    "W-ASP": "Western: a Ptolemaic aspect within 3° between two domain-bearing significators -> "
             "modifies polarity only. It never creates prominence on its own.",
    "BZ-TG": "BaZi: the weighted Ten-God category census -> its mapped domain. Prominence from the "
             "share of total weight; polarity from Day-Master strength relative to that category.",
    "BZ-PILLAR": "BaZi: a pillar's branch and its hidden stems -> that pillar's life area.",
    "BZ-STRUCT": "BaZi: a branch interaction (clash / harm / punishment / combination) touching a "
                 "pillar -> that pillar's domain, polarity mixed-to-challenging.",
    "ZW-MAJOR": "Zi Wei: a major star in a palace -> that palace's domain. Prominence from the star's "
                "brightness/temple grade; polarity from the star's class and any 四化 on it.",
    "ZW-SIHUA": "Zi Wei: a Four-Transformation lands in a palace -> that palace's domain. "
                "禄/权/科 supportive, 忌 challenging.",
    "ZW-EMPTY": "Zi Wei: a palace with no major star -> NOT a negative. Recorded as 'borrows from "
                "the opposite palace' and given prominence 'low', polarity 'neutral'.",
    "TIMING-JY": "Chronology: a Vimshottari period lord activates the domains of the houses it owns "
                 "and the house it occupies.",
    "TIMING-W": "Chronology: the profected house's domain is activated; the lord of the year's natal "
                "house adds a second domain.",
    "TIMING-BZ": "Chronology: a Da Yun / annual pillar's Ten-God category activates its mapped domain.",
    "TIMING-ZW": "Chronology: the decadal and annual 命宫 palace, and where that period's 四化 land, "
                 "activate those palaces' domains.",
}

# yoga -> (domains, polarity)
YOGA_DOMAIN = {
    "Chandra-Mangala": (["D3"], "mixed",
                        "classically linked to earning drive; classical sources ALSO warn of "
                        "abrasiveness, so polarity is mixed, not positive"),
    "Sunapha": (["D3", "D1"], "supportive", "planet in the 2nd from the Moon"),
    "Anapha": (["D1"], "supportive", "planet in the 12th from the Moon"),
    "Durudhura": (["D1", "D3"], "supportive", "both flanks of the Moon occupied"),
    "Kemadruma": (["D1"], "challenging", "both flanks of the Moon empty"),
    "Gajakesari": (["D1", "D9"], "supportive", "Jupiter in a kendra from the Moon"),
    "Budha-Aditya": (["D8"], "supportive", "Sun and Mercury co-present"),
    "Ruchaka (Pancha Mahapurusha)": (["D1", "D2"], "supportive", ""),
    "Bhadra (Pancha Mahapurusha)": (["D8", "D2"], "supportive", ""),
    "Hamsa (Pancha Mahapurusha)": (["D9", "D1"], "supportive", ""),
    "Malavya (Pancha Mahapurusha)": (["D4", "D1"], "supportive", ""),
    "Sasa (Pancha Mahapurusha)": (["D2", "D1"], "supportive", ""),
    "Raja yoga": (["D2", "D1"], "supportive", "kendra lord + trikona lord co-present"),
    "Dhana yoga": (["D3"], "supportive", "2nd lord + 11th lord co-present"),
    "Viparita Raja yoga - Harsha": (["D7"], "mixed", "gain arriving THROUGH difficulty, not instead of it"),
    "Viparita Raja yoga - Sarala": (["D7"], "mixed", "gain arriving THROUGH difficulty, not instead of it"),
    "Viparita Raja yoga - Vimala": (["D7", "D9"], "mixed", "gain arriving THROUGH difficulty"),
    "Neechabhanga": (["D1"], "mixed", "cancellation of debility is a repair, not an elevation"),
}

# Zi Wei major stars: (class, default polarity)
ZW_STAR_CLASS = {
    "紫微": ("emperor / authority", "supportive"), "天机": ("strategist / motion", "mixed"),
    "太阳": ("radiance / public giving", "supportive"), "武曲": ("metal / execution / finance", "mixed"),
    "天同": ("ease / enjoyment", "supportive"), "廉贞": ("discipline-or-indulgence axis", "mixed"),
    "天府": ("treasury / stewardship", "supportive"), "太阴": ("wealth-store / inwardness", "supportive"),
    "贪狼": ("desire / talent / appetite", "mixed"), "巨门": ("the mouth / dispute / scrutiny", "mixed"),
    "天相": ("the seal / assistance", "supportive"), "天梁": ("elder / shelter / oversight", "supportive"),
    "七杀": ("severance / campaign", "mixed"), "破军": ("breaking and rebuilding", "mixed"),
}
BRIGHTNESS_PROMINENCE = {"庙": "high", "旺": "high", "得": "medium", "利": "medium",
                         "平": "medium", "不": "low", "陷": "low"}
SIHUA_POLARITY = {"禄": "supportive", "权": "supportive", "科": "supportive", "忌": "challenging"}
