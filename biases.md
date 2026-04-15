1. Genre dominates by design AND by structure
Weight is 0.25 — highest single feature. But genre also gets an internal rank multiplier (GENRE_RANK_WEIGHTS = [1.0, 0.7, 0.5, 0.3]). A song perfectly matching mood, energy, tempo, valence, and danceability can still lose to a genre-matching song with mediocre everything else.
+++
Lower genre weight from 0.25 to 0.19 and redistribute to mood/energy

2. Sparse profiles inflate genre weight further
score_song normalises by active_weight_sum — only features the user specified. Fewer preferences = genre's share of that sum grows. A user who only sets top_genres + mood_preferences effectively runs a 58% genre / 42% mood system, not the intended 25/18 split.
+++
Treat unspecified features as a neutral 0.5

3. Unknown genres get zeroed out
GENRE_SIMILARITY is a closed lookup table. Any genre pair not listed returns 0.0 — no partial credit, no fallback. Niche or newer genres (hyperpop, afrobeats subgenres, etc.) are heavily penalised even if the song fits everything else.
+++
Unknown genres should default to have 50% accuracy to user profile. Future implementation could infer the song's genre by comparing with the common numerical values for different genres.

4. Mood weight is eroded by user-supplied weights
mood_preferences is a dict with user-defined weights (e.g., {"happy": 1.0, "upbeat": 0.7}). The mood score is sim * weight, capped at 1.0. If the user sets weights < 1.0 (common), the effective mood contribution is less than its 0.18 nominal weight — but the denominator still counts the full 0.18. Mood gets under-represented relative to its declared importance.
+++
propose solution?
+++
Normalise mood_preferences values (behind the scenes) so the max mood value always equals 1.0 before scoring

5. Variety reranker only sees top k*3 candidates
_rerank_for_variety pools k * 3 = 15 songs (for k=5). Songs ranked 16th or lower are permanently excluded — even if they'd add the most diversity. High-scoring same-artist clusters can dominate the pool before variety logic runs.
+++
Run _rerank_for_variety on the full filtered+scored list

6. family_friendly is a hard binary filter, not a soft penalty
One False flag drops a song entirely, regardless of how well it matches everything else. A slightly-explicit song scoring 0.99 on all features is treated identically to a completely irrelevant one.
+++
Split family_friendly into two properties: a boolean is_explicit and a float content_intensity (0.0–1.0, where 0=fully clean, 1=very explicit in subject matter/language). family_friendly mode -> hard-filter is_explicit=True & penalise high content_intensity via score multiplier (e.g. score *= 1 - content_intensity)

7. Gaussian decay (σ=0.20) is steep for numerical features
For energy/valence/danceability/acousticness: a song 0.20 away from target scores ~0.61; 0.40 away scores ~0.14. Mid-range songs that are "pretty good" on many features can score lower than a song that nails one feature (genre) and is mediocre on others. Rewards specialisation over balanced fit.
+++
Tier sigma values by feature weight:
High-weight features -> σ=0.20
Low-weight features -> σ=0.35
Mid-weight features -> σ=0.25

8. Context adjustments only fill missing keys
CONTEXT_ADJUSTMENTS blends in defaults only when the user hasn't set those keys. If a user sets energy_range manually but picks "social" context, the context's energy/tempo/danceability suggestions are silently ignored. Context is cosmetic for detailed user profiles.
+++
Blend rather than override. For numerical ranges where both user and context have a value, compute the intersection (overlap of both ranges) or a weighted average leaning toward the user's setting (e.g. 70% user, 30% context). Add a context_strength param (0.0–1.0, default 0.3) controlling how much context pulls user prefs. At 0.0 context is purely additive (current behaviour); at 1.0 context fully overrides. This keeps explicit user settings dominant while still letting context meaningfully shape the result.

9. No recency or popularity signal
decade weight is 0.05 — the weakest numerical feature. Two songs from 2010 vs 2024 in a (2010, 2030) preferred range score identically. Within-range songs are not differentiated by recency at all.
+++
Recency/current popularity is not important.
Increase weight of decade to 0.10 & reduce is_live and acousticness

10. Pure content-based — no collaborative signal
System scores songs solely on feature proximity. A song universally loved by users with identical taste profiles gets no boost. Niche-but-beloved tracks have no path to discovery beyond their raw feature values.
+++ 
Factor popularity of songs amongst similar users into song score by clustering users by preference profile offline, compute each song's play rate per cluster, and adding a collaborative_score field (0.0–1.0) to each song. Apply it as a small (10%) additive bonus outside the weighted sum in scoring songs.