
import os
import re

import joblib
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

# Step 1: Load our datasets
human = pd.read_csv("data/human_text.csv")
ai = pd.read_csv("data/ai_text.csv")

print("Human paragraphs:", len(human))
print("AI paragraphs:", len(ai))

# Step 2: Match each AI rewrite with its original
human = human.reset_index().rename(
    columns={"index": "source_id"}
)

ai = ai.drop_duplicates(subset="source_id")
ai["source_id"] = ai["source_id"].astype(int)

paired = human.merge(
    ai[["source_id", "text"]],
    on="source_id",
    how="inner",
    suffixes=("_human", "_ai"),
)

print("Matched pairs:", len(paired))


# Step 3: Clean text
def clean_text(text):
    text = str(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def valid_text(text):
    words = text.split()

    if not 40 <= len(words) <= 250:
        return False

    # Remove obvious bibliography/reference paragraphs
    beginning = text.lower()[:100]

    blocked = [
        "references:",
        "further reading",
        "external links",
        "additional resources",
        "recommended sources",
        "this section lists",
        "external resources",
        "additional sources",
        "a collection of web-based",
    ]

    return not any(term in beginning for term in blocked)


paired["text_human"] = paired["text_human"].apply(clean_text)
paired["text_ai"] = paired["text_ai"].apply(clean_text)

paired = paired[
    paired["text_human"].apply(valid_text)
    & paired["text_ai"].apply(valid_text)
].copy()

print("Valid pairs:", len(paired))

if len(paired) < 30:
    raise ValueError("Not enough valid pairs for training.")

# Step 4: Create balanced labeled records
human_rows = paired[
    ["text_human", "source_article"]
].rename(columns={"text_human": "text"})

human_rows["label"] = 0

ai_rows = paired[
    ["text_ai", "source_article"]
].rename(columns={"text_ai": "text"})

ai_rows["label"] = 1

dataset = pd.concat(
    [human_rows, ai_rows],
    ignore_index=True,
)

dataset = dataset.sample(
    frac=1,
    random_state=42,
).reset_index(drop=True)

os.makedirs("data/processed", exist_ok=True)
os.makedirs("models", exist_ok=True)

dataset.to_csv(
    "data/processed/clean_dataset.csv",
    index=False,
)

print("\nClean dataset shape:", dataset.shape)
print("Class distribution:")
print(dataset["label"].value_counts())

# Step 5: Split by Wikipedia article
# Related paragraphs must not appear in both sets.
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42,
)

train_idx, test_idx = next(
    splitter.split(
        dataset,
        dataset["label"],
        groups=dataset["source_article"],
    )
)

train = dataset.iloc[train_idx]
test = dataset.iloc[test_idx]

train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)

print("\nTraining rows:", len(train))
print("Testing rows:", len(test))

# Step 6: Train ML model
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True,
        ),
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42,
        ),
    ),
])

print("\nTraining model...")

model.fit(train["text"], train["label"])

# Step 7: Evaluate model
predictions = model.predict(test["text"])

accuracy = accuracy_score(
    test["label"],
    predictions,
)

print("\nMODEL RESULTS")
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification report:")
print(
    classification_report(
        test["label"],
        predictions,
        target_names=["Human", "AI"],
        zero_division=0,
    )
)

print("Confusion matrix:")
print(confusion_matrix(test["label"], predictions))

# Step 8: Save trained model
joblib.dump(model, "models/text_detector.joblib")

print("\nModel saved successfully!")
print("Location: models/text_detector.joblib")
