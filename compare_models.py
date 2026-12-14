
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, f1_score

train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        random_state=42
    ),
    "Linear SVM": LinearSVC(
        random_state=42
    ),
    "Naive Bayes": MultinomialNB()
}

results = []

for name, classifier in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True
        )),
        ("classifier", classifier)
    ])

    pipeline.fit(train["text"], train["label"])

    predictions = pipeline.predict(test["text"])

    accuracy = accuracy_score(
        test["label"],
        predictions
    )

    f1 = f1_score(
        test["label"],
        predictions
    )

    results.append({
        "Model": name,
        "Accuracy": round(accuracy * 100, 2),
        "F1 Score": round(f1, 4)
    })

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")
print(results_df.to_string(index=False))
