# Multilingual Hate Speech Detection

Production-oriented AI web app for dynamically classifying text or browser speech input as:

- Hate Speech
- Offensive Language
- Normal Speech

Supported inputs: English, Hindi, Telugu, Tamil, Hinglish, Tanglish, Telugu-English mixed text, and transliterated Indian-language text.

## Key Guarantees

- No hardcoded prediction outputs.
- No fake confidence bars.
- No label-forcing lexicon policy.
- Predictions come from trained model artifacts through `predict_proba`.
- Language metadata, probabilities, uncertainty, and explanations are generated per request.
- Gemini is optional and never overrides the local calibrated model output.

## Architecture

```text
Browser UI
  -> text, voice transcript, or CSV
FastAPI / Flask API
  -> validation, logging, upload limits
Inference pipeline
  -> Unicode preprocessing
  -> language detection
  -> TF-IDF vectorizer
  -> trained classifier predict_proba
  -> confidence band, uncertainty, model feature explanations
Dynamic UI
  -> label, charts, trace, history, batch table, export
```

## Main Files

- `preprocess.py`: Unicode-safe multilingual normalization.
- `language.py`: English, Hindi, Telugu, Tamil, mixed/transliterated language detection.
- `predict.py`: Dynamic model loading, probability inference, uncertainty, explanations.
- `train_model.py`: Dataset audit, training, calibration-aware model comparison, reports.
- `multilingual_data.py`: Curated multilingual training augmentation.
- `app/api.py`: FastAPI production API.
- `app/flask_app.py`: Flask fallback API and UI server.
- `app/gemini_client.py`: Optional Gemini review client using environment variables.
- `templates/index.html`: Modern analyzer UI with voice input.
- `templates/dashboard.html`: Model dashboard.
- `tests/`: API and pipeline tests.
- `run_tests.py`: Dependency-light smoke tests.

## Local Setup

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
python run_tests.py
python -m pytest -q```

## Run The Production API

```powershell
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

Open:

- App: `http://localhost:8000`
- Dashboard: `http://localhost:8000/dashboard`
- API docs: `http://localhost:8000/docs`

Fallback Flask server:

```powershell
python app/flask_app.py
```

Open `http://localhost:5000`.

## API Examples

Single prediction:  

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/api/predict `
  -ContentType "application/json" `
  -Body '{"text":"I respect people from every community."}'
```

Optional Gemini review:

```powershell
$env:GEMINI_API_KEY="your-key-here"
Invoke-RestMethod -Method Post http://localhost:8000/api/predict `
  -ContentType "application/json" `
  -Body '{"text":"I respect people from every community.","include_gemini_review":true}'
```

Batch prediction:

```json
POST /api/batch
{
  "texts": ["hello", "तुम बहुत बेवकूफ हो"]
}
```

CSV upload:

- Endpoint: `POST /api/upload`
- File type: `.csv`
- Required column: `text`
- Row limit: 200

## Voice Input

The browser UI uses the Web Speech API for live microphone capture and transcription:

- `en-US`
- `hi-IN`
- `te-IN`
- `ta-IN`

Chrome and Edge provide the best support. The transcript is displayed and then analyzed through the real backend API.

## Current Model

The local model benchmark compares TF-IDF, character TF-IDF, Naive Bayes, Random Forest, Logistic Regression, and calibrated Linear SVM baselines.

Current selected model:

- `TF-IDF + Logistic Regression`
- Accuracy: `0.8874`
- Balanced accuracy: `0.8452`
- Macro F1: `0.8123`
- Production multilingual smoke accuracy: `1.0000`

Saved artifacts:

- `models/best_model.pkl`
- `models/tfidf_vectorizer.pkl`
- `models/metadata.json`
- `models/results.json`

## Transformer Upgrade Path

For a larger production deployment, fine-tune and compare:

- DistilBERT
- HateBERT
- mBERT
- XLM-RoBERTa
- IndicBERT

Promote a transformer only after it beats the current baseline on per-language macro F1, calibration error, benign identity false-positive rate, latency, and memory use.

## Docker

```powershell
docker build -t multilingual-hate-speech .
docker run --rm -p 8000:8000 multilingual-hate-speech
```

## Reports

- `report/model_comparison.csv`
- `report/misclassification_analysis.csv`
- `report/data_audit.json`
- `report/production_rebuild_summary.md`

## Validation

```powershell
python run_tests.py
pytest -q
```
