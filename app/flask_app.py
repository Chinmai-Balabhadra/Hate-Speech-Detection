"""
Flask web app and REST API for hate speech detection.
"""

from __future__ import annotations

import csv
import io
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from predict import CLASSICAL_MODEL_REGISTRY, MODEL_ALIASES, predict, predict_batch  # noqa: E402
from app.gemini_client import analyze_with_gemini, gemini_available  # noqa: E402

MAX_TEXT_LENGTH = 5_000
MAX_BATCH_SIZE = 200
ALLOWED_MODELS = sorted(MODEL_ALIASES)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


def _json_error(message: str, status: int) -> tuple[Any, int]:
    return jsonify({"error": message}), status


def _payload() -> dict[str, Any]:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {}
    return data


def _model_ready() -> bool:
    return (
        (BASE_DIR / "models" / "best_model.pkl").exists()
        and (BASE_DIR / "models" / "tfidf_vectorizer.pkl").exists()
    )


def _validate_model(model_name: str) -> str:
    resolved = MODEL_ALIASES.get(model_name, model_name)
    return resolved if resolved in CLASSICAL_MODEL_REGISTRY or resolved == "hf_transformer" else "best_model"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    results_path = BASE_DIR / "models" / "results.json"
    results = {}
    if results_path.exists():
        with open(results_path, encoding="utf-8") as f:
            results = json.load(f)
    return render_template("dashboard.html", results=results)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_ready": _model_ready()})


@app.route("/api/status")
def api_status():
    metadata_path = BASE_DIR / "models" / "metadata.json"
    metadata = {}
    if metadata_path.exists():
        with open(metadata_path, encoding="utf-8") as f:
            metadata = json.load(f)
    return jsonify({
        "model_ready": _model_ready(),
        "supported_languages": ["English", "Hindi", "Telugu", "Tamil", "Transliterated / mixed"],
        "gemini_available": gemini_available(),
        "metadata": metadata,
    })


@app.route("/docs")
def docs():
    return jsonify({
        "title": "Multilingual Hate Speech Detection API",
        "endpoints": {
            "POST /api/predict": {"body": {"text": "string", "model": "best_model"}},
            "POST /api/batch": {"body": {"texts": ["string"], "model": "best_model"}},
            "POST /api/upload": "multipart CSV upload with a text column",
            "POST /api/voice_predict": "multipart audio upload (wav, flac, mp3, m4a, ogg)",
            "GET /api/status": "model and language support metadata",
            "GET /api/models": "training metrics and model comparison",
        },
    })


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = _payload()
    text = str(data.get("text", "")).strip()
    model_name = _validate_model(str(data.get("model", "best_model")))

    if not text:
        return _json_error("Text is required.", 400)
    if len(text) > MAX_TEXT_LENGTH:
        return _json_error(f"Text must be {MAX_TEXT_LENGTH} characters or fewer.", 413)

    try:
        result = predict(text, model_name=model_name)
        if bool(data.get("include_gemini_review", False)):
            if not gemini_available():
                result["gemini_review"] = {"available": False, "error": "Set GEMINI_API_KEY or GOOGLE_API_KEY to enable Gemini."}
            else:
                try:
                    result["gemini_review"] = analyze_with_gemini(text, result)
                except Exception as exc:
                    logger.exception("Gemini review failed")
                    result["gemini_review"] = {"available": False, "error": str(exc)}
        return jsonify(result)
    except FileNotFoundError as exc:
        logger.exception("Prediction artifacts missing")
        return _json_error(str(exc), 503)
    except Exception:
        logger.exception("Prediction failed")
        return _json_error("Prediction failed. Check server logs for details.", 500)


@app.route("/api/batch", methods=["POST"])
def api_batch():
    data = _payload()
    texts = data.get("texts", [])
    model_name = _validate_model(str(data.get("model", "best_model")))

    if not isinstance(texts, list):
        return _json_error("texts must be a list.", 400)
    texts = [str(text).strip() for text in texts if str(text).strip()]
    if not texts:
        return _json_error("At least one text value is required.", 400)
    if len(texts) > MAX_BATCH_SIZE:
        return _json_error(f"Batch size must be {MAX_BATCH_SIZE} rows or fewer.", 413)
    if any(len(text) > MAX_TEXT_LENGTH for text in texts):
        return _json_error(f"Each text must be {MAX_TEXT_LENGTH} characters or fewer.", 413)

    try:
        results = predict_batch(texts, model_name=model_name)
        return jsonify({"count": len(results), "results": results})
    except FileNotFoundError as exc:
        return _json_error(str(exc), 503)
    except Exception:
        logger.exception("Batch prediction failed")
        return _json_error("Batch prediction failed. Check server logs for details.", 500)


@app.route("/api/upload", methods=["POST"])
def api_upload():
    if "file" not in request.files:
        return _json_error("CSV file is required.", 400)
    uploaded = request.files["file"]
    if not uploaded.filename.lower().endswith(".csv"):
        return _json_error("Only CSV files are supported.", 400)

    content = uploaded.read().decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames or "text" not in reader.fieldnames:
        return _json_error("CSV must include a text column.", 400)

    texts = []
    for row in reader:
        value = str(row.get("text", "")).strip()
        if value:
            texts.append(value)
        if len(texts) > MAX_BATCH_SIZE:
            return _json_error(f"CSV upload is limited to {MAX_BATCH_SIZE} rows.", 413)

    return jsonify({"count": len(texts), "results": predict_batch(texts)})


@app.route("/api/models", methods=["GET"])
def api_models():
    results_path = BASE_DIR / "models" / "results.json"
    if not results_path.exists():
        return _json_error("Models are not trained yet.", 503)
    with open(results_path, encoding="utf-8") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", host="0.0.0.0", port=port)
