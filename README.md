# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

Explain your design in plain language.

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

You can include a simple diagram or bullet list if helpful.

---
The Music Machine suggests songs to users by comparing the attributes of each song in a catalog to the preferred values in the user's taste profile.

Songs are described by genre, mood, energy, valence, danceability, and acousticness.

To calculate a total score for a song, the recommender combines genre (30%), mood (20%), energy (20%), valence (15%), danceability (10%), and acousticness (5%) scores.

Genre and mood are scored based on a mapping of genre and mood similarities. The other features are scored by how close the song's value is to the user's preference, using a gaussian function to determine proximity.

Songs are then ranked by this total score, and songs with the highest score recommended (with accompanying explanations).Originally, the AI proposed a scoring system in which a song's genre and mood were scored with a 1 (is user preference genre/mood) or 0 (is any other genre/mood). This did not make sense to me because if my preferred genre is "indie" and a "folk" song slips into the song queue, I likely wouldn't mind. If an "EDM" song came on, I might would have a heart attack. With this in mind, I worked with the AI to implement a genre scoring system based on genre similarity groups to give songs of similar genres partial credit. Now a tradeoff here is that genre similarity is a little subjective, so I needed to make some judgement calls on similarity values. To do this, I provided a research paper analyzing the similarity modern genre music based on Billboard hits and asked it to create an extensive mapping of genres and their similarity scores.


## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Music Machine

---

## 2. Intended Use

- What is this system trying to do
- Who is it for
This model generates a list of 3 songs from a catalog based on the user's preferences for music genre, mood, energy, valence, danceability, and acousticness.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders

- Where do you think human judgment still matters, even if the model seems "smart"

An AI may seem smart because it can use logic to reasonably determine things that MAY be helpful to a person or group that it has information about, but there will genuinely never be any kind of mathematical formula to acurrately describe how complex human needs and prefernces are. This is why human judgement still matters. At the end of the day, AI is used to improve the human experience, which will always be human... unique, unpredictable, and constantly growing and changing.