"""Production FastAPI service for multilingual hate speech detection."""

from __future__ import annotations

import csv
import io
import json
import logging
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.requests import Request

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from predict import CLASSICAL_MODEL_REGISTRY, MODEL_ALIASES, predict, predict_batch  # noqa: E402
from app.gemini_client import analyze_with_gemini, gemini_available  # noqa: E402

MAX_TEXT_LENGTH = 5_000
MAX_BATCH_SIZE = 200
MAX_UPLOAD_SIZE = 4 * 1024 * 1024
ALLOWED_AUDIO_EXTENSIONS = {".wav", ".flac", ".mp3", ".m4a", ".ogg"}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("hatespeech.api")

app = FastAPI(
    title="Multilingual Hate Speech Detection API",
    version="2.1.0",
    description="Transformer-backed multilingual hate speech detection with real-time text and voice support.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)
    model: str = "best_model"
    include_gemini_review: bool = False


class BatchRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=MAX_BATCH_SIZE)
    model: str = "best_model"


class VoicePredictionResponse(BaseModel):
    transcript: str
    result: dict[str, Any]


def _model_name(name: str) -> str:
    resolved = MODEL_ALIASES.get(name, name)
    return resolved if resolved in CLASSICAL_MODEL_REGISTRY or resolved == "hf_transformer" else "best_model"


def _model_ready() -> bool:
    return (
        (BASE_DIR / "models" / "best_model.pkl").exists()
        and (BASE_DIR / "models" / "tfidf_vectorizer.pkl").exists()
    )


@app.on_event("startup")
async def startup_diagnostics() -> None:
    logger.info("Starting Hate Speech API from %s", BASE_DIR)
    logger.info("Classical model ready: %s", _model_ready())
    logger.info("Available model aliases: %s", sorted(MODEL_ALIASES))


def _is_audio_file(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_AUDIO_EXTENSIONS


def _transcribe_audio_bytes(data: bytes, filename: str) -> str:
    audio_path = None
    try:
        import whisper

        model = whisper.load_model("small")
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as handle:
            handle.write(data)
            audio_path = Path(handle.name)
        result = model.transcribe(str(audio_path), language="auto")
        return result.get("text", "").strip()
    except Exception:
        try:
            import speech_recognition as sr
        except ImportError as exc:
            raise RuntimeError("Install openai-whisper or SpeechRecognition for audio transcription.") from exc

        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as handle:
            handle.write(data)
            audio_path = Path(handle.name)
        recognizer = sr.Recognizer()
        with sr.AudioFile(str(audio_path)) as source:
            audio = recognizer.record(source)
        try:
            return recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            raise HTTPException(status_code=422, detail="Unable to transcribe the audio file.")
        except sr.RequestError as exc:
            raise HTTPException(status_code=503, detail=f"Speech recognition service failed: {exc}")
    finally:
        if audio_path is not None and audio_path.exists():
            try:
                audio_path.unlink()
            except OSError:
                pass


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    results_path = BASE_DIR / "models" / "results.json"
    results: dict[str, Any] = {}
    if results_path.exists():
        with open(results_path, encoding="utf-8") as f:
            results = json.load(f)
    return templates.TemplateResponse("dashboard.html", {"request": request, "results": results})


@app.get("/health")
async def health():
    model_ready = _model_ready()
    return {"status": "ok", "model_ready": model_ready}


@app.get("/api/status")
async def status():
    metadata_path = BASE_DIR / "models" / "metadata.json"
    metadata: dict[str, Any] = {}
    if metadata_path.exists():
        with open(metadata_path, encoding="utf-8") as f:
            metadata = json.load(f)
    return {
        "model_ready": _model_ready(),
        "supported_languages": ["English", "Hindi", "Telugu", "Tamil", "Transliterated / mixed"],
        "gemini_available": gemini_available(),
        "metadata": metadata,
    }


@app.post("/api/predict")
async def api_predict(payload: PredictRequest):
    try:
        result = predict(payload.text.strip(), model_name=_model_name(payload.model))
        if payload.include_gemini_review:
            if not gemini_available():
                result["gemini_review"] = {"available": False, "error": "Set GEMINI_API_KEY or GOOGLE_API_KEY to enable Gemini."}
            else:
                try:
                    result["gemini_review"] = analyze_with_gemini(payload.text.strip(), result)
                except Exception as exc:
                    logger.exception("Gemini review failed")
                    result["gemini_review"] = {"available": False, "error": str(exc)}
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Prediction failed. Check server logs.") from exc


@app.post("/api/batch")
async def api_batch(payload: BatchRequest):
    texts = [text.strip() for text in payload.texts if text.strip()]
    if not texts:
        raise HTTPException(status_code=400, detail="At least one text value is required.")
    if any(len(text) > MAX_TEXT_LENGTH for text in texts):
        raise HTTPException(status_code=413, detail=f"Each text must be {MAX_TEXT_LENGTH} characters or fewer.")
    if len(texts) > MAX_BATCH_SIZE:
        raise HTTPException(status_code=413, detail=f"Batch size must be {MAX_BATCH_SIZE} rows or fewer.")
    try:
        results = predict_batch(texts, model_name=_model_name(payload.model))
        return {"count": len(results), "results": results}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Batch prediction failed")
        raise HTTPException(status_code=500, detail="Batch prediction failed. Check server logs.") from exc


@app.post("/api/upload")
async def api_upload(file: UploadFile = File(...)):
    filename = file.filename or ""
    if not filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="CSV upload is limited to 4 MB.")

    reader = csv.DictReader(io.StringIO(content.decode("utf-8", errors="replace")))
    if not reader.fieldnames or "text" not in reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV must include a text column.")

    texts = []
    for row in reader:
        value = str(row.get("text", "")).strip()
        if value:
            texts.append(value)
        if len(texts) > MAX_BATCH_SIZE:
            raise HTTPException(status_code=413, detail=f"CSV upload is limited to {MAX_BATCH_SIZE} rows.")
    try:
        return {"count": len(texts), "results": predict_batch(texts)}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("CSV prediction failed")
        raise HTTPException(status_code=500, detail="CSV prediction failed. Check server logs.") from exc


@app.post("/api/voice_predict", response_model=VoicePredictionResponse)
async def api_voice_predict(file: UploadFile = File(...)):
    filename = file.filename or ""
    if not _is_audio_file(filename):
        raise HTTPException(status_code=400, detail="Supported audio files: wav, flac, mp3, m4a, ogg.")
    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="Audio upload is limited to 4 MB.")
    try:
        transcript = _transcribe_audio_bytes(content, filename)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Audio transcription failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if not transcript:
        raise HTTPException(status_code=422, detail="Audio could not be transcribed.")
    result = predict(transcript)
    return {"transcript": transcript, "result": result}


@app.get("/api/models")
async def api_models():
    results_path = BASE_DIR / "models" / "results.json"
    if not results_path.exists():
        raise HTTPException(status_code=503, detail="Models are not trained yet.")
    with open(results_path, encoding="utf-8") as f:
        return json.load(f)
