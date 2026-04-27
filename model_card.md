# Model Card: Music Machine

---

## 1. Model Name

**Music Machine 2.0** — a content-based music recommender with an agentic critic loop.

---

## 2. Intended Use

Music Machine recommends songs based on a user's mood, energy preferences, genre taste, and listening context. It is designed for a single user at a time — there is no account system or persistent history.

The system accepts either a structured preference profile (a Python dict) or a plain English request like "something moody and fast for my run, no country." It returns a ranked list of up to 10 songs with a plain-language explanation for each pick.

This is a classroom simulation, not a production product. It assumes the user's preferences are either provided directly or can be accurately extracted from a short text description. It does not learn from feedback over time.

---

## 3. How the Model Works

Every song in the catalogue gets a score between 0 and 1. The score is calculated by comparing the song's attributes to the user's preferences across nine features: genre, mood, energy, tempo, valence (how happy or dark the song sounds), danceability, acousticness, release decade, and whether it is a live recording.

Each feature is given a weight based on how much it matters to most listening decisions. Genre and mood together account for 40% of the score. Energy accounts for 17%. The remaining 43% is split across the other seven features. Features the user didn't specify contribute a neutral 0.5 so they don't unfairly influence the result.

For numerical features like energy and tempo, the system doesn't draw a hard line. Instead, it gives partial credit: a song just outside the preferred range scores slightly lower, not zero. This is called Gaussian decay — the score drops smoothly the further a song is from the target.

Before scoring, songs by disliked artists or in disliked genres are removed entirely. Explicit songs are also removed if the user wants family-friendly results.

After scoring, the list can be reranked for variety: if the user wants diverse recommendations, songs by the same artist are penalised each time they appear so the list spreads across more artists.

Finally, an AI critic (Groq's Llama 3.3 model) reviews the top results against the original request and returns a confidence score. If confidence is below 0.65, it suggests adjustments to the preferences and the system reruns — up to twice.

---

## 4. Data

The catalogue contains **25 songs** across **18 genres**: pop, indie pop, electropop, lofi, ambient, rock, indie rock, hip hop, trap, r&b, jazz, folk, country, edm, synthwave, k-pop, latin pop, and bedroom pop.

Each song has 15 attributes: id, title, artist, genre, mood, energy (0–1), tempo in BPM, valence (0–1), danceability (0–1), acousticness (0–1), decade, is_explicit (true/false), content_intensity (0–1), collaborative_score (0–1), and is_live (true/false).

The dataset was manually constructed for this project. Songs are fictional. Genres skew toward contemporary western popular music — classical, metal, world music, jazz subgenres, and non-English language music are mostly absent. The decade range is roughly 1970–2025, with most songs from the 2010s–2020s.

---

## 5. Strengths

- Works well for common listening contexts: pop/upbeat/workout, lo-fi/study, R&B/evening. These are the most represented genre clusters and the scorer's weights are tuned for them.
- Handles conflicting preferences gracefully — rather than crashing or returning zero results, it uses Gaussian decay to find the best available compromise.
- Each recommendation includes a plain-language explanation tied directly to the scoring logic, not a generic caption.
- The variety reranker prevents back-to-back results from the same artist when diversity is requested.
- The critic loop catches obvious mismatches (wrong genre cluster, energy/mood conflict) and can correct them without user input.

---

## 6. Limitations and Bias

**Small catalogue.** 25 songs is not enough to serve users with niche tastes. A user requesting bebop jazz or Afrobeats will likely get the one or two nearest results in the catalogue regardless of how well they actually match.

**Genre and era imbalance.** Pop, indie pop, and lo-fi have the most songs. Classical, metal, world music, and pre-1980 music are underrepresented or absent. Users who prefer those genres will get poor results.

**Collaborative score is static.** The 10% collaborative filtering boost reads a fixed number from the CSV — it doesn't reflect real user listening patterns. In practice it adds a small, constant bias toward songs that were assigned high values when the dataset was built.

**Mood metric undercounts quality.** The evaluation prints a "mood alignment %" that counts only exact mood string matches. A song rated "happy" will count as a miss even when the user asked for "upbeat" — despite the scorer correctly giving it 0.85 similarity credit. The metric is conservative and will typically report lower than the actual quality of the recommendations.

**Critic confidence is noisy.** The LLM critic returns a confidence float, but that number isn't calibrated against anything. A 0.63 vs. 0.67 confidence rating is effectively random and can trigger or skip an adjustment iteration for arbitrary reasons.

**Filter bubble risk.** Without a real diversity mechanism beyond the artist reranker, users who only specify one genre will receive results tightly clustered around that genre. The system has no mechanism to surface unexpected but enjoyable songs from adjacent genres unless the user explicitly enables variety.

---

## 7. Evaluation

Five adversarial user profiles were designed to stress-test edge cases:

- **SAD_SPRINTER**: high energy + sad mood — tests whether mood weight beats energy weight
- **GENRE_NIHILIST**: no genre preference + most genres blocked — tests graceful degradation on a tiny filtered pool
- **IMPOSSIBLE_TEMPO**: 2 BPM window — tests Gaussian tolerance on an unreachable constraint
- **CONTEXT_HIJACK**: extreme energy prefs + conflicting sleep context — tests the 70/30 blend
- **DECADE_PARADOX**: 1900–1950 date range in a modern catalogue — tests decade Gaussian decay at large distance

All 5 returned 5 results with average scores above 0.45, confirming the scorer handles adversarial inputs without crashing or returning empty lists.

The most surprising result was IMPOSSIBLE_TEMPO scoring 0.87. With SIGMA_TEMPO = 15 BPM, the Gaussian decay is forgiving enough that songs 30+ BPM outside the 2-BPM window still score around 0.33 on tempo alone. The tempo constraint is effectively soft — this is intentional leniency in the design, but means narrow tempo requirements can't be strictly enforced.

---

## 8. Future Work

- **Real collaborative filtering**: replace the static `collaborative_score` column with actual user interaction data (plays, skips, likes). Even a small interaction log would make the 10% CF boost meaningful.
- **Larger, real catalogue**: 25 songs is a simulation. Integrating with a real music API (Spotify, MusicBrainz) would make recommendations useful across a much wider range of tastes and expose the scorer to real metadata quality issues.
- **Feedback loop**: allow users to rate results ("good match" / "wrong vibe") and use those signals to adjust weights per user over time.
- **Calibrated critic confidence**: replace the raw LLM confidence float with a calibrated threshold — e.g., only trigger adjustments when confidence falls below a threshold validated against known-bad recommendations.
- **Mood metric fix**: change the mood alignment % to count similarity-weighted matches, not just exact string matches, so the evaluation metric reflects the same logic as the scorer.
