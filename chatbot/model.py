"""
College FAQ Chatbot - NLP matching engine.

Approach:
1. Load a dataset of intents, each with several example patterns (ways a
   student might phrase the same question) and one response.
2. Clean and vectorize every pattern using TF-IDF.
3. When a user sends a message, vectorize it the same way and compute
   cosine similarity against every stored pattern.
4. Return the response for the best-matching intent if the similarity
   score clears a confidence threshold; otherwise return a fallback reply.

This is the "rule-based backbone + NLP matching" approach described in the
project brief: no deep learning model to train, but real vectorization and
similarity-based intent classification instead of brittle keyword rules.
"""

import json
import re
import string
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "intents.json"

# A small built-in stopword list so the project has no extra NLTK download step.
STOPWORDS = {
    "a", "an", "the", "is", "are", "am", "do", "does", "did", "i", "you",
    "he", "she", "it", "we", "they", "my", "your", "me", "to", "of", "for",
    "in", "on", "at", "and", "or", "but", "with", "about", "what", "how",
    "when", "where", "which", "who", "can", "could", "will", "would",
    "should", "please", "there", "this", "that", "be", "was", "were",
}

CONFIDENCE_THRESHOLD = 0.5


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation, and remove stopwords."""
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [t for t in text.split() if t not in STOPWORDS]
    return " ".join(tokens) if tokens else text


class CollegeChatbot:
    def __init__(self, data_path: Path = DATA_PATH):
        with open(data_path, "r", encoding="utf-8") as f:
            self.intents = json.load(f)

        # Flatten (pattern, tag) pairs. The fallback intent has no patterns
        # and is only used when nothing else matches confidently.
        self.patterns, self.tags = [], []
        for intent in self.intents:
            for pattern in intent.get("patterns", []):
                self.patterns.append(clean_text(pattern))
                self.tags.append(intent["tag"])

        self.responses = {i["tag"]: i["response"] for i in self.intents}

        self.vectorizer = TfidfVectorizer()
        self.pattern_vectors = self.vectorizer.fit_transform(self.patterns)

    def get_response(self, user_message: str) -> dict:
        cleaned = clean_text(user_message)
        user_vector = self.vectorizer.transform([cleaned])

        similarities = cosine_similarity(user_vector, self.pattern_vectors)[0]
        best_index = similarities.argmax()
        best_score = float(similarities[best_index])

        if best_score < CONFIDENCE_THRESHOLD:
            tag = "fallback"
        else:
            tag = self.tags[best_index]

        return {
            "reply": self.responses.get(tag, self.responses["fallback"]),
            "matched_tag": tag,
            "confidence": round(best_score, 3),
        }


if __name__ == "__main__":
    # Quick command-line smoke test: run `python chatbot/model.py`
    bot = CollegeChatbot()
    print("College FAQ Chatbot (type 'quit' to exit)\n")
    while True:
        msg = input("You: ")
        if msg.lower() in {"quit", "exit"}:
            break
        result = bot.get_response(msg)
        print(f"Bot: {result['reply']}  [{result['matched_tag']}, {result['confidence']}]")
