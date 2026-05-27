"""Dataset preparation for multilingual hate speech training and evaluation."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from datasets import (
        ClassLabel,
        Dataset,
        DatasetDict,
        Value,
        concatenate_datasets,
        load_dataset,
    )
    DATASETS_AVAILABLE = True
except ImportError:  # pragma: no cover
    ClassLabel = None
    Dataset = None
    DatasetDict = None
    Value = None
    concatenate_datasets = None
    load_dataset = None
    DATASETS_AVAILABLE = False

from dataset.dataset_loader import DATASET_PATH, load_dataset as load_local_dataset
from utils.preprocess import preprocess_text

LOGGER = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "dataset"
LOCAL_DATA_PATH = Path(DATASET_PATH)

LABEL_MAP = {
    0: "Hate Speech",
    1: "Offensive Language",
    2: "Normal Speech",
}

MULTILINGUAL_BOOTSTRAP = [
    {"text": "तुम बहुत बेवकूफ ho aur chup raho", "label": 1},
    {"text": "ये लोग हमारे देश को नुकसान पहुंचा रहे हैं", "label": 0},
    {"text": "నువ్వు చాలా తెలివివంతుడివి", "label": 2},
    {"text": "అతను చాలా చెడుగా మాట్లాడుతున్నాడు", "label": 1},
    {"text": "அவர்கள் நாட்டை அழிக்க வேண்டும் என்று கூறினார்கள்", "label": 0},
    {"text": "நீங்கள் நல்ல நண்பர்", "label": 2},
    {"text": "tum bahut bekar ho aur chup raho", "label": 1},
    {"text": "nuvvu tastamtundi ledu", "label": 1},
    {"text": "enna alavukku idhu?", "label": 1},
    {"text": "I hate this group of people, they must go", "label": 0},
    {"text": "I love my family and friends", "label": 2},
    {"text": "This person is a useless waste of time", "label": 1},
]


def _standardize_dataset(dataset: Dataset) -> Dataset:
    """
    Standardize dataset schema.
    """

    # Keep only required columns
    dataset = dataset.remove_columns(
        [col for col in dataset.column_names if col not in {"text", "label"}]
    )

    # Convert schema
    dataset = dataset.cast_column("text", Value("string"))
    dataset = dataset.cast_column("label", Value("int64"))

    return dataset


def _pandas_to_dataset(df: pd.DataFrame) -> Dataset:
    if not DATASETS_AVAILABLE:
        raise RuntimeError("The datasets package is required to build Hugging Face Dataset objects.")

    df = df.copy()
    if "tweet" in df.columns and "text" not in df.columns:
        df = df.rename(columns={"tweet": "text"})
    if "class" in df.columns and "label" not in df.columns:
        df["label"] = df["class"]
    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError("Dataset DataFrame must contain text and label columns.")

    # Normalize text or categorical labels to numeric classes if needed.
    if not pd.api.types.is_integer_dtype(df["label"]):
        label_map = {
            "hate speech": 0,
            "offensive language": 1,
            "normal speech": 2,
            "neither": 2,
            "hate_speech": 0,
            "offensive_language": 1,
            "normal_speech": 2,
            "Hate Speech": 0,
            "Offensive Language": 1,
            "Normal Speech": 2,
        }
        df["label"] = df["label"].astype(str).str.strip().str.lower().map(label_map)

    df["text"] = df["text"].astype(str)
    df["label"] = pd.to_numeric(df["label"], errors="coerce").astype("Int64")
    df = df[df["label"].isin([0, 1, 2])].reset_index(drop=True)
    df["label"] = df["label"].astype(int)
    return _standardize_dataset(Dataset.from_pandas(df[["text", "label"]], preserve_index=False))


def _load_hf_davidson() -> Dataset:
    """
    Load Hugging Face Davidson dataset.
    """

    if not DATASETS_AVAILABLE:
        LOGGER.warning("datasets package is not installed. Using local fallback dataset.")
        fallback = _load_local_csv() or _load_fallback_dataset()
        if fallback is None:
            raise RuntimeError("Unable to load any training dataset because datasets is unavailable.")
        return fallback

    LOGGER.info("Loading Hugging Face hate_speech_offensive dataset")
    try:
        raw = load_dataset("hate_speech_offensive", split="train")
    except Exception as exc:
        LOGGER.warning("Hugging Face dataset load failed: %s", exc)
        fallback = _load_local_csv() or _load_fallback_dataset()
        if fallback is None:
            raise RuntimeError("Unable to load any training dataset.") from exc
        return fallback

    # Rename columns
    raw = raw.rename_column("tweet", "text")
    raw = raw.rename_column("class", "label")

    # Remove unwanted columns
    raw = raw.remove_columns(
        [col for col in raw.column_names if col not in {"text", "label"}]
    )

    # Keep valid labels
    raw = raw.filter(lambda example: example["label"] in [0, 1, 2])

    # Standardize schema
    raw = _standardize_dataset(raw)

    return raw


def _load_fallback_dataset() -> Dataset | None:
    LOGGER.info("Loading fallback local or generated dataset")
    try:
        df = load_local_dataset()
    except Exception as exc:
        LOGGER.warning("Fallback local dataset loader failed: %s", exc)
        return None

    if df is None or df.empty:
        LOGGER.warning("Fallback dataset is empty.")
        return None

    if "tweet" in df.columns and "text" not in df.columns:
        df = df.rename(columns={"tweet": "text"})
    if "class" in df.columns and "label" not in df.columns:
        df["label"] = df["class"]

    if "text" not in df.columns or "label" not in df.columns:
        LOGGER.warning("Fallback dataset is missing expected columns.")
        return None

    return _pandas_to_dataset(df)


def _load_local_csv() -> Dataset | None:
    """
    Load local CSV dataset if available.
    """

    if not LOCAL_DATA_PATH.exists():
        LOGGER.warning("Local dataset not found.")
        return None

    LOGGER.info("Loading local dataset")

    df = pd.read_csv(LOCAL_DATA_PATH)

    try:
        if "tweet" in df.columns and "class" in df.columns:
            df = df.rename(columns={"tweet": "text", "class": "label"})
        return _pandas_to_dataset(df)
    except Exception as exc:
        LOGGER.warning("Local dataset conversion failed: %s", exc)
        return None


def _load_multilingual_bootstrap() -> Dataset:
    """
    Create multilingual bootstrap dataset.
    """

    LOGGER.info("Loading multilingual bootstrap dataset")

    df = pd.DataFrame(MULTILINGUAL_BOOTSTRAP)

    df["text"] = df["text"].astype(str)
    df["label"] = df["label"].astype(int)

    df = df.reset_index(drop=True)

    dataset = Dataset.from_pandas(df)

    dataset = _standardize_dataset(dataset)

    return dataset


def prepare_training_dataset(
    sample_size: int | None = None,
) -> DatasetDict:
    """
    Prepare multilingual dataset for transformer training.
    """

    if not DATASETS_AVAILABLE:
        raise RuntimeError(
            "The datasets package is required for transformer dataset preparation. "
            "Install dependencies with: pip install -r requirements.txt"
        )

    LOGGER.info("Preparing multilingual training dataset")

    english = _load_hf_davidson()
    multilingual = _load_multilingual_bootstrap()
    local = _load_local_csv()

    datasets = [english, multilingual]

    if local is not None:
        datasets.append(local)

    LOGGER.info("Combining datasets")

    combined = concatenate_datasets(datasets)

    LOGGER.info("Combined dataset size: %s", len(combined))

    # Shuffle dataset
    combined = combined.shuffle(seed=42)

    # Optional sampling
    if sample_size is not None and sample_size < len(combined):
        combined = combined.select(range(sample_size))

    LOGGER.info("Preprocessing text")

    combined = combined.map(
        lambda example: {
            "text": preprocess_text(example["text"])
            if example["text"]
            else ""
        }
    )

    # Remove empty rows
    combined = combined.filter(
        lambda example: bool(example["text"].strip())
    )

    LOGGER.info("Encoding labels for stratification")

    # Convert labels to ClassLabel for stratified split
    combined = combined.cast_column(
        "label",
        ClassLabel(
            names=[
                "hate_speech",
                "offensive_language",
                "normal_speech",
            ]
        ),
    )

    LOGGER.info("Splitting dataset")

    # Train/Test split
    splits = combined.train_test_split(
        test_size=0.2,
        stratify_by_column="label",
        seed=42,
    )

    # Train/Validation split
    validation = splits["train"].train_test_split(
        test_size=0.125,
        stratify_by_column="label",
        seed=42,
    )

    dataset_dict = DatasetDict(
        {
            "train": validation["train"],
            "validation": validation["test"],
            "test": splits["test"],
        }
    )

    LOGGER.info("Dataset preparation complete")

    return dataset_dict


def audit_dataset(dataset: DatasetDict) -> dict[str, Any]:
    """
    Generate dataset audit statistics.
    """

    result = {
        "train_size": len(dataset["train"]),
        "validation_size": len(dataset["validation"]),
        "test_size": len(dataset["test"]),
        "class_distribution": {
            "Hate Speech": int(
                dataset["train"]
                .filter(lambda example: example["label"] == 0)
                .num_rows
            ),
            "Offensive Language": int(
                dataset["train"]
                .filter(lambda example: example["label"] == 1)
                .num_rows
            ),
            "Normal Speech": int(
                dataset["train"]
                .filter(lambda example: example["label"] == 2)
                .num_rows
            ),
        },
        "bootstrap_examples": len(MULTILINGUAL_BOOTSTRAP),
    }

    return result
