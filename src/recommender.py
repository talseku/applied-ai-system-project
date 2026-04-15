import csv
import math
from typing import List, Dict, Tuple, Optional, Union
from dataclasses import dataclass, field

# --- Weights (must sum to 1.0) ---
WEIGHTS = {
    "genre":        0.19,
    "mood":         0.21,
    "energy":       0.17,
    "valence":      0.12,
    "danceability": 0.09,
    "acousticness": 0.03,
    "tempo":        0.08,
    "decade":       0.10,
    "is_live":      0.01,
}

# Tiered Gaussian tolerances for 0–1 normalised features — wider sigma for lower-weight features
# so near-misses on minor attributes don't disproportionately tank the score.
SIGMA_BY_FEATURE = {
    "energy":       0.20,   # high-weight  (0.17)
    "valence":      0.25,   # mid-weight   (0.12)
    "danceability": 0.25,   # mid-weight   (0.09)
    "acousticness": 0.35,   # low-weight   (0.03)
}
SIGMA_TEMPO  = 15.0   # Gaussian tolerance for tempo (BPM)
SIGMA_DECADE = 10.0   # Gaussian tolerance for decade (years outside preferred range)

# Multiplier applied to genre score by rank position in top_genres list
GENRE_RANK_WEIGHTS = [1.0, 0.7, 0.5, 0.3]

# Context → default feature ranges applied when user hasn't specified them
CONTEXT_ADJUSTMENTS: Dict[str, Dict] = {
    "workout": {"energy_range": (0.70, 1.00), "tempo_range_bpm": (120, 170), "danceability_preference": 0.80},
    "study":   {"energy_range": (0.15, 0.50), "tempo_range_bpm": (60,  100)},
    "commute": {"energy_range": (0.40, 0.75), "tempo_range_bpm": (90,  130)},
    "social":  {"energy_range": (0.60, 0.95), "tempo_range_bpm": (100, 145), "danceability_preference": 0.80},
    "sleep":   {"energy_range": (0.00, 0.30), "tempo_range_bpm": (50,   80)},
}

# Partial credit for related genres. Keys are sorted tuples — order doesn't matter.
GENRE_SIMILARITY: Dict[Tuple[str, str], float] = {

    # --- SAME GENRE FAMILIES (very high) ---
    ("indie pop", "pop"): 0.9,
    ("bedroom pop", "indie pop"): 0.9,
    ("synthpop", "electropop"): 0.9,

    ("alternative rock", "rock"): 0.9,
    ("indie rock", "alternative rock"): 0.85,
    ("punk", "pop punk"): 0.85,

    ("trap", "hip hop"): 0.95,
    ("drill", "trap"): 0.85,
    ("boom bap", "hip hop"): 0.85,

    ("neo soul", "r&b"): 0.9,
    ("contemporary r&b", "r&b"): 0.95,
    ("funk", "soul"): 0.85,

    ("house", "edm"): 0.85,
    ("tech house", "house"): 0.9,
    ("deep house", "house"): 0.9,
    ("dubstep", "edm"): 0.8,

    ("country pop", "country"): 0.85,
    ("alt country", "country"): 0.9,
    ("americana", "folk"): 0.85,

    ("smooth jazz", "jazz"): 0.9,
    ("bebop", "jazz"): 0.9,

    ("latin pop", "pop"): 0.8,
    ("reggaeton", "latin"): 0.9,

    # --- WITHIN CLUSTERS (high/moderate) ---
    ("rock", "country"): 0.7,
    ("rock", "r&b"): 0.65,
    ("country", "folk"): 0.75,
    ("r&b", "soul"): 0.8,

    ("hip hop", "r&b"): 0.55,
    ("trap", "r&b"): 0.6,

    ("edm", "pop"): 0.6,
    ("house", "pop"): 0.5,

    ("latin", "pop"): 0.6,
    ("afrobeats", "hip hop"): 0.55,

    # --- CROSS CLUSTER HYBRIDS ---
    ("indie pop", "indie rock"): 0.7,
    ("hyperpop", "pop"): 0.7,
    ("hyperpop", "electronic"): 0.6,

    ("lofi hip hop", "ambient"): 0.7,
    ("ambient", "downtempo"): 0.85,

    ("jazz fusion", "rock"): 0.6,

    ("k-pop", "pop"): 0.85,
    ("k-pop", "hip hop"): 0.5,

    # --- LOW SIMILARITY ---
    ("classical", "hip hop"): 0.2,
    ("metal", "jazz"): 0.25,
    ("country", "edm"): 0.3,
    ("ambient", "metal"): 0.2,
}

