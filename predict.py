"""Prediction utilities for multilingual hate speech detection."""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from language import detect_language  # noqa: E402
from preprocess import preprocess_text  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
LOGGER = logging.getLogger(__name__)

LABEL_MAP = {0: "Hate Speech", 1: "Offensive Language", 2: "Normal Speech"}
COLOR_MAP = {
    "Hate Speech": "#dc2626",
    "Offensive Language": "#d97706",
    "Normal Speech": "#059669",
}
CONFIDENCE_LEVELS = (
    (0.80, "High", "The model has a strong calibrated signal for this class."),
    (0.62, "Medium", "The model has a useful signal, but nearby classes should be reviewed."),
    (0.0, "Low", "The model is uncertain; route this item for human review."),
)

CLASSICAL_MODEL_REGISTRY = {
    "best_model": {
        "model_file": "best_model.pkl",
        "vectorizer_file": "tfidf_vectorizer.pkl",
        "model_label": "Logistic Regression",
    },
    "logistic_regression": {
        "model_file": "best_model.pkl",
        "vectorizer_file": "tfidf_vectorizer.pkl",
        "model_label": "Logistic Regression",
    },
    "tfidf_logistic_regression": {
        "model_file": "tfidf_logistic_regression.pkl",
        "vectorizer_file": "tfidf_logistic_regression_vectorizer.pkl",
        "model_label": "Logistic Regression",
    },
    "svm": {
        "model_file": "tfidf_calibrated_linear_svm.pkl",
        "vectorizer_file": "tfidf_calibrated_linear_svm_vectorizer.pkl",
        "model_label": "TF-IDF SVM",
    },
    "naive_bayes": {
        "model_file": "count_complement_naive_bayes.pkl",
        "vectorizer_file": "count_complement_naive_bayes_vectorizer.pkl",
        "model_label": "Count Complement NB",
    },
}

MODEL_ALIASES = {
    "best": "best_model",
    "best_model": "best_model",
    "logistic_regression": "best_model",
    "tfidf_logistic_regression": "tfidf_logistic_regression",
    "svm": "svm",
    "tfidf_calibrated_linear_svm": "svm",
    "naive_bayes": "naive_bayes",
    "count_complement_naive_bayes": "naive_bayes",
    "transformer": "hf_transformer",
    "hf_transformer": "hf_transformer",
}

DEFAULT_MODEL = "best_model"
DEFAULT_TRANSFORMER_DIR = MODEL_DIR / "hf_transformer"


def _slug(model_name: str) -> str:
    return MODEL_ALIASES.get(model_name, model_name)


def _load_transformer_artifacts(model_name: str = "hf_transformer") -> tuple[Any, Any, dict[str, Any]]:
    try:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Transformers are not installed. Install transformers and torch to use transformer artifacts."
        ) from exc

    model_dir = MODEL_DIR / model_name
    if not model_dir.exists() and DEFAULT_TRANSFORMER_DIR.exists():
        model_dir = DEFAULT_TRANSFORMER_DIR

    if not model_dir.exists() or not (model_dir / "config.json").exists():
        raise FileNotFoundError(
            "Transformer model artifacts were not found. Run "
            "`python -c \"from training import train_transformer; train_transformer()\"` "
            f"when transformer training is available. Missing expected files under {model_dir}."
        )

    LOGGER.info("Loading transformer artifacts from %s", model_dir)
    tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    metadata = {}
    metadata_path = MODEL_DIR / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path, encoding="utf-8") as f:
            metadata = json.load(f)

    return tokenizer, model, metadata


def _load_classical_artifacts(model_name: str) -> tuple[Any, Any, dict[str, Any]]:
    model_spec = CLASSICAL_MODEL_REGISTRY.get(model_name)
    if model_spec is None:
        raise FileNotFoundError(
            f"The model alias '{model_name}' is not supported. Use one of: {', '.join(CLASSICAL_MODEL_REGISTRY)}."
        )

    model_path = MODEL_DIR / model_spec["model_file"]
    vectorizer_path = MODEL_DIR / model_spec["vectorizer_file"]
    if not model_path.exists() or not vectorizer_path.exists():
        raise FileNotFoundError(
            "Classical model artifacts were not found. Run `python train_model.py` first. "
            f"Missing expected files: {model_path} or {vectorizer_path}."
        )

    LOGGER.info("Loading classical model artifacts: %s and %s", model_path, vectorizer_path)
    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)
    metadata = {}
    metadata_path = MODEL_DIR / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path, encoding="utf-8") as f:
            metadata = json.load(f)
    metadata.setdefault("model_label", model_spec["model_label"])
    metadata.setdefault("model_name", model_path.stem)
    return vectorizer, model, metadata


@lru_cache(maxsize=8)
def _load_artifacts(model_name: str = "best_model") -> tuple[Any, Any, dict[str, Any], str]:
    slug = _slug(model_name)
    if slug in CLASSICAL_MODEL_REGISTRY:
        tokenizer, model, metadata = _load_classical_artifacts(slug)
        return tokenizer, model, metadata, "classical"
    return _load_transformer_artifacts(slug) + ("transformer",)


