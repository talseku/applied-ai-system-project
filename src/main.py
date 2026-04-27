"""
Command line runner for the Music Recommender Simulation.

Usage:
  python -m src.main                        # direct profile mode (no API key needed)
  python -m src.main --agent "your request" # natural language mode (requires ANTHROPIC_API_KEY)
"""

import sys

from src.recommender import load_songs, recommend_songs
from src.user_profiles import DECADE_PARADOX


def main() -> None:
    # NL agent mode: python -m src.main --agent "something moody and fast"
    if len(sys.argv) >= 3 and sys.argv[1] == "--agent":
        from src.agent import run_agent
        user_input = " ".join(sys.argv[2:])
        run_agent(user_input)
        return

    # Default: direct profile mode
    songs = load_songs("data/songs.csv")
    recommendations = recommend_songs(DECADE_PARADOX, songs, k=5)

    W = 52
    pad = "        "
    lw  = 6

    print("\n" + "-" * W)
    print("  TOP RECOMMENDATIONS: DECADE_PARADOX")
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
