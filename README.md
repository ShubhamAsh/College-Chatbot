# Campus Assistant — AI Chatbot for Student Queries

A minor project: an NLP-based chatbot that automatically answers student
questions about **admissions, courses, fees, internships, and placements**,
served through a small Flask web app with a chat interface.

## How it works

1. **Dataset** — `data/intents.json` holds a self-created set of intents.
   Each intent has a tag (e.g. `fees_scholarship`), several example patterns
   (different ways a student might phrase the same question), and one
   response.
2. **Preprocessing** — incoming text is lowercased, stripped of punctuation,
   and cleaned of stopwords (`chatbot/model.py`).
3. **Vectorization** — all patterns are converted to numerical form with
   **TF-IDF** (`TfidfVectorizer` from scikit-learn).
4. **Matching** — a user's message is vectorized the same way and compared
   against every stored pattern using **cosine similarity**. The
   highest-scoring intent's response is returned; if nothing scores above a
   confidence threshold, a fallback reply is returned instead.
5. **Interface** — `app.py` is a small Flask server exposing `POST
   /api/chat`, and `templates/index.html` + `static/` provide the chat UI.

This mirrors the standard pipeline: define scope → collect data → clean &
normalize → vectorize → select approach → train/match → build interface →
API integration → test & deploy.

## Project structure

```
college-chatbot/
├── app.py                 # Flask app (routes + API)
├── chatbot/
│   └── model.py            # TF-IDF matching engine (CollegeChatbot class)
├── data/
│   └── intents.json        # Self-created Q&A dataset
├── templates/
│   └── index.html          # Chat UI
├── static/
│   ├── style.css
│   └── script.js
├── requirements.txt
└── README.md
```

## Running locally

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

You can also test the matching engine directly from the command line,
without the web UI:

```bash
python chatbot/model.py
```

## Extending it

- **Add more Q&A**: add new objects to `data/intents.json` — each needs a
  unique `tag`, a list of `patterns`, and one `response`. More patterns per
  intent generally improve matching accuracy.
- **Tune matching strictness**: adjust `CONFIDENCE_THRESHOLD` in
  `chatbot/model.py` — lower it if too many questions fall back, raise it if
  answers feel mismatched.
- **Swap in a real dataset**: the brief also references the [Kaggle Intent
  Classification Dataset](https://www.kaggle.com/) as a public dataset that
  can extend or replace the self-created one — keep the same
  `tag / patterns / response` shape when merging it in.
- **Deploy**: this Flask app can be deployed as-is on platforms like
  Render, Railway, or PythonAnywhere for a live demo link.

## Publishing to GitHub

From inside the `college-chatbot` folder:

```bash
git init
git add .
git commit -m "College FAQ chatbot: TF-IDF intent matching + Flask UI"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

Create the empty repository on GitHub first (no README/`.gitignore` added
there, since this project already has its own), then run the commands
above with your repo's URL.
