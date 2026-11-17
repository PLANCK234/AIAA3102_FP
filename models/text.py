"""Lexical (TF-IDF) text classifiers. Inputs are DataFrames of text columns."""

from __future__ import annotations

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.svm import LinearSVC


def _vectorizer(analyzer: str, max_ngram: int, min_df: int, max_features: int | None):
    """word: 1..max_ngram word n-grams; char_wb: character n-grams inside word boundaries."""
    word = TfidfVectorizer(analyzer="word", ngram_range=(1, max_ngram), min_df=min_df,
                           max_features=max_features, sublinear_tf=True, token_pattern=r"(?u)\b\w+\b|[^\w\s]")
    char = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, max(max_ngram, 3) + 2), min_df=min_df,
                           max_features=max_features, sublinear_tf=True)
    if analyzer == "word":
        return word
    if analyzer == "char_wb":
        return char
    return FeatureUnion([("words", word), ("characters", char)])


def _per_column_vectorizers(columns: list[str], params: dict) -> ColumnTransformer:
    per_column_features = max(1000, params["max_features"] // max(1, len(columns)))
    return ColumnTransformer([
        (f"text_{i}", _vectorizer(params["analyzer"], params["max_ngram"], params["min_df"], per_column_features),
         column)  # a scalar column name passes a 1-D series of strings
        for i, column in enumerate(columns)
    ])


def _clean(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.fillna("").astype(str)


def build_tfidf_model(algorithm: str, params: dict, seed: int, columns: list[str]):
    class_weight = None if params["class_weight"] == "none" else params["class_weight"]
    if algorithm == "tfidf_logistic_regression":
        model = LogisticRegression(C=params["C"], class_weight=class_weight, max_iter=5000, random_state=seed)
    elif algorithm == "tfidf_linear_svm":
        model = CalibratedClassifierCV(LinearSVC(C=params["C"], class_weight=class_weight, random_state=seed), cv=3)
    else:
        raise ValueError(f"Unknown TF-IDF algorithm {algorithm!r}")
    return Pipeline([("fill_missing", FunctionTransformer(_clean)),
                     ("vectorize", _per_column_vectorizers(columns, params)),
                     ("model", model)])


class PairDifferenceClassifier(BaseEstimator, ClassifierMixin):
    """Binary comparison of two texts with an antisymmetric linear model.

    Both texts share one vocabulary. The feature vector is vec(first) - vec(second);
    the model has no intercept and is trained on both orders (labels flipped),
    so swapping the two inputs exactly flips the predicted probability.
    """

    def __init__(self, analyzer="word", max_ngram=2, min_df=2, C=0.5, random_state=42):
        self.analyzer = analyzer
        self.max_ngram = max_ngram
        self.min_df = min_df
        self.C = C
        self.random_state = random_state

    def _difference(self, X):
        X = _clean(pd.DataFrame(X))
        first, second = X.iloc[:, 0], X.iloc[:, 1]
        return self.vectorizer_.transform(first) - self.vectorizer_.transform(second)

    def fit(self, X, y):
        X = _clean(pd.DataFrame(X))
        if X.shape[1] != 2:
            raise ValueError("tfidf_pair_difference needs exactly two text columns")
        self.classes_ = np.unique(y)
        if len(self.classes_) != 2:
            raise ValueError("tfidf_pair_difference supports binary tasks only")
        self.vectorizer_ = _vectorizer(self.analyzer, self.max_ngram, self.min_df, None)
        self.vectorizer_.fit(pd.concat([X.iloc[:, 0], X.iloc[:, 1]]))
        difference = self._difference(X)
        target = (np.asarray(y) == self.classes_[1]).astype(int)
        self.model_ = LogisticRegression(C=self.C, fit_intercept=False, max_iter=5000,
                                         random_state=self.random_state)
        self.model_.fit(sp.vstack([difference, -difference]), np.r_[target, 1 - target])
        return self

    def predict_proba(self, X):
        return self.model_.predict_proba(self._difference(X))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]


def build_pair_difference_model(params: dict, seed: int) -> PairDifferenceClassifier:
    return PairDifferenceClassifier(params["analyzer"], params["max_ngram"], params["min_df"], params["C"], seed)
