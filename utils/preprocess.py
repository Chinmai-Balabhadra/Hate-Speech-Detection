"""Unicode-safe multilingual text normalization and tokenization for transformer and classical pipelines."""

from __future__ import annotations

import html
import re
import unicodedata
from typing import Iterable

import pandas as pd

URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"<[^>]+>")
MENTION_RE = re.compile(r"@\w+")
HASHTAG_RE = re.compile(r"#([\w\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F]+)")
EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U0001F900-\U0001F9FF\U00002600-\U000026FF]",
    flags=re.UNICODE,
)
WHITESPACE_RE = re.compile(r"\s+")
REPEAT_CHARS_RE = re.compile(r"(.)\1{2,}")
TOKEN_RE = re.compile(
    r"[\w\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F]+(?:['’\-][\w\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F]+)?",
    re.UNICODE,
)

STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
    "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
    "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have",
    "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", "here's",
    "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll",
    "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself",
    "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not",
    "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll",
    "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's",
    "the", "their", "theirs", "them", "themselves", "then", "there", "there's",
    "these", "they", "they'd", "they'll", "they're", "they've", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we",
    "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when",
    "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why",
    "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're",
    "you've", "your", "yours", "yourself", "yourselves",
}

SLANG_EXPANSIONS = {
    "u": "you",
    "ur": "your",
    "r": "are",
    "ya": "you",
    "yea": "yes",
    "yup": "yes",
    "k": "okay",
    "ok": "okay",
    "tho": "though",
    "wanna": "want to",
    "gonna": "going to",
    "bc": "because",
    "cuz": "because",
    "luv": "love",
    "yaar": "friend",
    "pagal": "crazy",
    "behen": "sister",
    "bhai": "brother",
    "chup": "shut up",
    "bekar": "bad",
}

CONTRACTIONS = {
    "ain't": "am not",
    "aren't": "are not",
    "can't": "can not",
    "couldn't": "could not",
    "didn't": "did not",
    "doesn't": "does not",
    "don't": "do not",
    "hadn't": "had not",
    "hasn't": "has not",
    "haven't": "have not",
    "he's": "he is",
    "i'm": "i am",
    "isn't": "is not",
    "it's": "it is",
    "let's": "let us",
    "shouldn't": "should not",
    "wasn't": "was not",
    "weren't": "were not",
    "won't": "will not",
    "wouldn't": "would not",
    "you're": "you are",
}

TRANSLITERATED_HINTS = {
    "hi": {
        "hai", "hain", "nahi", "tum", "aap", "kya", "kaise", "chup", "pagal", "ganda",
        "desh", "bhai", "behen", "achha", "bura", "gaali",
    },
    "te": {
        "nuvvu", "meeru", "ledu", "enti", "ra", "rey", "cheppandi", "chalu", "vaddu",
        "manchi", "chala", "pichi", "pedda", "kadu",
    },
    "ta": {
        "nee", "neenga", "illa", "enna", "dei", "poda", "loosu", "mokka", "romba",
        "nalla", "venam", "paathu", "kanna", "thaan",
    },
}


def _expand_contractions(text: str) -> str:
    for short, expanded in CONTRACTIONS.items():
        text = re.sub(rf"\b{re.escape(short)}\b", expanded, text)
    return text


def _normalize_slang(tokens: list[str]) -> list[str]:
    return [SLANG_EXPANSIONS.get(token, token) for token in tokens]


def _replace_emoji(text: str) -> str:
    return EMOJI_RE.sub(" emoji ", text)


def _remove_markup(text: str) -> str:
    text = URL_RE.sub(" url ", text)
    text = HTML_TAG_RE.sub(" ", text)
    text = MENTION_RE.sub(" usermention ", text)
    text = HASHTAG_RE.sub(r" \1 ", text)
    return text


def _normalize_repetition(text: str) -> str:
    return REPEAT_CHARS_RE.sub(r"\1\1", text)


def _strip_non_text(text: str) -> str:
    return re.sub(
        r"[^\w\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\s'-]",
        " ",
        text,
        flags=re.UNICODE,
    )


def normalize_text(text: object) -> str:
    if text is None:
        return ""
    value = html.unescape(str(text))
    value = unicodedata.normalize("NFKC", value)
    value = value.replace("\n", " ").replace("\r", " ")
    value = value.lower()
    value = _remove_markup(value)
    value = _expand_contractions(value)
    value = _replace_emoji(value)
    value = value.replace("&", " and ")
    value = _normalize_repetition(value)
    value = _strip_non_text(value)
    value = WHITESPACE_RE.sub(" ", value).strip()
    return value


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text)


def preprocess_text(text: object) -> str:
    normalized = normalize_text(text)
    tokens = tokenize(normalized)
    tokens = _normalize_slang(tokens)
    cleaned_tokens: list[str] = []
    for token in tokens:
        if token in STOPWORDS and len(token) > 1:
            continue
        cleaned_tokens.append(token)
    return " ".join(cleaned_tokens).strip()


def preprocess_series(values: Iterable[object]) -> pd.Series:
    return pd.Series([preprocess_text(value) for value in values])
