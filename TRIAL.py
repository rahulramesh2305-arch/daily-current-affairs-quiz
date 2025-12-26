# ==============================
# TRIAL.py — STABLE DAILY QUIZ
# ==============================

print("🔥 TRIAL.py file loaded")

import os
import json
import requests
from datetime import datetime, timezone, timedelta
from openai import OpenAI

# ==============================
# CONFIG
# ==============================

MODEL_NAME = "gpt-4o-mini"
QUESTION_COUNT = 10
CURRENT_YEAR = datetime.now(timezone.utc).year
LOOKBACK_HOURS = 48

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not NEWS_API_KEY or not OPENAI_API_KEY:
    raise RuntimeError("❌ Missing API keys")

print("🔐 API keys loaded")
print(f"📅 Year enforced: {CURRENT_YEAR}")

client = OpenAI(api_key=OPENAI_API_KEY)
NEWS_URL = "https://newsapi.org/v2/everything"

# ==============================
# NEWS FETCH (DETERMINISTIC)
# ==============================

def fetch_news():
    params = {
        "apiKey": NEWS_API_KEY,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 100,
        "q": (
            "government OR election OR economy OR inflation OR war "
            "OR sanctions OR regulation OR court OR technology OR climate"
        )
    }
    return requests.get(NEWS_URL, params=params).json().get("articles", [])

def is_recent(article):
    try:
        dt = datetime.fromisoformat(article["publishedAt"].replace("Z", "+00:00"))
        return datetime.now(timezone.utc) - dt <= timedelta(hours=LOOKBACK_HOURS)
    except Exception:
        return False

def is_valid(article):
    return (
        article.get("description")
        and len(article["description"]) > 120
        and is_recent(article)
    )

def clean_article(article):
    return {
        "id": hash(article["title"]),
        "title": article["title"],
        "summary": article["description"],
        "source": article["source"]["name"],
        "publishedAt": article["publishedAt"],
        "url": article.get("url", "")
    }

# ==============================
# OPENAI — QUESTION GENERATION ONLY
# ==============================

def generate_quiz(articles):
    prompt = f"""
You are an international current-affairs quiz editor.

STRICT RULES:
- ONLY use the articles provided
- NO reference to years other than {CURRENT_YEAR}
- NO background history
- Questions must be factual, specific, and challenging
- Global focus

Generate EXACTLY {QUESTION_COUNT} questions.

Each question must include:
- category
- question
- options (4)
- correct_answer
- explanation (journalistic, factual)
- image_prompt

Return ONLY valid JSON in this format:
{{ "questions": [ ... ] }}

Articles:
{json.dumps(articles, indent=2)}
"""

    response = client.responses.create(
        model=MODEL_NAME,
        input=prompt
    )

    text = response.output_text
    start = text.find("{")
    end = text.rfind("}")
    return json.loads(text[start:end+1])["questions"]

# ==============================
# MAIN
# ==============================

def main():
    print("🚀 Generating STABLE daily quiz")

    articles = fetch_news()
    filtered = [clean_article(a) for a in articles if is_valid(a)]

    if len(filtered) < QUESTION_COUNT:
        raise RuntimeError("❌ Not enough recent news articles")

    print(f"📰 Articles selected: {len(filtered)}")

    quiz_questions = generate_quiz(filtered[:30])

    quiz = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "difficulty": "HARD",
        "scope": "GLOBAL",
        "question_count": len(quiz_questions),
        "questions": quiz_questions
    }

    with open("current_affairs_quiz.json", "w") as f:
        json.dump(quiz, f, indent=2)

    print("✅ Quiz generated successfully")

# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    main()