# Partial credit for related moods.
MOOD_SIMILARITY: Dict[Tuple[str, str], float] = {

    # --- CALM / LOW ENERGY CLUSTER ---
    ("chill", "relaxed"):        0.9,
    ("chill", "calm"):           0.85,
    ("relaxed", "peaceful"):     0.9,
    ("calm", "ambient"):         0.85,
    ("peaceful", "ambient"):     0.8,

    # Focus overlaps with calm but more cognitive
    ("chill", "focused"):        0.6,
    ("focused", "relaxed"):      0.5,
    ("focused", "studying"):     0.9,
    ("focused", "productive"):   0.85,

    # --- HAPPY / POSITIVE ENERGY ---
    ("happy", "joyful"):         0.95,
    ("happy", "upbeat"):         0.85,
    ("upbeat", "excited"):       0.85,
    ("excited", "energetic"):    0.9,
    ("energetic", "party"):      0.85,
    ("party", "hype"):           0.9,

    # Happy ↔ relaxed overlap
    ("happy", "relaxed"):        0.5,
    ("upbeat", "chill"):         0.4,

    # --- DARK / LOW VALENCE ---
    ("moody", "melancholic"):    0.9,
    ("melancholic", "sad"):      0.9,
    ("moody", "dark"):           0.85,
    ("sad", "nostalgic"):        0.7,
    ("nostalgic", "dreamy"):     0.75,
    ("dreamy", "ethereal"):      0.85,

    # --- INTENSE / HIGH ENERGY NEGATIVE ---
    ("intense", "aggressive"):   0.9,
    ("aggressive", "angry"):     0.9,
    ("intense", "angry"):        0.85,
    ("hype", "intense"):         0.7,

    # --- ROMANTIC / EMOTIONAL ---
    ("romantic", "sensual"):     0.9,
    ("romantic", "dreamy"):      0.7,
    ("sensual", "chill"):        0.6,

    # --- CROSS-CLUSTER RELATIONSHIPS ---
    ("chill", "nostalgic"):      0.65,
    ("relaxed", "dreamy"):       0.7,
    ("focused", "ambient"):      0.6,

    ("happy", "energetic"):      0.75,
    ("happy", "excited"):        0.8,

    ("moody", "intense"):        0.4,
    ("dark", "intense"):         0.5,

    ("sad", "calm"):             0.5,
    ("melancholic", "peaceful"): 0.55,

    # --- LOW SIMILARITY (opposing moods) ---
    ("happy", "sad"):            0.1,
    ("relaxed", "aggressive"):   0.2,
    ("calm", "intense"):         0.2,
    ("peaceful", "angry"):       0.1,
    ("energetic", "sad"):        0.2,
}


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------

def _range_proximity(val: float, low: float, high: float, sigma: float) -> float:
    """1.0 if val is within [low, high]; Gaussian decay from the nearest edge outside."""
    if low <= val <= high:
        return 1.0
    dist = min(abs(val - low), abs(val - high))
    return math.exp(-(dist ** 2) / (2 * sigma ** 2))


def _gaussian_proximity(song_val: float, target: float, sigma: float = 0.20) -> float:
    """Returns 1.0 at a perfect match, decays smoothly as distance grows."""
    return math.exp(-((song_val - target) ** 2) / (2 * sigma ** 2))


def _genre_score(song_genre: str, user_genre: Union[str, List[str]]) -> float:
    """Supports a single preferred genre (str) or a ranked list (list[str])."""
    if isinstance(user_genre, list):
        best = 0.0
        for i, g in enumerate(user_genre):
            rank_factor = GENRE_RANK_WEIGHTS[min(i, len(GENRE_RANK_WEIGHTS) - 1)]
            if song_genre == g:
                score = rank_factor
            else:
                pair = tuple(sorted([song_genre, g]))
                score = GENRE_SIMILARITY.get(pair, 0.25) * rank_factor
            best = max(best, score)
        return best
    else:
        if song_genre == user_genre:
            return 1.0
        pair = tuple(sorted([song_genre, user_genre]))
        return GENRE_SIMILARITY.get(pair, 0.25)


