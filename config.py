"""
Masters Pool 2026 — Configuration
All golfer data, tiers, odds, pool rules, and constraints.
"""

# ─── Pool Rules ──────────────────────────────────────────────────────────────
TIERS = {
    "A": {"pick": 3, "alt": 1},
    "B": {"pick": 3, "alt": 1},
    "C": {"pick": 2, "alt": 1},
    "D": {"pick": 2, "alt": 1},
}

# Max 1 of these three in Tier A
RESTRICTED_GROUP = {"J.Rahm", "R. McIlroy", "B. DeChambeau"}

# Scheffler is side-bet only, excluded from main pool
SCHEFFLER_ODDS = 550  # +550

AUGUSTA_PAR = 72
BUY_IN = 100
PAYOUT_WINNER = 0.80
PAYOUT_RUNNER_UP = 0.20

# ─── Golfer Data ─────────────────────────────────────────────────────────────
# name: exact match to "Official Cards" sheet in Excel
# odds: American odds from OddsChecker (InstructionsTiers sheet)

GOLFERS = {
    # ── Tier A: +550 to +4000 (17 golfers) ──
    "S. Scheffler":    {"tier": "A_SIDE", "odds": 550},  # side-bet only
    "J.Rahm":          {"tier": "A", "odds": 1100},
    "R. McIlroy":      {"tier": "A", "odds": 1100},
    "B. DeChambeau":   {"tier": "A", "odds": 1100},
    "L. Åberg":        {"tier": "A", "odds": 1400},
    "X. Schauffele":   {"tier": "A", "odds": 1400},
    "C. Young":        {"tier": "A", "odds": 2000},
    "M. Fitzpatrick":  {"tier": "A", "odds": 2200},
    "T. Fleetwood":    {"tier": "A", "odds": 2200},
    "H. Matsuyama":    {"tier": "A", "odds": 2800},
    "R. MacIntyre":    {"tier": "A", "odds": 3000},
    "C. Morikawa":     {"tier": "A", "odds": 3000},
    "J. Rose":         {"tier": "A", "odds": 3000},
    "P. Reed":         {"tier": "A", "odds": 3300},
    "M.W. Lee":        {"tier": "A", "odds": 3300},
    "V. Hovland":      {"tier": "A", "odds": 4000},
    "J. Spieth":       {"tier": "A", "odds": 4000},
    "B. Koepka":       {"tier": "A", "odds": 4000},

    # ── Tier B: +4500 to +12500 (25 golfers) ──
    "C. Gotterup":     {"tier": "B", "odds": 4500},
    "S.W. Kim":        {"tier": "B", "odds": 5000},
    "R. Henley":       {"tier": "B", "odds": 5500},
    "J. Thomas":       {"tier": "B", "odds": 6000},
    "A. Bhatia":       {"tier": "B", "odds": 6000},
    "P. Cantlay":      {"tier": "B", "odds": 6000},
    "N. Højgaard":     {"tier": "B", "odds": 6600},
    "S. Lowry":        {"tier": "B", "odds": 6600},
    "C. Conners":      {"tier": "B", "odds": 6600},
    "J. J. Spaun":     {"tier": "B", "odds": 6600},
    "J. Day":          {"tier": "B", "odds": 6600},
    "S. Straka":       {"tier": "B", "odds": 6600},
    "T. Hatton":       {"tier": "B", "odds": 6600},
    "J. Knapp":        {"tier": "B", "odds": 6600},
    "S. Burns":        {"tier": "B", "odds": 6600},
    "A. Scott":        {"tier": "B", "odds": 6600},
    "M. McNealy":      {"tier": "B", "odds": 8000},
    "G. Woodland":     {"tier": "B", "odds": 8000},
    "J. Bridgeman":    {"tier": "B", "odds": 8000},
    "M. Penge":        {"tier": "B", "odds": 8000},
    "C. Smith":        {"tier": "B", "odds": 9000},
    "H. English":      {"tier": "B", "odds": 10000},
    "S. Im":           {"tier": "B", "odds": 10000},
    "M. Homa":         {"tier": "B", "odds": 12500},
    "D. Berger":       {"tier": "B", "odds": 12500},

    # ── Tier C: +15000 to +22500 (20 golfers) ──
    "R. Højgaard":     {"tier": "C", "odds": 15000},
    "D. Johnson":      {"tier": "C", "odds": 15000},
    "C. Jarvis":       {"tier": "C", "odds": 15000},
    "W. Clark":        {"tier": "C", "odds": 15000},
    "K. Kitayama":     {"tier": "C", "odds": 15000},
    "B. Griffin":      {"tier": "C", "odds": 15000},
    "R. Gerard":       {"tier": "C", "odds": 15000},
    "B. Harman":       {"tier": "C", "odds": 17500},
    "S. Garcia":       {"tier": "C", "odds": 17500},
    "R. Fox":          {"tier": "C", "odds": 17500},
    "H. Hall":         {"tier": "C", "odds": 20000},
    "A. Noren":        {"tier": "C", "odds": 20000},
    "T. McKibbin":     {"tier": "C", "odds": 20000},
    "A. Rai":          {"tier": "C", "odds": 20000},
    "M. Kim":          {"tier": "C", "odds": 20000},
    "K. Bradley":      {"tier": "C", "odds": 20000},
    "M. McCarty":      {"tier": "C", "odds": 20000},
    "S. Stevens":      {"tier": "C", "odds": 20000},
    "C. Ortiz":        {"tier": "C", "odds": 22500},
    "M. Greyserman":   {"tier": "C", "odds": 22500},

    # ── Tier D: +25000 to +300000 (28 golfers) ──
    "J. Keefer":               {"tier": "D", "odds": 25000},
    "N. Taylor":               {"tier": "D", "odds": 25000},
    "R. Neergaard-Petersen":   {"tier": "D", "odds": 25000},
    "N. Echavarria":           {"tier": "D", "odds": 25000},
    "H.T. Li":                 {"tier": "D", "odds": 25000},
    "A. Potgieter":            {"tier": "D", "odds": 25000},
    "A. Novak":                {"tier": "D", "odds": 25000},
    "S. Valimaki":             {"tier": "D", "odds": 30000},
    "K. Reitan":               {"tier": "D", "odds": 30000},
    "M. Brennan":              {"tier": "D", "odds": 30000},
    "B. Watson":               {"tier": "D", "odds": 35000},
    "C. Schwartzel":           {"tier": "D", "odds": 40000},
    "D. Riley":                {"tier": "D", "odds": 40000},
    "Z. Johnson":              {"tier": "D", "odds": 50000},
    "D. Willett":              {"tier": "D", "odds": 75000},
    "B. Campbell":             {"tier": "D", "odds": 75000},
    "F. Laopakdee":            {"tier": "D", "odds": 100000},
    "N. Kataoka":              {"tier": "D", "odds": 100000},
    "M. Howell":               {"tier": "D", "odds": 100000},
    "E. Fang":                 {"tier": "D", "odds": 150000},
    "A. Cabrera":              {"tier": "D", "odds": 200000},
    "M. Pulcini":              {"tier": "D", "odds": 200000},
    "J. Herrington":           {"tier": "D", "odds": 200000},
    "B. Holtz":                {"tier": "D", "odds": 200000},
    "F. Couples":              {"tier": "D", "odds": 250000},
    "V. Singh":                {"tier": "D", "odds": 250000},
    "M. Weir":                 {"tier": "D", "odds": 300000},
    "J. Olazábal":             {"tier": "D", "odds": 300000},
}


