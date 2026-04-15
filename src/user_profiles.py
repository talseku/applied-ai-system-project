# REGULAR
# ──────────────────────────────────────────────────────────────────────────────
# 1. High-Energy Pop  🎉
#    Upbeat, danceable party anthems from the 2010s–2020s.
#    Great for social gatherings; no explicit content.
# ──────────────────────────────────────────────────────────────────────────────
HIGH_ENERGY_POP = {
    "top_genres":              ["pop", "electropop", "synthpop"],
    "mood_preferences":        {"upbeat": 1.0, "energetic": 0.9, "happy": 0.8, "party": 0.7},

    "energy_range":            (0.78, 1.00),
    "valence":                 0.85,
    "danceability_preference": 0.90,
    "acousticness":            0.05,       # very little acoustic texture
    "tempo_range_bpm":         (118, 145),
    "preferred_decade_range":  (2010, 2030),

    "prefers_live":            0.1,        # studio cuts only
    "listening_context":       "social",
    "variety_preference":      0.6,        # spread across different artists
    "family_friendly":         True,

    "disliked_genres":         ["metal", "classical", "ambient"],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 2. Chill Lo-Fi  📚
#    Mellow, atmospheric tracks ideal for studying or late-night wind-downs.
#    Acoustic-leaning, slow tempo, low energy.
# ──────────────────────────────────────────────────────────────────────────────
CHILL_LOFI = {
    "top_genres":              ["lofi hip hop", "ambient", "downtempo"],
    "mood_preferences":        {"chill": 1.0, "focused": 0.9, "relaxed": 0.85, "calm": 0.7},

    "energy_range":            (0.10, 0.45),
    "valence":                 0.45,
    "danceability_preference": 0.30,
    "acousticness":            0.70,
    "tempo_range_bpm":         (60, 95),
    "preferred_decade_range":  (2010, 2030),

    "prefers_live":            0.3,
    "listening_context":       "study",
    "variety_preference":      0.4,
    "family_friendly":         True,

    "disliked_genres":         ["metal", "edm", "trap"],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 3. Deep Intense Rock  🎸
#    Hard-hitting guitar-driven music with dark or aggressive moods.
#    Doesn't mind explicit lyrics; values raw/live energy.
# ──────────────────────────────────────────────────────────────────────────────
DEEP_INTENSE_ROCK = {
    "top_genres":              ["rock", "alternative rock", "indie rock"],
    "mood_preferences":        {"intense": 1.0, "aggressive": 0.85, "dark": 0.8, "moody": 0.7},

    "energy_range":            (0.72, 1.00),
    "valence":                 0.25,       # low valence = darker emotional tone
    "danceability_preference": 0.35,
    "acousticness":            0.15,
    "tempo_range_bpm":         (100, 160),
    "preferred_decade_range":  (1990, 2020),

    "prefers_live":            0.7,        # loves the rawness of live recordings
    "listening_context":       "workout",
    "variety_preference":      0.3,
    "family_friendly":         False,

    "disliked_genres":         ["pop", "k-pop", "lofi hip hop", "country pop"],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 4. Late-Night R&B / Neo Soul  🌙
#    Smooth, sensual, and emotionally layered. Perfect for a quiet evening.
#    Moderate tempo, rich vocals, slightly acoustic palette.
# ──────────────────────────────────────────────────────────────────────────────
LATE_NIGHT_RNB = {
    "top_genres":              ["r&b", "neo soul", "contemporary r&b"],
    "mood_preferences":        {"romantic": 1.0, "sensual": 0.9, "chill": 0.7, "melancholic": 0.6},

    "energy_range":            (0.30, 0.65),
    "valence":                 0.50,
    "danceability_preference": 0.60,
    "acousticness":            0.40,
    "tempo_range_bpm":         (70, 110),
    "preferred_decade_range":  (2000, 2030),

    "prefers_live":            0.4,
    "listening_context":       "commute",
    "variety_preference":      0.5,
    "family_friendly":         False,

    "disliked_genres":         ["metal", "edm", "country"],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 5. Morning Workout Hip-Hop  🏋️
#    High-tempo trap and hip-hop to keep the energy up in the gym.
#    Danceability matters; wants variety across artists.
# ──────────────────────────────────────────────────────────────────────────────
MORNING_WORKOUT_HIPHOP = {
    "top_genres":              ["hip hop", "trap", "drill"],
    "mood_preferences":        {"hype": 1.0, "energetic": 0.95, "excited": 0.8, "party": 0.65},

    "energy_range":            (0.80, 1.00),
    "valence":                 0.65,
    "danceability_preference": 0.85,
    "acousticness":            0.05,
    "tempo_range_bpm":         (130, 175),
    "preferred_decade_range":  (2015, 2030),

    "prefers_live":            0.1,
    "listening_context":       "workout",
    "variety_preference":      0.7,        # high variety — no back-to-back same artist
    "family_friendly":         False,

    "disliked_genres":         ["classical", "ambient", "folk", "country"],
    "disliked_artists":        [],
}

# ADVERSARIAL
# ──────────────────────────────────────────────────────────────────────────────
# 1. "Sad Sprinter"  😢💨
#    CONFLICT: high energy + aggressive tempo vs. sad/melancholic mood & low valence.
#
#    What to watch for:
#    - Mood weight (0.21) vs energy weight (0.17) are close — does mood actually
#      win, or does energy drag happy/hype songs to the top anyway?
#    - A song with energy=0.95 and mood="energetic" will score near-perfect on
#      energy but near-zero on mood.  The scorer should NOT reward it overall,
#      but if the weights aren't balanced it might sneak through.
#    - Check whether any recommended song has valence > 0.6 (a sign that the
#      low-valence preference was ignored).
# ──────────────────────────────────────────────────────────────────────────────
SAD_SPRINTER = {
    "top_genres":              ["rock", "alternative rock"],
    "mood_preferences":        {"sad": 1.0, "melancholic": 0.9, "moody": 0.7},

    "energy_range":            (0.85, 1.00),   # ← high energy ...
    "valence":                 0.10,           # ← ... but very dark/sad valence
    "danceability_preference": 0.70,
    "acousticness":            0.15,
    "tempo_range_bpm":         (140, 180),     # ← fast tempo conflicts with "sad"

    "prefers_live":            0.5,
    "listening_context":       "workout",
    "variety_preference":      0.3,
    "family_friendly":         False,

    "disliked_genres":         [],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 2. "Genre Nihilist"  🤷
#    CONFLICT: top_genres list is empty; disliked_genres blocks almost everything.
#
#    What to watch for:
#    - With no preferred genres, every song falls through to the GENRE_SIMILARITY
#      default of 0.25 (or worse if it's in a disliked genre family).
#    - Does the scorer gracefully return k results from the tiny remaining pool,
#      or does it crash / return fewer than k?
#    - Are the results totally arbitrary (all scores clumped near 0.25 * 0.19)?
#    - Does the variety reranker behave correctly on a near-empty filtered list?
# ──────────────────────────────────────────────────────────────────────────────
GENRE_NIHILIST = {
    "top_genres":              [],            # ← no genre preference at all
    "mood_preferences":        {"happy": 1.0},

    "energy_range":            (0.40, 0.70),
    "valence":                 0.70,
    "danceability_preference": 0.60,
    "acousticness":            0.30,
    "tempo_range_bpm":         (90, 130),
    "preferred_decade_range":  (2000, 2030),

    "prefers_live":            0.5,
    "listening_context":       "commute",
    "variety_preference":      0.5,
    "family_friendly":         False,

    # Block most major genres — only niche/unlisted ones survive the filter
    "disliked_genres":         ["pop", "rock", "hip hop", "r&b", "edm",
                                "country", "jazz", "classical", "metal"],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 3. "Impossible Tempo"  🎼
#    CONFLICT: tempo_range_bpm window is only 2 BPM wide — nearly no song fits.
#
#    What to watch for:
#    - SIGMA_TEMPO = 15.0, so Gaussian decay is gradual.  A song at 108 BPM
#      will still score ~0.96 on tempo even though the window is 100–102.
#      Is that intentional leniency, or a bug that lets totally wrong-tempo
#      songs rank first?
#    - If the window were honoured strictly, the list should be near-random;
#      with sigma=15 it becomes effectively meaningless.  Worth knowing.
#    - Cross-check: do all returned songs cluster near 101 BPM or are they
#      scattered across the full tempo range?
# ──────────────────────────────────────────────────────────────────────────────
IMPOSSIBLE_TEMPO = {
    "top_genres":              ["pop", "indie pop"],
    "mood_preferences":        {"happy": 1.0, "upbeat": 0.8},

    "energy_range":            (0.55, 0.80),
    "valence":                 0.75,
    "danceability_preference": 0.70,
    "acousticness":            0.20,
    "tempo_range_bpm":         (100, 102),    # ← 2 BPM window; almost nothing qualifies

    "prefers_live":            0.2,
    "listening_context":       "social",
    "variety_preference":      0.4,
    "family_friendly":         True,

    "disliked_genres":         [],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 4. "Context Hijack"  🔀
#    CONFLICT: explicit numerical prefs directly contradict the listening_context
#    adjustments; tests whether the 70/30 blend produces a sensible middle ground
#    or a nonsensical franken-range.
#
#    What to watch for:
#    - listening_context="sleep" pushes energy to (0.00–0.30) and tempo to
#      (50–80), but the user has set energy_range=(0.85–1.00) and
#      tempo_range_bpm=(150–180).
#    - After blending (70% user / 30% context), the effective energy range
#      becomes ~(0.595–0.79) and tempo ~(120–141) — a "commute" zone that
#      neither preference asked for.
#    - Do the recommendations actually reflect that blended middle range, or
#      does one side dominate?  Check the song energy & BPM values.
# ──────────────────────────────────────────────────────────────────────────────
CONTEXT_HIJACK = {
    "top_genres":              ["edm", "house"],
    "mood_preferences":        {"energetic": 1.0, "hype": 0.8},

    "energy_range":            (0.85, 1.00),   # ← extreme high ...
    "valence":                 0.80,
    "danceability_preference": 0.90,
    "acousticness":            0.05,
    "tempo_range_bpm":         (150, 180),     # ← blazing tempo ...

    "prefers_live":            0.1,
    "listening_context":       "sleep",        # ← ... but context says wind-down
    "context_strength":        0.3,            # default blend ratio, kept explicit
    "variety_preference":      0.5,
    "family_friendly":         False,

    "disliked_genres":         [],
    "disliked_artists":        [],
}

# ──────────────────────────────────────────────────────────────────────────────
# 5. "Decade Paradox"  ⏳
#    CONFLICT: preferred_decade_range is in the past (1900–1950), which likely
#    matches zero or near-zero songs in a modern catalogue.  Also tests whether
#    SIGMA_DECADE (10 years) gracefully degrades scores rather than hard-zeroing.
#
#    What to watch for:
#    - Every song in a modern dataset has decade >= 1960, which is 10+ years
#      outside the window — right at the 1-sigma boundary where Gaussian score
#      ≈ 0.61.  Songs from the 1970s (30 yrs out) get ~0.011 on decade alone.
#    - Does the decade mismatch tank total scores so badly that the variety
#      reranker produces a seemingly random list?
#    - Are scores suspiciously uniform (all within a tight band), suggesting
#      the decade component has effectively cancelled out as a differentiator?
#    - Bonus: family_friendly=True here; confirm no explicit songs appear.
# ──────────────────────────────────────────────────────────────────────────────
DECADE_PARADOX = {
    "top_genres":              ["jazz", "soul", "folk"],
    "mood_preferences":        {"nostalgic": 1.0, "calm": 0.8, "peaceful": 0.7},

    "energy_range":            (0.20, 0.55),
    "valence":                 0.55,
    "danceability_preference": 0.40,
    "acousticness":            0.75,
    "tempo_range_bpm":         (70, 110),
    "preferred_decade_range":  (1900, 1950),   # ← pre-dates virtually every song

    "prefers_live":            0.6,
    "listening_context":       "study",
    "variety_preference":      0.4,
    "family_friendly":         True,

    "disliked_genres":         ["metal", "edm", "trap", "drill"],
    "disliked_artists":        [],
}