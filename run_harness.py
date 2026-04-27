"""
Test harness — runs all adversarial profiles through the recommender and prints
a pass/fail summary table. No API key required; purely deterministic.

Usage:
  python run_harness.py

Pass criteria (per profile):
  - avg_score   >= 0.45  (recommender found reasonable matches)
  - returned k  == 5     (no crashes or empty results)
"""

from src.recommender import load_songs, recommend_songs
from src.user_profiles import (
    SAD_SPRINTER,
    GENRE_NIHILIST,
    IMPOSSIBLE_TEMPO,
    CONTEXT_HIJACK,
    DECADE_PARADOX,
)

PASS_SCORE_THRESHOLD = 0.45
K = 5

PROFILES = [
    ("SAD_SPRINTER",    SAD_SPRINTER,    "high energy + sad mood conflict"),
    ("GENRE_NIHILIST",  GENRE_NIHILIST,  "empty genres + most genres disliked"),
    ("IMPOSSIBLE_TEMPO",IMPOSSIBLE_TEMPO,"2 BPM window - Gaussian tolerance test"),
    ("CONTEXT_HIJACK",  CONTEXT_HIJACK,  "user prefs vs. sleep context 70/30 blend"),
    ("DECADE_PARADOX",  DECADE_PARADOX,  "1900-1950 decade range in modern catalogue"),
]


def run_harness(songs_path: str = "data/songs.csv") -> None:
    songs = load_songs(songs_path)

    W = 72
    col = {"name": 18, "score": 7, "mood": 8, "div": 6, "k": 4, "result": 6}

    print("\n" + "=" * W)
    print("  ADVERSARIAL PROFILE TEST HARNESS")
    print("=" * W)
    print(
        f"  {'Profile':<{col['name']}} {'AvgScore':>{col['score']}} "
        f"{'MoodAl%':>{col['mood']}} {'Divers':>{col['div']}} "
        f"{'k':>{col['k']}} {'Result':>{col['result']}}"
    )
    print("-" * W)

    passed = 0
    results_log = []

    for name, prefs, description in PROFILES:
        try:
            results = recommend_songs(prefs, songs, k=K)

            avg_score = sum(r[1] for r in results) / len(results) if results else 0.0

            requested_moods = list(prefs.get("mood_preferences", {}).keys())
            mood_hits = sum(1 for r in results if r[0]["mood"] in requested_moods)
            mood_pct = (mood_hits / len(results) * 100) if results else 0.0

            unique_artists = len({r[0]["artist"] for r in results})
            diversity = unique_artists / len(results) if results else 0.0

            returned_k = len(results)

            ok = avg_score >= PASS_SCORE_THRESHOLD and returned_k == K
            status = "PASS" if ok else "FAIL"
            if ok:
                passed += 1

        except Exception as e:
            avg_score = mood_pct = diversity = 0.0
            returned_k = 0
            status = "ERROR"
            description = str(e)

        results_log.append((name, avg_score, mood_pct, diversity, returned_k, status, description))

        print(
            f"  {name:<{col['name']}} {avg_score:>{col['score']}.2f} "
            f"{mood_pct:>{col['mood']}.0f}% "
            f"{diversity:>{col['div']}.2f} "
            f"{returned_k:>{col['k']}} "
            f"{'OK ' + status if status == 'PASS' else 'XX ' + status:>{col['result'] + 3}}"
        )

    print("=" * W)
    print(f"\n  {passed}/{len(PROFILES)} profiles passed  "
          f"(threshold: avg_score >= {PASS_SCORE_THRESHOLD}, k = {K})\n")

    # Per-profile notes
    print("  Notes:")
    for name, avg_score, mood_pct, diversity, returned_k, status, description in results_log:
        flag = "OK" if status == "PASS" else "XX"
        print(f"  {flag} {name}: {description}")
        if status == "FAIL":
            if avg_score < PASS_SCORE_THRESHOLD:
                print(f"      → avg score {avg_score:.2f} below threshold {PASS_SCORE_THRESHOLD} "
                      f"(expected for this adversarial case)")
            if returned_k < K:
                print(f"      → only {returned_k} results returned (expected {K})")

    print()


if __name__ == "__main__":
    run_harness()
