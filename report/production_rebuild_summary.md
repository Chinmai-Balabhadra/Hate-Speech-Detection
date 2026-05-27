# Production Rebuild Summary

## Critical Issues Found

- Earlier preprocessing removed non-English scripts, which broke Hindi, Telugu, and Tamil inference.
- Rule-based confidence floors could force labels and made some outputs look static.
- The dataset is imbalanced toward offensive language, so hate-speech precision is the main model risk.
- The UI did not clearly expose inference source, uncertainty, or language metadata.
- API keys were not part of the project configuration model.

## Fixes Applied

- Rebuilt preprocessing to preserve Unicode, Indic scripts, transliterated text, negation, hashtags, and contextual words.
- Removed label-forcing policy logic and hardcoded confidence floors from inference.
- Predictions now come from loaded model artifacts via `predict_proba`.
- Added model-derived feature contribution highlights for explainability where the estimator supports coefficients.
- Added language detection metadata, probability margin, normalized entropy, and explicit `inference_source`.
- Added optional Gemini review support through `GEMINI_API_KEY` or `GOOGLE_API_KEY`; the key is never stored in source code.
- Rebuilt the UI with dynamic API calls, voice transcription, real probability bars, batch analysis, prediction history, and export.
- Added FastAPI service, Flask fallback, tests, Docker setup, and deployment docs.

## Current Baseline Evaluation

The selected local model is `TF-IDF + Logistic Regression`.

- Accuracy: 0.8808
- Accuracy: 0.8874
- Balanced accuracy: 0.8452
- Macro F1: 0.8123
- Production multilingual smoke accuracy: 1.0000
- Hate Speech F1: 0.67
- Offensive Language F1: 0.93
- Normal Speech F1: 0.84

## Transformer Benchmark Status

The codebase now has a production-ready dynamic sklearn baseline. A full transformer benchmark requires GPU time and larger audited multilingual corpora. Recommended production comparison:

- DistilBERT: English-only/mostly-English baseline.
- HateBERT: strong English abuse-domain baseline, weak for Indian languages.
- mBERT: multilingual baseline.
- XLM-RoBERTa: preferred multilingual transformer candidate.
- IndicBERT: preferred Indian-language candidate.

Promotion criteria should include per-language macro F1, expected calibration error, false-positive rate on benign identity mentions, latency, memory footprint, and batch throughput.

## Bias And Reliability Notes

- The Davidson-style source data is English and offensive-heavy.
- Multilingual examples improve coverage but are not a replacement for large human-audited Hindi, Telugu, Tamil, Hinglish, Tanglish, and code-switched datasets.
- Low-confidence predictions should be reviewed by a human moderator.
- Gemini review is optional and separated from local calibrated inference to avoid silently changing model outputs.

## Architecture

```text
Browser UI
  | text / speech transcript / CSV
  v
FastAPI or Flask API
  | validation, upload limits, logging
  v
Inference Service
  | Unicode preprocessing -> language detection -> vectorizer -> trained model predict_proba
  v
Dynamic Response
  | label, probabilities, confidence band, uncertainty, model feature explanations
  v
UI Dashboard / JSON Export / Batch Table

Optional:
Gemini Review
  | environment variable key only
  v
Second-opinion explanation, never label override
```
