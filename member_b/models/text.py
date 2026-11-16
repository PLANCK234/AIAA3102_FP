"""TF-IDF and a linear SVM for short and long text classification."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.svm import LinearSVC

ALGORITHMS = ("tfidf_svm", "tfidf_word_char_svm", "tfidf_word_char_binary_svm")


def _vectorizer(defaults, overrides):
    options = {**defaults, **overrides}
    options["ngram_range"] = tuple(options["ngram_range"])
    return TfidfVectorizer(**options)


def build_model(algorithm, seed, params):
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown text algorithm {algorithm!r}. Expected {ALGORITHMS}.")
    options = dict(params)
    tfidf = options.pop("tfidf", {})
    binary_counts = algorithm == "tfidf_word_char_binary_svm"
    # Character n-grams work for whitespace-delimited text and text such as Chinese.
    vectorizer = _vectorizer({
        "analyzer": "char", "ngram_range": (2, 5) if binary_counts else (1, 4),
        "max_features": 50_000, "binary": binary_counts,
    }, tfidf)
    if algorithm != "tfidf_svm":
        words = _vectorizer({
            "ngram_range": (1, 2), "max_features": 30_000, "token_pattern": r"(?u)\w+|[^\w\s]",
            "binary": binary_counts,
        }, options.pop("word_tfidf", {}))
        vectorizer = FeatureUnion([("characters", vectorizer), ("words", words)])
    return make_pipeline(vectorizer, LinearSVC(**{**options, "random_state": seed}))
