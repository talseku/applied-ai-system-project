"""
Agentic layer: NL parsing, critic loop with confidence scoring, evaluation.

Flow:
  parse_user_input()     → user_prefs dict via Claude
  run_agent()            → calls recommender, runs critic loop (max 2 iterations)
  Each iteration Claude Critic returns { confidence, issues, adjust }
  Final confidence score is printed alongside recommendations.
"""

import json
import logging
import os
from typing import Dict, List, Tuple

from groq import Groq
from dotenv import load_dotenv
load_dotenv()

from src.recommender import load_songs, recommend_songs

logging.basicConfig(
    filename="musicmachine.log",
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
)

MODEL = "llama-3.3-70b-versatile"

_client = None


def _get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=os.environ["GROQ_API_KEY"])
    return _client


# ---------------------------------------------------------------------------
# NL → user_prefs
# ---------------------------------------------------------------------------

_PARSE_SYSTEM = """
You convert a natural language music request into a structured JSON user_prefs dict.

Return ONLY valid JSON with these optional keys (omit keys the user did not mention):
{
  "top_genres":             list[str],
  "mood_preferences":       { mood: weight (0–1) },
  "energy_range":           [low, high]  (0–1),
  "tempo_range_bpm":        [low, high],
  "preferred_decade_range": [start_year, end_year],
  "valence":                float (0–1),
  "danceability_preference":float (0–1),
  "acousticness":           float (0–1),
  "prefers_live":           float (0–1),
  "variety_preference":     float (0–1),
  "listening_context":      "workout"|"study"|"commute"|"social"|"sleep",
  "disliked_genres":        list[str],
  "disliked_artists":       list[str],
  "family_friendly":        bool
}

Examples:
  "moody and fast for my run, no country"
  → { "mood_preferences": {"moody": 1.0}, "energy_range": [0.7, 1.0],
      "tempo_range_bpm": [130, 180], "listening_context": "workout",
      "disliked_genres": ["country"] }

  "chill study vibes, acoustic, no explicit"
  → { "mood_preferences": {"chill": 1.0, "focused": 0.7},
      "energy_range": [0.1, 0.4], "acousticness": 0.8,
      "listening_context": "study", "family_friendly": true }
"""


def parse_user_input(text: str) -> Dict:
    """Call Claude to convert natural language request → user_prefs dict."""
    logging.info("Parsing user input: %s", text)
    response = _get_client().chat.completions.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {"role": "system", "content": _PARSE_SYSTEM},
            {"role": "user", "content": text},
        ],
    )
    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if the model wrapped the JSON
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        prefs = json.loads(raw)
        logging.info("Parsed prefs: %s", prefs)
        return prefs
    except json.JSONDecodeError:
        logging.error("Failed to parse LLM response as JSON: %s", raw)
        raise ValueError(f"LLM returned non-JSON: {raw}")


# ---------------------------------------------------------------------------
# Critic — reviews recommendations, returns confidence score
# ---------------------------------------------------------------------------

_CRITIC_SYSTEM = """
You are a music recommendation critic. Given the user's original request and the
top recommended songs, evaluate how well the recommendations match the request.

Return ONLY valid JSON:
{
  "confidence": float (0.0–1.0),
  "issues":     list[str],
  "adjust":     bool,
  "adjustments": { ...partial user_prefs overrides to try next... }
}

confidence:  0.9+ = great match, 0.6–0.9 = acceptable, <0.6 = poor
adjust:      true only if confidence < 0.65 AND there are clear fixable issues
adjustments: only include when adjust=true; only override the specific problematic keys

Be concise. Focus on genre, mood, and energy mismatches.
"""


def _run_critic(original_request: str, user_prefs: Dict, results: List[Tuple]) -> Dict:
    """Ask Claude Critic to review recommendations. Returns critic JSON dict."""
    songs_summary = "\n".join(
        f"  {i+1}. {r[0]['title']} — {r[0]['artist']} | genre={r[0]['genre']} "
        f"mood={r[0]['mood']} energy={r[0]['energy']:.2f} score={r[1]:.2f}"
        for i, r in enumerate(results)
    )
    prompt = (
        f"User request: {original_request}\n\n"
        f"Parsed preferences: {json.dumps(user_prefs)}\n\n"
        f"Recommendations:\n{songs_summary}"
    )
    response = _get_client().chat.completions.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {"role": "system", "content": _CRITIC_SYSTEM},
            {"role": "user", "content": prompt},
        ],
    )
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        logging.error("Critic returned non-JSON: %s", raw)
        return {"confidence": 0.5, "issues": ["critic parse error"], "adjust": False, "adjustments": {}}


