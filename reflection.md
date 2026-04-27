# Reflection: AI Collaboration and System Design

---

## How I Used AI During Development

Throughout the project, I used AI to help come up with scoring logic and handle scoring issues, write the agent.py structure, and help me update the code to help me switch from Anthropic API to Groq (for the free key </3 ). Additionally, I used AI to help me debug by copying and pasting error messages and asking claude to identify the problem.

---

## One Helpful AI Suggestion

One helpful AI suggestion was using different Gaussian sigma values for different features instead of a single fixed one. It pointed out that treating low-weight features like acousticness (0.03) the same as higher-weight ones like energy (0.17) made small differences in acousticness matter too much. By giving lower-weight features a wider sigma, the scoring better matches the intended importance of each feature and avoids over-penalizing minor mismatches.

---

## One Flawed AI Suggestion

Claude initially built `src/agent.py` based on the assumption that I would be using Anthropic SDK, but I am absolutely not paying $5, so I prompted Claude to modify the code to help switch to the Groq SDK.

---

## System Limitations

Some limitations of the system include:
+ The system depends entirely on the data in `songs.csv` not having any wrong genres or moods.
+ The `collaborative_score` is fake, and only contains static numbers, not real user behavior data.
+ There is currently no way for the user to give feedback on the recommendations. A real system would update preferences based on skips and replays.

---

## What This Project Taught Me About AI

Something this project taught me abou AI is that it is most useful when the problem is well-specified. Additionally, I learned that evaluating models can be tricky, especially with a critic loop because at the end of the day it's still a model evaluating another model's output. This reinforced the importance of having a human in the loop.