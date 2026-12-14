# TextOrigin — AI-Generated Text Detector

**An end-to-end NLP and machine learning application for identifying patterns associated with AI-generated and human-written text.**

Built with Python, Scikit-learn, FastAPI, React, Vite, and Docker.

## Overview

TextOrigin is a full-stack machine learning application that analyzes user-submitted text and predicts whether its writing patterns are more consistent with human-written or AI-generated content.

The project covers the complete ML workflow: collecting data, generating labeled examples, preprocessing text, training classifiers, evaluating results, building a REST API, and integrating a responsive web interface.

## Features

- Human-written vs. AI-generated text classification
- Interactive text analysis with human and AI scores
- TF-IDF feature extraction and Logistic Regression classification
- Comparison with Linear SVM and Multinomial Naive Bayes
- FastAPI prediction endpoint with input validation
- React-based developer-tool dashboard
- Docker-based deployment configuration

## Tech Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Machine Learning | Scikit-learn |
| Feature Extraction | TF-IDF |
| Classifier | Logistic Regression |
| Data Processing | Pandas |
| Backend | FastAPI |
| Frontend | React, Vite, Tailwind CSS |
| Containerization | Docker |

## Dataset

The dataset was constructed using non-political Wikipedia articles covering technology, science, astronomy, wildlife, and geography.

- 566 human-source paragraphs collected from Wikipedia
- 208 corresponding AI-generated rewrites using Gemini
- 199 valid text pairs after preprocessing
- 398 balanced labeled examples used for modeling

**Labels:** 0 = human-source, 1 = AI-generated.

The preprocessing pipeline removes invalid samples, cleans whitespace, and creates balanced classes. Training and testing data are separated by source article to reduce information leakage.

## Model Training and Evaluation

The baseline model uses TF-IDF to convert text into numerical features and Logistic Regression for binary classification.

Three algorithms were evaluated:

| Model | Accuracy | F1 Score |
|---|---:|---:|
| Logistic Regression | 95.95% | 0.9589 |
| Linear SVM | 95.95% | 0.9589 |
| Multinomial Naive Bayes | 95.95% | 0.9589 |

Evaluation was performed on 74 held-out examples, with 324 training examples.

**Confusion matrix:**

```text
             Predicted Human   Predicted AI
Actual Human       36               1
Actual AI           2              35
```

These metrics describe performance on a small Wikipedia-based test set. They do not establish reliability across all AI generators, writing styles, or real-world content. Prediction scores should not be treated as verified authorship probabilities.

## Application Architecture

```text
User enters text
       |
       v
React frontend
       |
       v
FastAPI /api/predict
       |
       v
TF-IDF feature extraction
       |
       v
Logistic Regression classifier
       |
       v
Human / AI prediction scores
       |
       v
Results displayed in browser
```

## Project Structure

```text
text-origin-detector/
├── frontend/               # React application
├── models/
│   └── text_detector.joblib
├── app.py                  # FastAPI backend
├── collect_data.py         # Wikipedia data collection
├── generate_ai_data.py     # AI text generation
├── train_model.py          # Preprocessing and training
├── compare_models.py       # Model comparison
├── requirements.txt
├── Dockerfile
└── .dockerignore
```

## Running Locally

### Backend

```bash
python -m venv .venv
```

Activate the virtual environment, then run:

```bash
pip install -r requirements.txt
python -m uvicorn app:app --reload
```

### Frontend development

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### Production build

```bash
cd frontend
npm install
npm run build
cd ..
python -m uvicorn app:app
```

Open `http://127.0.0.1:8000`.

## API

**POST `/api/predict`**

Example request:

```json
{
  "text": "Enter a paragraph containing at least twenty words for analysis."
}
```

The API returns the predicted category, human and AI model scores, word count, and a disclaimer. Inputs require at least 20 words.

## Limitations and Future Improvements

The current classifier is trained on a relatively small set of Wikipedia paragraphs and rewrites from one AI model. Its predictions may be less reliable for personal writing, newer language models, paraphrased content, or unfamiliar domains.

Planned enhancements include:

- Training on larger and more diverse datasets
- Cross-generator evaluation
- Probability calibration
- Fine-tuning transformer models such as BERT
- Expanded robustness and error analysis

## Author

Developed by [Umaer Ahamed](https://github.com/umaerahamed).

**Disclaimer:** TextOrigin is an experimental machine learning project. Its predictions are not definitive evidence of whether content was written by a human or generated by AI.
