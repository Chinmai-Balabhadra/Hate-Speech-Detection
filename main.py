"""Run the full training and smoke-test pipeline."""

from __future__ import annotations

import json
from pathlib import Path

import train_model
from predict import predict

BASE_DIR = Path(__file__).resolve().parent


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:
    banner("Hate Speech Detection - Full Pipeline")
    model_path = BASE_DIR / "models" / "best_model.pkl"
    vectorizer_path = BASE_DIR / "models" / "tfidf_vectorizer.pkl"
    if not model_path.exists() or not vectorizer_path.exists():
        train_model.main()
    else:
        print("Found existing classical model artifacts. Skipping training.")

    banner("Smoke-Test Predictions")
    samples = [
        "I love spending time with my family and friends.",
        "You are such a complete idiot and nobody likes you.",
        "All immigrants should be deported immediately, they are vermin.",
    ]
    for sample in samples:
        result = predict(sample)
        print(f"{sample}\n  -> {result['label']} ({result['confidence'] * 100:.1f}%)")

    results_path = BASE_DIR / "models" / "results.json"
    if results_path.exists():
        with open(results_path, encoding="utf-8") as f:
            results = json.load(f)
        banner("Model Comparison")
        for name, metrics in results["models"].items():
            print(
                f"{name:38s} "
                f"accuracy={metrics['accuracy']:.4f} "
                f"balanced={metrics['balanced_accuracy']:.4f} "
                f"macro_f1={metrics['f1_macro']:.4f}"
            )
        print(f"\nSelected model: {results['best_model']}")

    print("\nRun locally:")
    print("  FastAPI:   uvicorn app.api:app --host 0.0.0.0 --port 8000")
    print("  Flask:     python app/flask_app.py")
    print("  Streamlit: streamlit run app/streamlit_app.py")


if __name__ == "__main__":
    main()