# ─── Competitor Picks (from Official Cards tab) ─────────────────────────────
# Parsed from the Excel spreadsheet
COMPETITOR_ENTRIES = {
    "Drew Hartman": {
        "A": ["R. McIlroy", "L. Åberg", "X. Schauffele"],
        "A_alt": "C. Morikawa",
        "B": ["A. Bhatia", "C. Conners", "M. Homa"],
        "B_alt": "C. Smith",
        "C": ["W. Clark", "B. Harman"],
        "C_alt": "K. Kitayama",
        "D": ["Z. Johnson", "N. Taylor"],
        "D_alt": "C. Schwartzel",
    },
    "Chad Hartman": {
        "A": ["J.Rahm", "M. Fitzpatrick", "X. Schauffele"],
        "A_alt": "T. Fleetwood",
        "B": ["R. Henley", "N. Højgaard", "M. McNealy"],
        "B_alt": "J. Thomas",
        "C": ["B. Harman", "H. Hall"],
        "C_alt": "M. Kim",
        "D": ["A. Novak", "A. Potgieter"],
        "D_alt": "C. Schwartzel",
    },
    "Sean Harnett": {
        "A": ["J.Rahm", "X. Schauffele", "L. Åberg"],
        "A_alt": "H. Matsuyama",
        "B": ["S.W. Kim", "N. Højgaard", "A. Bhatia"],
        "B_alt": "R. Henley",
        "C": ["R. Højgaard", "K. Kitayama"],
        "C_alt": "A. Rai",
        "D": ["N. Taylor", "R. Neergaard-Petersen"],
        "D_alt": "K. Reitan",
    },
    "Dan Kelly": {
        "A": ["J.Rahm", "L. Åberg", "C. Young"],
        "A_alt": "T. Fleetwood",
        "B": ["J. Knapp", "N. Højgaard", "C. Gotterup"],
        "B_alt": "A. Scott",
        "C": ["M. Greyserman", "M. McCarty"],
        "C_alt": "T. McKibbin",
        "D": ["R. Neergaard-Petersen", "J. Keefer"],
        "D_alt": "N. Kataoka",
    },
    "Connor McGinty": {
        "A": ["R. McIlroy", "L. Åberg", "C. Young"],
        "A_alt": "J. Rose",
        "B": ["C. Gotterup", "A. Bhatia", "J. J. Spaun"],
        "B_alt": "J. Knapp",
        "C": ["W. Clark", "K. Bradley"],
        "C_alt": "A. Rai",
        "D": ["R. Neergaard-Petersen", "N. Taylor"],
        "D_alt": "N. Echavarria",
    },
    "Big Sexy": {
        "A": ["B. DeChambeau", "L. Åberg", "P. Reed"],
        "A_alt": "X. Schauffele",
        "B": ["S.W. Kim", "S. Im", "P. Cantlay"],
        "B_alt": "S. Lowry",
        "C": ["R. Højgaard", "B. Harman"],
        "C_alt": "M. McCarty",
        "D": ["N. Taylor", "Z. Johnson"],
        "D_alt": "D. Willett",
    },
    "The Judge": {
        "A": ["M. Fitzpatrick", "X. Schauffele", "J.Rahm"],
        "A_alt": "L. Åberg",
        "B": ["J. Knapp", "J. Bridgeman", "C. Gotterup"],
        "B_alt": "N. Højgaard",
        "C": ["K. Kitayama", "M. Kim"],
        "C_alt": "H. Hall",
        "D": ["N. Taylor", "R. Neergaard-Petersen"],
        "D_alt": "C. Schwartzel",
    },
    "Jed Barson": {
        "A": ["M. Fitzpatrick", "X. Schauffele", "J.Rahm"],
        "A_alt": "L. Åberg",  # duplication intentional if data shows this
        "B": ["J. Knapp", "J. Bridgeman", "C. Gotterup"],
        "B_alt": "N. Højgaard",
        "C": ["K. Kitayama", "M. Kim"],
        "C_alt": "H. Hall",
        "D": ["N. Taylor", "R. Neergaard-Petersen"],
        "D_alt": "C. Schwartzel",
    },
    "Simard": {
        "A": ["B. DeChambeau", "L. Åberg", "C. Young"],
        "A_alt": "M. Fitzpatrick",
        "B": ["C. Gotterup", "J. Knapp", "P. Cantlay"],
        "B_alt": "R. Henley",
        "C": ["K. Kitayama", "R. Højgaard"],
        "C_alt": "A. Noren",
        "D": ["N. Echavarria", "H.T. Li"],
        "D_alt": "N. Taylor",
    },
    "TC Goad": {
        "A": ["B. DeChambeau", "L. Åberg", "C. Young"],  # placeholder if blank
        "A_alt": "M. Fitzpatrick",
        "B": ["C. Gotterup", "J. Knapp", "P. Cantlay"],
        "B_alt": "R. Henley",
        "C": ["K. Kitayama", "R. Højgaard"],
        "C_alt": "A. Noren",
        "D": ["N. Echavarria", "H.T. Li"],
        "D_alt": "N. Taylor",
    },
    "French": {
        "A": ["B. DeChambeau", "P. Reed", "J. Rose"],
        "A_alt": "X. Schauffele",
        "B": ["C. Conners", "J. Day", "A. Scott"],
        "B_alt": "A. Bhatia",
        "C": ["W. Clark", "K. Bradley"],
        "C_alt": "K. Kitayama",
        "D": ["C. Schwartzel", "D. Willett"],
        "D_alt": "N. Taylor",
    },
    "McLeod": {
        "A": ["B. DeChambeau", "L. Åberg", "C. Young"],
        "A_alt": "J. Rose",
        "B": ["J. J. Spaun", "S. Im", "S.W. Kim"],
        "B_alt": "A. Bhatia",
        "C": ["R. Højgaard", "B. Harman"],
        "C_alt": "W. Clark",
        "D": ["B. Watson", "Z. Johnson"],
        "D_alt": "J. Olazábal",
    },
    "Tyson": {
        "A": ["B. DeChambeau", "J. Rose", "H. Matsuyama"],
        "A_alt": "C. Young",
        "B": ["H. English", "S.W. Kim", "A. Scott"],
        "B_alt": "J. Thomas",
        "C": ["B. Griffin", "B. Harman"],
        "C_alt": "R. Fox",
        "D": ["Z. Johnson", "D. Willett"],
        "D_alt": "E. Fang",
    },
    "Ben Holland": {
        "A": ["B. DeChambeau", "L. Åberg", "X. Schauffele"],
        "A_alt": "T. Fleetwood",
        "B": ["A. Bhatia", "C. Conners", "J. Bridgeman"],
        "B_alt": "S. Lowry",
        "C": ["B. Griffin", "M. McCarty"],
        "C_alt": "A. Rai",
        "D": ["N. Taylor", "K. Reitan"],
        "D_alt": "C. Schwartzel",
    },
    "Ausmosis Jones": {
        "A": ["B. DeChambeau", "B. Koepka", "L. Åberg"],
        "A_alt": "C. Young",
        "B": ["J. J. Spaun", "S. Lowry", "G. Woodland"],
        "B_alt": "C. Gotterup",
        "C": ["W. Clark", "B. Griffin"],
        "C_alt": "K. Bradley",
        "D": ["J. Keefer", "H.T. Li"],
        "D_alt": "B. Campbell",
    },
    "Peter Wiggum": {
        "A": ["B. DeChambeau", "X. Schauffele", "L. Åberg"],
        "A_alt": "C. Morikawa",
        "B": ["S. Lowry", "P. Cantlay", "C. Conners"],
        "B_alt": "S.W. Kim",
        "C": ["B. Harman", "R. Fox"],
        "C_alt": "H. Hall",
        "D": ["N. Taylor", "H.T. Li"],
        "D_alt": "R. Neergaard-Petersen",
    },
    "Freddie Fletcha": {
        "A": ["J.Rahm", "X. Schauffele", "L. Åberg"],
        "A_alt": "C. Young",
        "B": ["J. Knapp", "A. Bhatia", "S.W. Kim"],
        "B_alt": "M. Homa",
        "C": ["R. Gerard", "K. Kitayama"],
        "C_alt": "B. Harman",
        "D": ["J. Keefer", "N. Taylor"],
        "D_alt": "A. Potgieter",
    },
    "Noah Smith": {
        "A": ["B. DeChambeau", "M.W. Lee", "X. Schauffele"],
        "A_alt": "B. Koepka",
        "B": ["M. Homa", "A. Bhatia", "A. Scott"],
        "B_alt": "J. Thomas",
        "C": ["W. Clark", "S. Garcia"],
        "C_alt": "D. Johnson",
        "D": ["S. Valimaki", "M. Brennan"],
        "D_alt": "A. Novak",
    },
    "John Lee": {
        "A": ["J.Rahm", "L. Åberg", "X. Schauffele"],
        "A_alt": "M. Fitzpatrick",
        "B": ["C. Conners", "S. Lowry", "A. Bhatia"],
        "B_alt": "P. Cantlay",
        "C": ["R. Højgaard", "B. Harman"],
        "C_alt": "D. Johnson",
        "D": ["N. Taylor", "N. Echavarria"],
        "D_alt": "S. Valimaki",
    },
    "VP": {
        "A": ["B. DeChambeau", "L. Åberg", "M. Fitzpatrick"],
        "A_alt": "M.W. Lee",
        "B": ["S.W. Kim", "A. Bhatia", "J. Knapp"],
        "B_alt": "S. Lowry",
        "C": ["W. Clark", "K. Bradley"],
        "C_alt": "D. Johnson",
        "D": ["A. Potgieter", "V. Singh"],
        "D_alt": "F. Couples",
    },
    "Jeff Holland": {
        "A": ["C. Young", "T. Fleetwood", "L. Åberg"],
        "A_alt": "J. Rose",
        "B": ["J. J. Spaun", "G. Woodland", "A. Bhatia"],
        "B_alt": "C. Gotterup",
        "C": ["W. Clark", "K. Bradley"],
        "C_alt": "B. Harman",
        "D": ["A. Potgieter", "N. Taylor"],
        "D_alt": "D. Willett",
    },
    "Kris Kwiatkowski": {
        "A": ["R. McIlroy", "L. Åberg", "J. Rose"],
        "A_alt": "X. Schauffele",
        "B": ["A. Bhatia", "S. Lowry", "J. J. Spaun"],
        "B_alt": "M. Homa",
        "C": ["R. Højgaard", "A. Rai"],
        "C_alt": "K. Bradley",
        "D": ["N. Echavarria", "D. Willett"],
        "D_alt": "B. Watson",
    },
}


