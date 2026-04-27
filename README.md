# Music Machine

Music Machine is a music recommendation system that takes a plain English request and turns it into a ranked list of songs. You can type something like:

> "something moody and fast for my run, no country"

and it will return a set of songs that fit that description with an explanation for why each one was selected. It also critiques its own recommendations and will adjust and rerun if it doesn't think the results are a good match

---

## How the System is Structured

There are two main parts:

### 1. The Scorer

The scorer decides which songs are a good match. It doesn't use any machine learning and is instead based entirely on comparing song features to user preferences.

Each song in the dataset has a set of attributes:
- genre
- mood
- energy
- tempo
- valence
- danceability
- acousticness
- decade
- live/studio

When the system receives a set of preferences, it compares each song against those preferences and assigns a score between 0 and 1.

A lot of the design choices were centered around making the system flexible. Instead of treating preferences as strict filters, if someone asks for songs around 120 BPM, a song at 122 won't automatically be a bad match. Essentially, the system uses a Gaussian-style decay so scores decrease gradually as you move away from the target user preference.

Additionally, not all attributes are weighted equally. Genre and mood are most important while features like like acousticness or whether or not a track is live don't matter as much. And if the user doesn’t mention a feature at all, it stays neutral so it doesn’t accidentally skew the results.

Finally, songs that fall under a disliked genre, are by a disliked artist, or are explicit tracks when the user has specified that they do not prefer that, are all filtered out before potentially recommended songs are even scored. After everything gets scored, there’s an additional check to prevent the Music Machine from suggesting multiple songs from the same artist (repeated artists' scores are docked).

### 2. The Agent

On top of the scorer, there is an AI layer that uses a language model through Groq. First, it takes a natural language input and converts it into the structured format for the scorer. For example, a sentence like "upbeat pop for a party, no metal" could be transformed into
- genres: ['pop']
- moods: ['upbeat']
- energy range: [0.7, 1.0]
- disliked genres: ['metal']

Then the model acts as a critic after the recommendations are generated. It looks at the top results and compares them to the original request, then produces a confidence score along with any issues it finds. If the confidence is high enough (above 0.65), the system accepts the results. If not, it adjusts the preferences slightly and runs the recommendation process again. This loop can happen up to two times.

---

## End-to-End Flow

```
User provides a natural language request
→ the LLM parses it into structured preferences
→ preferences are optionally blended with a listening context
→ songs are filtered based on hard constraints
→ remaining songs are scored using weighted feature similarity
→ results are reranked to improve diversity
→ the LLM reviews the recommendations
→ if they look good, return them
→ if not, adjust preferences and rerun (up to 2 times)
→ final recommendations are returned with explanations and metrics
```

The system also prints intermediate steps like `[PARSE]`, `[RECOMMEND]`, and `[CRITIC]` so it's easy to see what it's doing at each stage.

---

## Running the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Set your API key:

```bash
# Windows
set GROQ_API_KEY=your_key_here

# Mac/Linux
export GROQ_API_KEY=your_key_here
```

Run with natural language input:

```bash
python -m src.main --agent "upbeat pop for a party, no metal"
```

You can also run the system without the AI layer, using a predefined profile:

```bash
python -m src.main
```

---

## Testing and Evaluation

To evaluate the Music Machine, I asked Claude to build a small test harness with a set of adversarial profiles.

```bash
python run_harness.py
```

The goal of these tests isn't to get perfect recommendations, but to make sure the system still returns something sensible and doesn't break under unusual inputs.

After each run, the system reports a few metrics:
- average recommendation score
- how well the moods align with the request
- how diverse the artists are in the results
- how many times the critic loop had to run

A limitation of this is that the mood alignment only counts exact matches, even though the scorer treats similar moods as partial matches. This means the metric sometimes underestimates how good the results actually are.

---

## Limitations

Some other limitations of the system include:
+ A small song dataset limits the recommendations
+ The critic loop isn't completely reliable. If you gave it the exact same recommendations twice, it might give slightly different confidence scores.

---

## Final Thoughts

Going into this project, I expected AI to be most useful to do the gruntwork when I actually started coding, but instead I was impressed by how helpful it was during the planning stage. It was very useful for thinking through the scoring logic and building the structure of the system before writing any code.

This led me to recognize the importance of documentation and preparation and the role that they play in doftware development. They are not just extra steps at the beginning. Taking the time to understand what the system is supposed to do makes implementation exponentially easier and more organized and intentional.

## DEMO
https://www.loom.com/share/6d7cf61ef6c44ee0b18f2e7f31725c92