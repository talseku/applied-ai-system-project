# Music Machine — System Architecture

## Overview

Music Machine takes natural language input, converts it to structured preferences, scores a song catalogue, and returns ranked recommendations — with an agentic critic loop that refines results if quality is low.

---

## Data Flow

```
INPUT
  User types natural language
  e.g. "something moody and fast for my run, no country"
        │
        ▼
PARSE
  Claude NLP Parser (src/agent.py)
  Natural language → structured user_prefs dict
  { genres, moods, energy, tempo, decade, filters, variety }
        │
        ▼
BLEND
  Context Blender (src/recommender.py)
  Fills missing prefs from listening_context defaults
  70% user preference / 30% context defaults
        │
        ▼
FILTER
  Hard Filter (src/recommender.py)
  Drops songs matching disliked genres, disliked artists, explicit flag
        │
        ▼
SCORE
  Scorer (src/recommender.py)
  Weighted similarity across 9 features per song:
  genre · mood · energy · valence · danceability
  tempo · decade · acousticness · liveness
  + 10% collaborative filtering boost
        │
        ▼
RERANK
  Variety Reranker (src/recommender.py)
  Greedy artist-diversity penalty scaled by variety_preference
  → Top-k candidates
        │
        ▼
CRITIC LOOP                               ◀ AI checks AI
  Claude Critic (src/agent.py)
  Reviews top-k against original request
  Flags mood / genre / energy mismatches
        │
        ├─── Quality OK ──────────────────────────┐
        │                                         │
        └─── Needs adjustment → re-score          │
             (max 2 iterations)                   │
                                                  ▼
OUTPUT
  Final top-k recommendations + plain-language explanations
        │
        ▼
EVALUATE
  Metrics Calculator (src/evaluator.py)           ◀ automated tests verify scorer/ranker logic
  Printed after every run — no LLM required
        │
        ▼
HUMAN REVIEW                              ◀ human reads output
  User reads recommendations + evaluation report
  Judges whether results match intent
  Adversarial profiles (src/user_profiles.py) designed
  by humans to stress-test edge cases and conflicts
```

---

## Components

| Layer | Component | File | Role |
|---|---|---|---|
| **Input** | Claude NLP Parser | `src/agent.py` | Natural language → `user_prefs` dict |
| **Pipeline** | Context Blender | `src/recommender.py` | Fills missing prefs (70/30 blend) |
| **Pipeline** | Hard Filter | `src/recommender.py` | Drops disliked/explicit songs before scoring |
| **Pipeline** | Scorer | `src/recommender.py` | Weighted 9-feature similarity score per song |
| **Pipeline** | Variety Reranker | `src/recommender.py` | Artist-diversity penalty |
| **Agent** | Claude Critic | `src/agent.py` | Reviews results, adjusts prefs, reruns if needed |
| **Output** | Metrics Calculator | `src/evaluator.py` | Deterministic quality metrics |
| **Testing** | pytest suite | `tests/` | Automated unit tests on scorer and ranking logic |
| **Testing** | Adversarial profiles | `src/user_profiles.py` | Human-designed edge cases to stress-test AI output |
| **Human** | User review | — | Human reads final output and judges quality against intent |

---

## Evaluation Metrics

Printed after every run:

| Metric | What it measures |
|---|---|
| Avg recommendation score | Mean similarity score across top-k |
| Mood alignment % | Share of recs matching requested mood |
| Artist diversity | Unique artists / k |
| Critic iterations | How many refinement loops ran (0–2) |
| Filter rejections | Songs dropped by hard filter |
