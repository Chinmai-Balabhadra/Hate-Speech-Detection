from language import detect_language
from predict import predict
from preprocess import preprocess_text


def test_preprocessing_preserves_indic_scripts():
    assert preprocess_text("నాకు నా కుటుంబంతో సమయం") != ""
    assert preprocess_text("எனக்கு என் குடும்பத்துடன் நேரம்") != ""
    assert preprocess_text("मुझे परिवार पसंद है") != ""


def test_language_detection_scripts():
    assert detect_language("मुझे परिवार पसंद है").code == "hi"
    assert detect_language("నాకు కుటుంబం ఇష్టం").code == "te"
    assert detect_language("எனக்கு குடும்பம் பிடிக்கும்").code == "ta"


def test_prediction_is_dynamic_model_output():
    result = predict("I respect people from every community.")
    assert result["inference_source"] == "local_model_predict_proba"
    assert set(result["probabilities"]) == {"Hate Speech", "Offensive Language", "Normal Speech"}
    assert abs(sum(result["probabilities"].values()) - 1.0) < 0.02


def test_multilingual_prediction_shape():
    result = predict("నాకు నా కుటుంబంతో సమయం గడపడం చాలా ఇష్టం")
    assert result["language"]["code"] in {"te", "mixed"}
    assert "uncertainty" in result
