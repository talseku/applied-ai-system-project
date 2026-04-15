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