# ---------------------------------------------------------------------------
# Main agent entry point
# ---------------------------------------------------------------------------

def run_agent(user_input: str, songs_path: str = "data/songs.csv", k: int = 5) -> None:
    """
    Full pipeline: parse → recommend → critic loop (max 2 iterations) → print results.
    Confidence score is printed at the end for human review.
    """
    songs = load_songs(songs_path)

    W = 56
    pad = "        "
    lw = 10

    print(f"\n{'-' * W}")
    print(f"  REQUEST: {user_input}")
    print(f"{'-' * W}")

    print(f"\n  [PARSE]  Converting request to structured preferences...")
    user_prefs = parse_user_input(user_input)
    print(f"  [PARSE]  genres={user_prefs.get('top_genres', [])}  "
          f"moods={list(user_prefs.get('mood_preferences', {}).keys())}  "
          f"energy={user_prefs.get('energy_range', 'unset')}")
    logging.info("Parsed prefs: %s", user_prefs)

    results = None
    confidence = 0.0
    iterations = 0
    max_iterations = 2

    for iteration in range(max_iterations + 1):
        print(f"\n  [RECOMMEND]  Scoring catalogue and ranking top {k}...")
        results = recommend_songs(user_prefs, songs, k=k)
        print(f"  [RECOMMEND]  Top result: '{results[0][0]['title']}' "
              f"score={results[0][1]:.2f}" if results else "  [RECOMMEND]  No results.")

        print(f"  [CRITIC]  Reviewing recommendations against request...")
        critic = _run_critic(user_input, user_prefs, results)
        confidence = critic.get("confidence", 0.5)
        issues = critic.get("issues", [])
        adjust = critic.get("adjust", False)

        logging.info(
            "Critic iteration=%d confidence=%.2f adjust=%s issues=%s",
            iteration, confidence, adjust, issues,
        )

        print(f"  [CRITIC]  Confidence: {confidence:.2f}  |  "
              f"{'OK — accepting results' if not adjust else 'Issues: ' + '; '.join(issues)}")

        if not adjust or iteration >= max_iterations:
            iterations = iteration
            break

        adjustments = critic.get("adjustments", {})
        if adjustments:
            print(f"  [ADJUST]  Tweaking prefs: {adjustments}")
            user_prefs = {**user_prefs, **adjustments}

    # --- Print final recommendations ---
    print(f"\n{'-' * W}")
    print(f"  TOP {k} RECOMMENDATIONS")
    print(f"{'-' * W}")
    for i, (song, score, explanation) in enumerate(results, start=1):
        bar = "#" * round(score * 20)
        reasons = explanation.split("; ")
        print(f"\n  {i}.  {song['title']}  —  {song['artist']}")
        print(f"{pad}{'Score':<{lw}} {score:.2f}  [{bar:<20}]")
        print(f"{pad}{'Genre':<{lw}} {song['genre']}")
        print(f"{pad}{'Mood':<{lw}} {song['mood']}")
        print(f"{pad}{'Why':<{lw}} * {reasons[0]}")
        for reason in reasons[1:]:
            print(f"{pad}{'':<{lw}} * {reason}")

    # --- Evaluation summary ---
    avg_score = sum(r[1] for r in results) / len(results) if results else 0.0

    requested_moods = list(user_prefs.get("mood_preferences", {}).keys())
    mood_matches = (
        sum(1 for r in results if r[0]["mood"] in requested_moods)
        if requested_moods else 0
    )
    mood_pct = (mood_matches / len(results) * 100) if results else 0.0

    unique_artists = len({r[0]["artist"] for r in results})
    diversity = unique_artists / len(results) if results else 0.0

    print(f"\n{'-' * W}")
    print(f"  EVALUATION SUMMARY")
    print(f"{'-' * W}")
    print(f"{pad}{'Avg score':<{lw}} {avg_score:.2f}")
    print(f"{pad}{'Mood match':<{lw}} {mood_pct:.0f}%  ({mood_matches}/{len(results) if results else k})")
    print(f"{pad}{'Diversity':<{lw}} {diversity:.2f}  ({unique_artists} unique artists)")
    print(f"{pad}{'Confidence':<{lw}} {confidence:.2f}  (after {iterations} critic iteration{'s' if iterations != 1 else ''})")
    print(f"{'-' * W}\n")