def _mood_score(song_mood: str, user_mood: Union[str, Dict[str, float]]) -> float:
    """Supports a single preferred mood (str) or a weighted dict of moods."""
    if isinstance(user_mood, dict):
        # Normalise so the highest user weight = 1.0; preserves relative priorities
        # without eroding the feature's nominal WEIGHTS share.
        max_w = max(user_mood.values(), default=1.0)
        normalised = {k: v / max_w for k, v in user_mood.items()} if max_w > 0 else user_mood
        best = 0.0
        for mood, weight in normalised.items():
            if song_mood == mood:
                score = 1.0 * weight
            else:
                pair = tuple(sorted([song_mood, mood]))
                sim = MOOD_SIMILARITY.get(pair, 0.0)
                score = sim * weight
            best = max(best, score)
        return min(best, 1.0)
    else:
        if song_mood == user_mood:
            return 1.0
        pair = tuple(sorted([song_mood, user_mood]))
        return MOOD_SIMILARITY.get(pair, 0.0)


def _live_score(is_live: bool, prefers_live: Union[bool, float]) -> float:
    """Maps live/studio preference onto a 0–1 score."""
    p = float(prefers_live)
    return p if is_live else (1.0 - p)


# ---------------------------------------------------------------------------
# Core scoring
# ---------------------------------------------------------------------------

def score_song(song: Dict, user_prefs: Dict) -> Tuple[float, str]:
    """
    Scores a single song against user preferences.
    Returns (total_score, explanation_string).

    Unspecified features contribute a neutral 0.5 so WEIGHTS ratios stay
    stable regardless of profile completeness. WEIGHTS already sum to 1.0,
    so no extra normalisation step is needed.
    A 10% collaborative boost is applied on top of the weighted score.
    """
    feature_scores: Dict[str, float] = {}

    # --- Genre: single string or ranked list ---
    genre_pref = user_prefs.get("top_genres") or user_prefs.get("genre")
    if genre_pref:
        feature_scores["genre"] = _genre_score(song.get("genre", ""), genre_pref)

    # --- Mood: single string or weighted dict ---
    mood_pref = user_prefs.get("mood_preferences") or user_prefs.get("mood")
    if mood_pref:
        feature_scores["mood"] = _mood_score(song.get("mood", ""), mood_pref)

    # --- Energy: range tuple or single float ---
    energy_pref = user_prefs.get("energy_range") or user_prefs.get("energy")
    if energy_pref is not None:
        if isinstance(energy_pref, (tuple, list)):
            feature_scores["energy"] = _range_proximity(song["energy"], energy_pref[0], energy_pref[1], SIGMA_BY_FEATURE["energy"])
        else:
            feature_scores["energy"] = _gaussian_proximity(song["energy"], energy_pref, SIGMA_BY_FEATURE["energy"])

    # --- Valence ---
    if "valence" in user_prefs:
        feature_scores["valence"] = _gaussian_proximity(song["valence"], user_prefs["valence"], SIGMA_BY_FEATURE["valence"])

    # --- Danceability ---
    dance_pref = user_prefs.get("danceability_preference") or user_prefs.get("danceability")
    if dance_pref is not None:
        feature_scores["danceability"] = _gaussian_proximity(song["danceability"], dance_pref, SIGMA_BY_FEATURE["danceability"])

    # --- Acousticness ---
    if "acousticness" in user_prefs:
        feature_scores["acousticness"] = _gaussian_proximity(song["acousticness"], user_prefs["acousticness"], SIGMA_BY_FEATURE["acousticness"])

    # --- Tempo: range tuple ---
    tempo_pref = user_prefs.get("tempo_range_bpm")
    if tempo_pref is not None and "tempo_bpm" in song:
        feature_scores["tempo"] = _range_proximity(song["tempo_bpm"], tempo_pref[0], tempo_pref[1], SIGMA_TEMPO)

    # --- Decade: range tuple ---
    decade_pref = user_prefs.get("preferred_decade_range")
    if decade_pref is not None and "decade" in song:
        feature_scores["decade"] = _range_proximity(song["decade"], decade_pref[0], decade_pref[1], SIGMA_DECADE)

    # --- is_live ---
    live_pref = user_prefs.get("prefers_live")
    if live_pref is not None and "is_live" in song:
        feature_scores["is_live"] = _live_score(song["is_live"], live_pref)

    # Unspecified features contribute neutral 0.5; WEIGHTS sum to 1.0 so no division needed.
    all_scores = {f: feature_scores.get(f, 0.5) for f in WEIGHTS}
    weighted_score = sum(WEIGHTS[f] * all_scores[f] for f in WEIGHTS)

    # 10% collaborative boost from similar-user popularity signal.
    collaborative = song.get("collaborative_score", 0.0)
    total = weighted_score * 0.90 + collaborative * 0.10

    # --- Build explanation (based on features the user actually specified) ---
    reasons = []
    g = feature_scores.get("genre", 0)
    m = feature_scores.get("mood", 0)
    if g == 1.0:
        reasons.append(f"genre match ({song['genre']})")
    elif g > 0:
        reasons.append(f"similar genre ({song['genre']}, score {g:.1f})")
    if m == 1.0:
        reasons.append(f"mood match ({song['mood']})")
    elif m > 0:
        reasons.append(f"similar mood ({song['mood']}, score {m:.1f})")
    for feat, key in (("energy", "energy"), ("valence", "valence"),
                      ("danceability", "danceability"), ("tempo", "tempo_bpm")):
        if feature_scores.get(feat, 0) >= 0.80:
            val = song.get(key)
            if val is not None:
                val_str = f"{val:.2f}" if isinstance(val, float) else str(val)
                reasons.append(f"{feat} close to target ({val_str})")
    if not reasons:
        reasons.append("partial match on numerical features")

    return total, "; ".join(reasons)


