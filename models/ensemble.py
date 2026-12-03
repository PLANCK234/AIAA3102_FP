"""Soft-voting ensemble: the average of the members' predicted probabilities."""

from __future__ import annotations

import numpy as np


class SoftVotingEnsemble:
    def __init__(self, members: list):
        if len(members) < 2:
            raise ValueError("An ensemble needs at least two members")
        self.members = members
        self.classes_ = np.asarray(members[0].classes_)
        for member in members[1:]:
            if not np.array_equal(np.asarray(member.classes_), self.classes_):
                raise ValueError("Ensemble members were trained on different classes")

    def predict_proba(self, features) -> np.ndarray:
        return np.mean([member.predict_proba(features) for member in self.members], axis=0)

    def predict(self, features):
        return self.classes_[self.predict_proba(features).argmax(axis=1)]


def average_probabilities(probability_arrays: list[np.ndarray]) -> np.ndarray:
    return np.mean(probability_arrays, axis=0)
