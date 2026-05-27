"""Train a multilingual classical hate speech classifier using TF-IDF and Logistic Regression."""

from __future__ import annotations

import json
import logging
import inspect
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

from dataset.dataset_loader import load_dataset
from multilingual_data import multilingual_rows
from utils.preprocess import preprocess_text

LOGGER = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "models"
STATIC_DIR = BASE_DIR / "static"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)

LABEL_MAP = {0: "Hate Speech", 1: "Offensive Language", 2: "Normal Speech"}
DEFAULT_MODEL_LABEL = "Logistic Regression"


def _save_confusion_matrix(labels: list[int], predictions: list[int]) -> None:
    cm = confusion_matrix(labels, predictions, labels=list(LABEL_MAP.keys()))
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(LABEL_MAP)))
    ax.set_yticks(range(len(LABEL_MAP)))
    ax.set_xticklabels(list(LABEL_MAP.values()), rotation=45, ha="right")
    ax.set_yticklabels(list(LABEL_MAP.values()))
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, int(cm[i, j]), ha="center", va="center", color="black")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    fig.savefig(STATIC_DIR / "confusion_matrix.png", dpi=140)
    plt.close(fig)


def _save_class_distribution(labels: list[int]) -> None:
    distribution = pd.Series(labels).map(LABEL_MAP).value_counts().reindex(list(LABEL_MAP.values()), fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4))
    distribution.plot(kind="bar", color=["#dc2626", "#d97706", "#059669"], ax=ax)
    ax.set_title("Class Distribution")
    ax.set_ylabel("Count")
    ax.set_xlabel("Class")
    plt.tight_layout()
    fig.savefig(STATIC_DIR / "class_distribution.png", dpi=140)
    plt.close(fig)


def _save_model_comparison(metrics: dict[str, Any]) -> None:
    categories = ["accuracy", "balanced_accuracy", "precision_macro", "recall_macro", "f1_macro"]
    scores = [metrics.get(key, 0.0) for key in categories]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(categories, scores, color="#2563eb")
    ax.set_ylim(0, 1)
    ax.set_title("Model Performance")
    ax.set_ylabel("Score")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    fig.savefig(STATIC_DIR / "model_performance.png", dpi=140)
    plt.close(fig)


def _prepare_dataset() -> pd.DataFrame:
    df = load_dataset()
    bootstrap = pd.DataFrame(multilingual_rows())
    df = pd.concat([df, bootstrap], ignore_index=True)
    df["cleaned_text"] = df["tweet"].astype(str).apply(preprocess_text)
    df = df[df["cleaned_text"].str.strip().astype(bool)].reset_index(drop=True)
    if df.empty:
        raise RuntimeError("No valid text data found for training.")
    return df