# ─── Utility Functions ───────────────────────────────────────────────────────

def american_odds_to_implied_prob(odds: int) -> float:
    """Convert positive American odds to implied probability."""
    return 100.0 / (odds + 100.0)


def get_tier_golfers(tier: str) -> dict:
    """Return {name: data} for all golfers in a given tier."""
    return {name: data for name, data in GOLFERS.items() if data["tier"] == tier}


def compute_ownership(tier: str) -> dict:
    """Compute ownership % for each golfer in a tier across all competitor entries."""
    tier_golfers = set(get_tier_golfers(tier).keys())
    n_entries = len(COMPETITOR_ENTRIES)
    counts = {name: 0 for name in tier_golfers}

    for entry in COMPETITOR_ENTRIES.values():
        picks = entry.get(tier, [])
        for golfer in picks:
            if golfer in counts:
                counts[golfer] += 1

    return {name: count / n_entries for name, count in counts.items()}


def validate_card(card: dict) -> list:
    """Validate a card against all pool rules. Returns list of violations."""
    violations = []

    # Check tier counts
    for tier, rules in TIERS.items():
        picks = card.get(tier, [])
        if len(picks) != rules["pick"]:
            violations.append(f"Tier {tier}: expected {rules['pick']} picks, got {len(picks)}")
        alt = card.get(f"{tier}_alt")
        if alt is None:
            violations.append(f"Tier {tier}: missing alternate")

    # Check restricted group
    tier_a_picks = card.get("A", [])
    restricted_count = sum(1 for g in tier_a_picks if g in RESTRICTED_GROUP)
    if restricted_count > 1:
        violations.append(f"Tier A: {restricted_count} restricted golfers (max 1 of Rahm/Rory/Bryson)")

    # Check Scheffler not in main picks
    all_picks = []
    for tier in TIERS:
        all_picks.extend(card.get(tier, []))
        alt = card.get(f"{tier}_alt")
        if alt:
            all_picks.append(alt)
    if "S. Scheffler" in all_picks:
        violations.append("Scheffler is side-bet only, cannot be in main card")

    # Check all golfers exist and are in correct tier
    for tier in TIERS:
        for golfer in card.get(tier, []):
            if golfer not in GOLFERS:
                violations.append(f"Unknown golfer: {golfer}")
            elif GOLFERS[golfer]["tier"] != tier:
                violations.append(f"{golfer} is in tier {GOLFERS[golfer]['tier']}, not {tier}")

    return violations