# ---------------------------------------------------------------------------
# Variety reranker
# ---------------------------------------------------------------------------

def _rerank_for_variety(
    scored: List[Tuple[Dict, float, str]],
    variety: float,
    pool_size: int,
) -> List[Tuple[Dict, float, str]]:
    """
    Greedy diversity reranker.
    Each time an artist already appears in the result, subsequent songs by that
    artist are penalised proportionally to variety_preference.
    """
    pool = list(scored[:pool_size])
    result: List[Tuple[Dict, float, str]] = []
    artist_counts: Dict[str, int] = {}

    while pool and len(result) < pool_size:
        best_idx, best_adj = 0, -1.0
        for i, (song, score, exp) in enumerate(pool):
            count = artist_counts.get(song["artist"], 0)
            adjusted = score * (1.0 - variety * min(count, 3) * 0.25)
            if adjusted > best_adj:
                best_adj = adjusted
                best_idx = i

        chosen = pool.pop(best_idx)
        result.append(chosen)
        artist_counts[chosen[0]["artist"]] = artist_counts.get(chosen[0]["artist"], 0) + 1

    return result


# ---------------------------------------------------------------------------
# Main recommendation entry point
# ---------------------------------------------------------------------------

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Scores all songs, applies hard filters and reranking, returns top-k.
    Each item is (song, score, explanation).
    """
    # 1. Blend context with user prefs.
    # Keys the user set are blended (70% user / 30% context) via context_strength.
    # Keys the user did not set are filled from context directly.
    prefs = dict(user_prefs)
    context = prefs.get("listening_context")
    context_strength = float(prefs.get("context_strength", 0.3))
    if context and context in CONTEXT_ADJUSTMENTS:
        for key, ctx_val in CONTEXT_ADJUSTMENTS[context].items():
            if key in prefs:
                user_val = prefs[key]
                if isinstance(user_val, tuple) and isinstance(ctx_val, tuple):
                    prefs[key] = (
                        (1 - context_strength) * user_val[0] + context_strength * ctx_val[0],
                        (1 - context_strength) * user_val[1] + context_strength * ctx_val[1],
                    )
                elif isinstance(user_val, (int, float)) and isinstance(ctx_val, (int, float)):
                    prefs[key] = (1 - context_strength) * user_val + context_strength * ctx_val
            else:
                prefs[key] = ctx_val

    # 2. Hard filters
    disliked_genres  = set(prefs.get("disliked_genres", []))
    disliked_artists = set(prefs.get("disliked_artists", []))
    requires_family_friendly = bool(prefs.get("family_friendly", False))

    filtered = [
        s for s in songs
        if s.get("genre", "") not in disliked_genres
        and s.get("artist", "") not in disliked_artists
        and (not requires_family_friendly or not s.get("is_explicit", False))
    ]

    # 3. Score remaining songs; apply content_intensity soft penalty in family_friendly mode.
    scored = []
    for song in filtered:
        total, explanation = score_song(song, prefs)
        if requires_family_friendly:
            total *= (1.0 - song.get("content_intensity", 0.0))
        scored.append((song, total, explanation))
    scored.sort(key=lambda x: x[1], reverse=True)

    # 4. Variety reranking over the full filtered list (not just top k*3).
    variety = float(prefs.get("variety_preference", 0.0))
    if variety > 0.0:
        scored = _rerank_for_variety(scored, variety, len(scored))

    return scored[:k]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_songs(csv_path: str) -> List[Dict]:
    """Loads songs from a CSV file."""
    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id":               int(row["id"]),
                "title":            row["title"],
                "artist":           row["artist"],
                "genre":            row["genre"],
                "mood":             row["mood"],
                "energy":           float(row["energy"]),
                "tempo_bpm":        float(row["tempo_bpm"]),
                "valence":          float(row["valence"]),
                "danceability":     float(row["danceability"]),
                "acousticness":     float(row["acousticness"]),
                "decade":               int(row["decade"]),
                "is_explicit":          row["is_explicit"].strip().lower() == "true",
                "content_intensity":    float(row["content_intensity"]),
                "collaborative_score":  float(row["collaborative_score"]),
                "is_live":              row["is_live"].strip().lower() == "true",
            })
    return songs


# ---------------------------------------------------------------------------
# OOP interface (used by tests/test_recommender.py)
# ---------------------------------------------------------------------------

@dataclass
class Song:
    """Represents a song and its attributes."""
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float
    decade: int = 2020
    is_explicit: bool = False
    content_intensity: float = 0.0
    collaborative_score: float = 0.0
    is_live: bool = False


@dataclass
class UserProfile:
    """Represents a user's taste preferences."""
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool
    disliked_genres: List[str]         = field(default_factory=list)
    disliked_artists: List[str]        = field(default_factory=list)
    top_genres: List[str]              = field(default_factory=list)
    mood_preferences: Dict[str, float] = field(default_factory=dict)
    energy_range: Optional[Tuple[float, float]]  = None
    tempo_range_bpm: Optional[Tuple[float, float]] = None
    preferred_decade_range: Optional[Tuple[int, int]] = None
    danceability_preference: Optional[float] = None
    listening_context: Optional[str]  = None
    prefers_live: float  = 0.5
    variety_preference: float = 0.0
    family_friendly: bool = False