def run_training() -> dict[str, Any]:
    df = _prepare_dataset()
    X = df["cleaned_text"].tolist()
    y = df["class"].astype(int).tolist()

    if len(set(y)) < len(LABEL_MAP):
        raise RuntimeError("Dataset does not contain all required class labels.")

    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.20,
        stratify=y,
        random_state=42,
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        stratify=y_temp,
        random_state=42,
    )

    vectorizer = TfidfVectorizer(min_df=2, ngram_range=(1, 2), max_features=35000)
    X_train_vectorized = vectorizer.fit_transform(X_train)
    X_val_vectorized = vectorizer.transform(X_val)
    X_test_vectorized = vectorizer.transform(X_test)

    class_weights = "balanced"
    model = LogisticRegression(
        solver="lbfgs",
        class_weight=class_weights,
        max_iter=500,
        random_state=42,
    )
    model.fit(X_train_vectorized, y_train)

    y_pred_test = model.predict(X_test_vectorized)
    y_proba_test = model.predict_proba(X_test_vectorized)

    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred_test)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, y_pred_test)),
        "precision_macro": float(precision_score(y_test, y_pred_test, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y_test, y_pred_test, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y_test, y_pred_test, average="macro", zero_division=0)),
        "report": classification_report(y_test, y_pred_test, target_names=list(LABEL_MAP.values()), zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, y_pred_test, labels=list(LABEL_MAP.keys())).tolist(),
    }

    _save_confusion_matrix(y_test, y_pred_test)
    _save_class_distribution(y)
    _save_model_comparison(metrics)

    joblib.dump(model, MODEL_DIR / "best_model.pkl")
    joblib.dump(vectorizer, MODEL_DIR / "tfidf_vectorizer.pkl")

    output = {
        "model_name": "best_model",
        "model_label": DEFAULT_MODEL_LABEL,
        "model_path": str(MODEL_DIR),
        "best_model": DEFAULT_MODEL_LABEL,
        "best_model_slug": "best_model",
        "selection_metric": "f1_macro",
        "models": {DEFAULT_MODEL_LABEL: metrics},
        "metrics": metrics,
        "audit": {
            "train_size": len(X_train),
            "validation_size": len(X_val),
            "test_size": len(X_test),
            "total_samples": len(df),
            "class_distribution": df["class"].value_counts().to_dict(),
        },
    }

    with open(MODEL_DIR / "results.json", "w", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2)

    metadata = {
        "model_name": "best_model",
        "model_label": DEFAULT_MODEL_LABEL,
        "label_map": LABEL_MAP,
        "num_labels": len(LABEL_MAP),
        "task": "hate_speech_classification",
        "training_dataset": "local hate speech dataset + multilingual bootstrap examples",
    }
    with open(MODEL_DIR / "metadata.json", "w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2)

    LOGGER.info("Training finished. Saved model and metadata to %s", MODEL_DIR)
    return output


def train_transformer(
    model_name: str = "distilbert-base-multilingual-cased",
    epochs: int = 2,
    batch_size: int = 8,
    max_length: int = 128,
    save_name: str = "hf_transformer",
) -> dict[str, Any]:
    """Fine-tune a Hugging Face transformer for the same classification task.

    This function is optional and will raise a helpful error if the required
    packages are not installed. It performs a lightweight training run and
    saves the model and tokenizer under `models/{save_name}`.
    """
    try:
        from datasets import Dataset as HFDataset
        from transformers import (
            AutoTokenizer,
            AutoModelForSequenceClassification,
            TrainingArguments,
            Trainer,
        )
    except Exception as exc:  # pragma: no cover - environment-dependent
        raise RuntimeError(
            "transformers and datasets are required for train_transformer. "
            "Install with: pip install transformers datasets"
        ) from exc

    df = _prepare_dataset()
    df = df[["cleaned_text", "class"]].rename(columns={"cleaned_text": "text", "class": "label"})
    if df.empty:
        raise RuntimeError("No data available for transformer training.")

    num_labels = len(LABEL_MAP)

    # split using sklearn to preserve stratification
    train_df, val_df = train_test_split(
        df, test_size=0.20, stratify=df["label"], random_state=42
    )

    train_ds = HFDataset.from_pandas(train_df.reset_index(drop=True))
    val_ds = HFDataset.from_pandas(val_df.reset_index(drop=True))

    tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)

    def _tokenize(batch: dict):
        return tokenizer(batch["text"], truncation=True, padding="max_length", max_length=max_length)

    train_ds = train_ds.map(_tokenize, batched=True, remove_columns=["text"])
    val_ds = val_ds.map(_tokenize, batched=True, remove_columns=["text"])

    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=num_labels)

    log_dir = BASE_DIR / "logs" / "hf"
    log_dir.mkdir(parents=True, exist_ok=True)

    output_dir = MODEL_DIR / save_name
    output_dir.mkdir(parents=True, exist_ok=True)

    training_args_kwargs = {
        "output_dir": str(output_dir),
        "num_train_epochs": epochs,
        "per_device_train_batch_size": batch_size,
        "per_device_eval_batch_size": batch_size,
        "save_strategy": "epoch",
        "logging_dir": str(log_dir),
        "load_best_model_at_end": True,
        "metric_for_best_model": "f1_macro",
        "disable_tqdm": False,
    }
    args_signature = inspect.signature(TrainingArguments.__init__).parameters
    if "eval_strategy" in args_signature:
        training_args_kwargs["eval_strategy"] = "epoch"
    else:
        training_args_kwargs["evaluation_strategy"] = "epoch"

    training_args = TrainingArguments(**training_args_kwargs)

    from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score

    def compute_metrics(eval_pred):
        logits, labels = eval_pred
        preds = np.argmax(logits, axis=-1)
        return {
            "accuracy": float(accuracy_score(labels, preds)),
            "precision_macro": float(precision_score(labels, preds, average="macro", zero_division=0)),
            "recall_macro": float(recall_score(labels, preds, average="macro", zero_division=0)),
            "f1_macro": float(f1_score(labels, preds, average="macro", zero_division=0)),
        }

    trainer_kwargs = {
        "model": model,
        "args": training_args,
        "train_dataset": train_ds,
        "eval_dataset": val_ds,
        "compute_metrics": compute_metrics,
    }
    trainer_signature = inspect.signature(Trainer.__init__).parameters
    if "processing_class" in trainer_signature:
        trainer_kwargs["processing_class"] = tokenizer
    else:
        trainer_kwargs["tokenizer"] = tokenizer

    trainer = Trainer(**trainer_kwargs)

    trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    metadata = {
        "model_name": save_name,
        "model_label": "transformer",
        "model_path": str(output_dir),
        "num_labels": num_labels,
    }
    with open(output_dir / "metadata.json", "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2)

    LOGGER.info("Transformer training finished and saved to %s", output_dir)
    return metadata

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    result = run_training()
    print(json.dumps(result, indent=2))