# ─── Name Alias Map (for matching across data sources) ──────────────────────
NAME_ALIASES = {
    "Scottie Scheffler": "S. Scheffler",
    "Jon Rahm": "J.Rahm",
    "Rory McIlroy": "R. McIlroy",
    "Bryson DeChambeau": "B. DeChambeau",
    "Ludvig Åberg": "L. Åberg",
    "Ludvig Aberg": "L. Åberg",
    "Xander Schauffele": "X. Schauffele",
    "Cameron Young": "C. Young",
    "Matt Fitzpatrick": "M. Fitzpatrick",
    "Matthew Fitzpatrick": "M. Fitzpatrick",
    "Tommy Fleetwood": "T. Fleetwood",
    "Hideki Matsuyama": "H. Matsuyama",
    "Robert MacIntyre": "R. MacIntyre",
    "Collin Morikawa": "C. Morikawa",
    "Justin Rose": "J. Rose",
    "Patrick Reed": "P. Reed",
    "Min Woo Lee": "M.W. Lee",
    "Viktor Hovland": "V. Hovland",
    "Jordan Spieth": "J. Spieth",
    "Brooks Koepka": "B. Koepka",
    "Chris Gotterup": "C. Gotterup",
    "Si Woo Kim": "S.W. Kim",
    "Tom Kim": "S.W. Kim",  # sometimes listed this way
    "Russell Henley": "R. Henley",
    "Justin Thomas": "J. Thomas",
    "Akshay Bhatia": "A. Bhatia",
    "Patrick Cantlay": "P. Cantlay",
    "Nicolai Højgaard": "N. Højgaard",
    "Nicolai Hojgaard": "N. Højgaard",
    "Shane Lowry": "S. Lowry",
    "Corey Conners": "C. Conners",
    "J.J. Spaun": "J. J. Spaun",
    "JJ Spaun": "J. J. Spaun",
    "Jason Day": "J. Day",
    "Sepp Straka": "S. Straka",
    "Tyrrell Hatton": "T. Hatton",
    "Jake Knapp": "J. Knapp",
    "Sam Burns": "S. Burns",
    "Adam Scott": "A. Scott",
    "Maverick McNealy": "M. McNealy",
    "Gary Woodland": "G. Woodland",
    "Jacob Bridgeman": "J. Bridgeman",
    "Matt Penge": "M. Penge",
    "Cameron Smith": "C. Smith",
    "Harris English": "H. English",
    "Sungjae Im": "S. Im",
    "Max Homa": "M. Homa",
    "Daniel Berger": "D. Berger",
    "Rasmus Højgaard": "R. Højgaard",
    "Rasmus Hojgaard": "R. Højgaard",
    "Dustin Johnson": "D. Johnson",
    "Christo Jarvis": "C. Jarvis",
    "Wyndham Clark": "W. Clark",
    "Kurt Kitayama": "K. Kitayama",
    "Ben Griffin": "B. Griffin",
    "Romain Gerard": "R. Gerard",
    "Brian Harman": "B. Harman",
    "Sergio Garcia": "S. Garcia",
    "Ryan Fox": "R. Fox",
    "Harry Hall": "H. Hall",
    "Alex Noren": "A. Noren",
    "Tom McKibbin": "T. McKibbin",
    "Aaron Rai": "A. Rai",
    "Michael Kim": "M. Kim",
    "Keegan Bradley": "K. Bradley",
    "Matt McCarty": "M. McCarty",
    "Stewart Stevens": "S. Stevens",
    "Carlos Ortiz": "C. Ortiz",
    "Max Greyserman": "M. Greyserman",
    "Josh Keefer": "J. Keefer",
    "Nick Taylor": "N. Taylor",
    "Rasmus Neergaard-Petersen": "R. Neergaard-Petersen",
    "Nico Echavarria": "N. Echavarria",
    "H.T. Li": "H.T. Li",
    "Aldrich Potgieter": "A. Potgieter",
    "Andrew Novak": "A. Novak",
    "Sami Valimaki": "S. Valimaki",
    "Kristoffer Reitan": "K. Reitan",
    "Michael Brennan": "M. Brennan",
    "Bubba Watson": "B. Watson",
    "Charl Schwartzel": "C. Schwartzel",
    "Davis Riley": "D. Riley",
    "Zach Johnson": "Z. Johnson",
    "Danny Willett": "D. Willett",
    "Ben Campbell": "B. Campbell",
    "Fred Laopakdee": "F. Laopakdee",
    "Naoki Kataoka": "N. Kataoka",
    "Charles Howell III": "M. Howell",
    "Charles Howell": "M. Howell",
    "Eugene Fang": "E. Fang",
    "Angel Cabrera": "A. Cabrera",
    "Marco Pulcini": "M. Pulcini",
    "Joe Herrington": "J. Herrington",
    "Brian Holtz": "B. Holtz",
    "Fred Couples": "F. Couples",
    "Vijay Singh": "V. Singh",
    "Mike Weir": "M. Weir",
    "Jose Maria Olazabal": "J. Olazábal",
    "José María Olazábal": "J. Olazábal",
}

