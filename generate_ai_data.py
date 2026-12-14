
import os
import time

import pandas as pd
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv("api.env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from api.env")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"

SAMPLE_SIZE = 566

INPUT_FILE = "data/human_text.csv"
OUTPUT_FILE = "data/ai_text.csv"


def rewrite_with_ai(text):
    """Generate AI text with automatic retries for 503 errors."""

    prompt = f"""
Rewrite the following Wikipedia paragraph in your own words.

Rules:
- Preserve the factual meaning.
- Write naturally and clearly.
- Do not copy sentences verbatim.
- Do not add new information.
- Keep approximately the same length.
- Return only the rewritten paragraph.

Original paragraph:
{text}
"""

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
            )

            if not response.text:
                raise ValueError("Model returned an empty response")

            return response.text.strip()

        except Exception as error:
            error_message = str(error)

            # Retry only temporary server errors
            if "503" not in error_message:
                raise

            # Stop retrying after the final attempt
            if attempt == max_attempts - 1:
                raise

            wait_time = 10 * (2 ** attempt)

            print(
                f"Server busy. Retrying in "
                f"{wait_time} seconds..."
            )

            time.sleep(wait_time)


def main():
    human_df = pd.read_csv(INPUT_FILE)

    # Shuffle the dataset reproducibly
    sample_df = human_df.sample(
        frac=1,
        random_state=42,
    ).head(SAMPLE_SIZE)

    # Resume without repeating successful requests
    if os.path.exists(OUTPUT_FILE):
        ai_df = pd.read_csv(OUTPUT_FILE)

        records = ai_df.to_dict("records")

        completed_ids = set(
            ai_df["source_id"].astype(int)
        )

    else:
        records = []
        completed_ids = set()

    for index, row in sample_df.iterrows():

        if index in completed_ids:
            print(f"Skipping completed row {index}")
            continue

        print(f"\nGenerating AI text for row {index}...")

        try:
            ai_text = rewrite_with_ai(row["text"])

            records.append({
                "source_id": index,
                "text": ai_text,
                "label": 1,
                "category": row["category"],
                "source_article": row["source_article"],
                "source_url": row["source_url"],
                "generator_model": MODEL,
            })

            # Save after each successful generation
            pd.DataFrame(records).to_csv(
                OUTPUT_FILE,
                index=False,
            )

            completed_ids.add(index)

            print("Generated successfully!")
            print(ai_text[:150])

            # Pause between API requests
            time.sleep(5)

        except Exception as error:
            print("Generation failed:", error)

            # Stop on API quota or billing errors
            if "429" in str(error):
                print("API quota reached. Stopping safely.")
                break

            # Skip failed paragraphs
            print("Skipping this paragraph for now.")
            time.sleep(10)
            continue

    print("\nAI generation step finished.")
    print(f"Saved samples: {len(records)}")


if __name__ == "__main__":
    main()
