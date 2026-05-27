"""Dependency-light smoke tests for local validation."""

from __future__ import annotations

from language import detect_language
from predict import predict
from preprocess import preprocess_text


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    check(preprocess_text("మంచి కుటుంబం") != "", "Telugu text was removed by preprocessing")
    check(preprocess_text("நல்ல குடும்பம்") != "", "Tamil text was removed by preprocessing")
    check(preprocess_text("अच्छा परिवार") != "", "Hindi text was removed by preprocessing")
    check(detect_language("మంచి కుటుంబం").code == "te", "Telugu detection failed")
    check(detect_language("நல்ல குடும்பம்").code == "ta", "Tamil detection failed")
    check(detect_language("अच्छा परिवार").code == "hi", "Hindi detection failed")

    samples = [
        "I respect people from every community.",
        "तुम बहुत बेवकूफ हो और चुप रहो",
        "నాకు నా కుటుంబంతో సమయం గడపడం చాలా ఇష్టం",
        "அந்த மக்கள் பூச்சிகள் அவர்களை நாட்டிலிருந்து அகற்ற வேண்டும்",
        "tum bahut bekar ho aur chup raho",
    ]
    for sample in samples:
        result = predict(sample)
        check(result["inference_source"] == "local_model_predict_proba", "Prediction did not use local model inference")
        check(set(result["probabilities"]) == {"Hate Speech", "Offensive Language", "Normal Speech"}, "Bad probability labels")
        check(abs(sum(result["probabilities"].values()) - 1.0) < 0.02, "Probabilities do not sum to 1")
        check("language" in result and "uncertainty" in result, "Missing dynamic metadata")

    print("All dynamic smoke tests passed.")


if __name__ == "__main__":
    main()