def _softmax(logits: np.ndarray) -> np.ndarray:
    exp = np.exp(logits - np.max(logits, axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def _confidence_band(confidence: float) -> dict[str, str]:
    for threshold, label, detail in CONFIDENCE_LEVELS:
        if confidence >= threshold:
            return {"level": label, "description": detail}
    return {"level": "Low", "description": CONFIDENCE_LEVELS[-1][2]}


def _uncertainty(probability_vector: np.ndarray) -> dict[str, float]:
    sorted_probs = np.sort(probability_vector)[::-1]
    margin = float(sorted_probs[0] - sorted_probs[1]) if len(sorted_probs) > 1 else 1.0
    entropy = float(-(probability_vector * np.log(np.clip(probability_vector, 1e-12, 1.0))).sum())
    max_entropy = float(np.log(len(probability_vector))) if len(probability_vector) else 1.0
    return {
        "margin": round(margin, 4),
        "normalized_entropy": round(entropy / max_entropy, 4) if max_entropy else 0.0,
    }


def _model_highlights(probability_vector: np.ndarray, text: str) -> list[dict[str, Any]]:
    return [
        {"term": LABEL_MAP[int(idx)], "score": float(probability_vector[idx])}
        for idx in np.argsort(probability_vector)[::-1]
        if probability_vector[idx] > 0
    ]


def _explain(label: str, confidence: float, highlights: list[dict[str, Any]], language_name: str) -> str:
    band = _confidence_band(confidence)
    top = ", ".join(item["term"] for item in highlights[:3]) if highlights else None
    if top:
        return (
            f"{band['level']} confidence. The {language_name} input was classified as {label.lower()} "
            f"with top probabilities: {top}."
        )
    return (
        f"{band['level']} confidence. The {language_name} input was classified as {label.lower()}."
    )


def _build_result(text: str, probability_vector: np.ndarray, metadata: dict[str, Any]) -> dict[str, Any]:
    probability_vector = np.asarray(probability_vector, dtype=float)
    if probability_vector.sum() > 0:
        probability_vector = probability_vector / probability_vector.sum()

    label_id = int(np.argmax(probability_vector))
    label = LABEL_MAP[label_id]
    probabilities = {LABEL_MAP[idx]: float(probability_vector[idx]) for idx in range(len(LABEL_MAP))}
    highlights = _model_highlights(probability_vector, text)
    confidence = float(probability_vector[label_id])
    band = _confidence_band(confidence)
    language = detect_language(text)
    cleaned = preprocess_text(text)

    return {
        "text": text,
        "cleaned_text": cleaned,
        "label": label,
        "class_id": label_id,
        "confidence": round(confidence, 4),
        "confidence_level": band["level"],
        "confidence_description": band["description"],
        "probabilities": {k: round(v, 4) for k, v in probabilities.items()},
        "uncertainty": _uncertainty(probability_vector),
        "color": COLOR_MAP[label],
        "highlights": highlights,
        "explanation": _explain(label, confidence, highlights, language.name),
        "policy_note": None,
        "language": language.__dict__,
        "model": metadata.get("model_label", metadata.get("model_name", "best_model")),
        "inference_source": "local_model_predict_proba",
    }


def predict(text: str, model_name: str = "best_model") -> dict[str, Any]:
    artifact, model, metadata, artifact_type = _load_artifacts(model_name)
    cleaned_text = preprocess_text(text)
    if artifact_type == "classical":
        inputs = artifact.transform([cleaned_text or text])
        probabilities = model.predict_proba(inputs)[0]
        return _build_result(text, probabilities, metadata)

    # Transformer fallback, only used if a transformer model is present.
    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Transformer inference requires torch and transformers.") from exc

    tokenizer = artifact
    model.eval()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    inputs = tokenizer(cleaned_text or text, truncation=True, padding=True, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    logits = outputs.logits.cpu().numpy()
    return _build_result(text, _softmax(logits[0]), metadata)


def predict_batch(texts: list[str], model_name: str = "best_model", batch_size: int = 16) -> list[dict[str, Any]]:
    artifact, model, metadata, artifact_type = _load_artifacts(model_name)

    if artifact_type == "classical":
        cleaned_texts = [preprocess_text(text) or text for text in texts]
        inputs = artifact.transform(cleaned_texts)
        probabilities = model.predict_proba(inputs)
        return [_build_result(text, probabilities[idx], metadata) for idx, text in enumerate(texts)]

    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Transformer inference requires torch and transformers.") from exc

    tokenizer = artifact
    model.eval()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    results: list[dict[str, Any]] = []
    for start in range(0, len(texts), batch_size):
        batch_texts = texts[start : start + batch_size]
        cleaned = [preprocess_text(text) or text for text in batch_texts]
        inputs = tokenizer(cleaned, truncation=True, padding=True, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = model(**inputs)
        logits = outputs.logits.cpu().numpy()
        for text, batch_logits in zip(batch_texts, logits):
            results.append(_build_result(text, _softmax(batch_logits), metadata))
    return results


if __name__ == "__main__":
    examples = [
        "I love spending time with my family and friends.",
        "तुम बहुत बेवकूफ हो और चुप रहो",
        "నాకు నా కుటుంబంతో సమయం గడపడం చాలా ఇష్టం",
        "அந்த மக்கள் பூச்சிகள் அவர்களை நாட்டிலிருந்து அகற்ற வேண்டும்",
    ]
    for text in examples:
        try:
            output = predict(text)
            print(f"{text} -> {output['label']} ({output['confidence']:.2%}) [{output['language']['name']}]")
        except Exception as exc:
            print(f"Prediction failed for '{text}': {exc}")
