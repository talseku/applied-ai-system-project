"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv")

    user_prefs = {
        # Categorical — ranked list and weighted dict instead of single values
        "top_genres":           ["pop", "indie pop"],
        "mood_preferences":     {"happy": 1.0, "upbeat": 0.7},

        # Numerical — ranges instead of single targets where applicable
        "energy_range":         (0.60, 0.90),
        "valence":              0.80,
        "danceability_preference": 0.80,
        "acousticness":         0.20,
        "tempo_range_bpm":      (100, 140),
        "preferred_decade_range": (2010, 2030),

        # Boolean preference
        "prefers_live":         0.2,   # prefers studio recordings

        # Context and ranking policy
        "listening_context":    "social",
        "variety_preference":   0.5,   # penalise same-artist repeats
        "family_friendly":      True,  # hard filter out explicit songs

        # Hard excludes
        "disliked_genres":      [],
        "disliked_artists":     [],
    }

    recommendations = recommend_songs(user_prefs, songs, k=5)

    W = 52
    pad = "        "   # 8 spaces — aligns labels under the title
    lw  = 6            # label column width

    print("\n" + "-" * W)
    print("  TOP RECOMMENDATIONS")
    print("-" * W)
    for i, (song, score, explanation) in enumerate(recommendations, start=1):
        bar     = "#" * round(score * 20)
        reasons = explanation.split("; ")
        print(f"\n  {i}.  {song['title']}  -  {song['artist']}")
        print(f"{pad}{'Score':<{lw}} {score:.2f}  [{bar:<20}]")
        print(f"{pad}{'Genre':<{lw}} {song['genre']}")
        print(f"{pad}{'Mood':<{lw}} {song['mood']}")
        print(f"{pad}{'Why':<{lw}} * {reasons[0]}")
        for reason in reasons[1:]:
            print(f"{pad}{'':<{lw}} * {reason}")
    print("\n" + "-" * W)


if __name__ == "__main__":
    main()