class Recommender:
    """OOP wrapper around the recommendation logic."""

    def __init__(self, songs: List[Song]):
        """Stores the song catalogue for later querying."""
        self.songs = songs

    def _build_prefs(self, user: UserProfile) -> Dict:
        """Converts a UserProfile into the flat prefs dict expected by score_song."""
        prefs: Dict = {
            "top_genres":       user.top_genres or [user.favorite_genre],
            "mood_preferences": user.mood_preferences or {user.favorite_mood: 1.0},
            "energy":           user.target_energy,
            "acousticness":     1.0 if user.likes_acoustic else 0.0,
            "disliked_genres":  user.disliked_genres,
            "disliked_artists": user.disliked_artists,
            "prefers_live":     user.prefers_live,
            "variety_preference": user.variety_preference,
            "family_friendly":  user.family_friendly,
        }
        if user.energy_range:
            prefs["energy_range"] = user.energy_range
        if user.tempo_range_bpm:
            prefs["tempo_range_bpm"] = user.tempo_range_bpm
        if user.preferred_decade_range:
            prefs["preferred_decade_range"] = user.preferred_decade_range
        if user.danceability_preference is not None:
            prefs["danceability_preference"] = user.danceability_preference
        if user.listening_context:
            prefs["listening_context"] = user.listening_context
        return prefs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Returns the top-k Song objects ranked by the user's profile."""
        prefs = self._build_prefs(user)
        song_dicts = [s.__dict__ for s in self.songs]
        results = recommend_songs(prefs, song_dicts, k)
        song_by_id = {s.id: s for s in self.songs}
        return [song_by_id[rec[0]["id"]] for rec in results]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Returns the explanation string for why a specific song was scored as it was."""
        prefs = self._build_prefs(user)
        _, explanation = score_song(song.__dict__, prefs)
        return explanation