# Reverse alias map for lookups
REVERSE_ALIASES = {}
for full_name, short_name in NAME_ALIASES.items():
    if short_name not in REVERSE_ALIASES:
        REVERSE_ALIASES[short_name] = []
    REVERSE_ALIASES[short_name].append(full_name)


def resolve_name(name: str) -> str:
    """Resolve a golfer name to the canonical form used in GOLFERS dict."""
    if name in GOLFERS:
        return name
    if name in NAME_ALIASES:
        return NAME_ALIASES[name]
    # Try case-insensitive match
    name_lower = name.lower().strip()
    for alias, canonical in NAME_ALIASES.items():
        if alias.lower() == name_lower:
            return canonical
    for golfer in GOLFERS:
        if golfer.lower() == name_lower:
            return golfer
    return name  # return as-is if no match


if __name__ == "__main__":
    # Validation
    tier_counts = {}
    for name, data in GOLFERS.items():
        tier = data["tier"]
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

    print("=== Pool Configuration ===")
    print(f"Total golfers: {len(GOLFERS)}")
    for tier, count in sorted(tier_counts.items()):
        print(f"  Tier {tier}: {count} golfers")

    print(f"\nRestricted group (max 1 in Tier A): {RESTRICTED_GROUP}")
    print(f"Competitor entries: {len(COMPETITOR_ENTRIES)}")

    print("\n=== Ownership by Tier ===")
    for tier in ["A", "B", "C", "D"]:
        ownership = compute_ownership(tier)
        sorted_own = sorted(ownership.items(), key=lambda x: -x[1])
        print(f"\nTier {tier}:")
        for name, pct in sorted_own[:5]:
            print(f"  {name}: {pct:.0%}")

    # Validate all competitor entries
    print("\n=== Entry Validation ===")
    for entry_name, card in COMPETITOR_ENTRIES.items():
        violations = validate_card(card)
        if violations:
            print(f"  {entry_name}: {violations}")
        else:
            print(f"  {entry_name}: ✓")
