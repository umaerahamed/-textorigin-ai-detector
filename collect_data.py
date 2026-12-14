
import os
import re
import time

import pandas as pd
import requests

# Wikipedia articles grouped by topic
TOPICS = {
    "technology": [
        "Python (programming language)",
        "Linux",
        "Cloud computing",
        "Artificial intelligence",
        "Database",
    ],
    "space": [
        "Mars",
        "Black hole",
        "Milky Way",
        "Solar System",
        "Galaxy",
    ],
    "science": [
        "Photosynthesis",
        "Gravity",
        "DNA",
        "Electricity",
        "Evolution",
    ],
    "wildlife": [
        "Tiger",
        "Elephant",
        "Dolphin",
        "Lion",
        "Giant panda",
    ],
    "geography": [
        "Pacific Ocean",
        "Mount Everest",
        "Sahara",
        "Amazon River",
        "Antarctica",
    ],
}

API_URL = "https://en.wikipedia.org/w/api.php"

# Replace the contact with your own GitHub URL or email.
HEADERS = {
    "User-Agent": (
        "TextOriginDetectorLearningProject/0.1 "
        "(contact: https://github.com/umaerahamed)"
    )
}


def fetch_article(title):
    """Download plain-text content from Wikipedia."""

    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "exsectionformat": "plain",
        "titles": title,
        "format": "json",
        "formatversion": 2,
        "redirects": 1,
    }

    response = requests.get(
        API_URL,
        params=params,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    pages = data.get("query", {}).get("pages", [])

    if not pages:
        return ""

    return pages[0].get("extract", "")


def extract_paragraphs(text):
    """Keep sufficiently long, useful paragraphs."""

    paragraphs = re.split(r"\n\s*\n", text)

    cleaned = []

    for paragraph in paragraphs:
        paragraph = re.sub(r"\s+", " ", paragraph).strip()

        word_count = len(paragraph.split())

        if 40 <= word_count <= 250:
            cleaned.append(paragraph)

    return cleaned


def main():
    records = []

    seen_texts = set()

    for category, articles in TOPICS.items():
        for title in articles:
            print(f"Collecting: {title}")

            try:
                text = fetch_article(title)
                paragraphs = extract_paragraphs(text)

                for paragraph in paragraphs:
                    if paragraph in seen_texts:
                        continue

                    seen_texts.add(paragraph)

                    records.append({
                        "text": paragraph,
                        "label": 0,
                        "category": category,
                        "source_article": title,
                        "source_url": (
                            "https://en.wikipedia.org/wiki/"
                            + requests.utils.quote(
                                title.replace(" ", "_")
                            )
                        ),
                    })

                print(f"  Found {len(paragraphs)} paragraphs")

            except requests.RequestException as error:
                print(f"  Request failed: {error}")

            # Avoid sending requests too quickly.
            time.sleep(1)

    if not records:
        print("No data collected. Check your connection or API access.")
        return

    os.makedirs("data", exist_ok=True)

    df = pd.DataFrame(records)

    df.to_csv(
        "data/human_text.csv",
        index=False,
        encoding="utf-8",
    )

    print("\nDataset created successfully!")
    print("Total paragraphs:", len(df))
    print("\nCategory distribution:")
    print(df["category"].value_counts())
    print("\nFirst sample:")
    print(df.iloc[0]["text"][:300])


if __name__ == "__main__":
    main()
