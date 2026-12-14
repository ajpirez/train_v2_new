"""Detector TF-IDF + regresión logística."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.pipeline import Pipeline


def build_detector(
    max_features: int = 20_000,
    ngram_range: tuple[int, int] = (1, 2),
    min_df: int = 2,
    C: float = 1.0,
    random_state: int = 42,
) -> Pipeline:
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=ngram_range,
                    max_features=max_features,
                    min_df=min_df,
                    lowercase=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    C=C,
                    max_iter=2000,
                    solver="liblinear",
                    random_state=random_state,
                ),
            ),
        ]
    )


@dataclass
class EvalResult:
    f1: float
    precision: float
    recall: float
    n: int


def positive_scores(model: Pipeline, texts: np.ndarray, positive_label: int = 1) -> np.ndarray:
    """Probabilidad de la clase IA. La columna sale de classes_, no del orden fijo."""
    classes = list(model.classes_)
    if positive_label not in classes:
        raise ValueError(f"El modelo no tiene la clase {positive_label}.")
    column = classes.index(positive_label)
    return np.asarray(model.predict_proba(texts)[:, column], dtype=float)


def operating_point(
    model: Pipeline,
    texts: np.ndarray,
    labels: np.ndarray,
    positive_label: int = 1,
) -> Dict[str, object]:
    """AUC y errores del corte 0,5. No es un contraste nuevo."""
    scores = positive_scores(model, texts, positive_label=positive_label)
    preds = model.predict(texts)
    tn, fp, fn, tp = confusion_matrix(
        labels, preds, labels=[0, positive_label]
    ).ravel()
    fpr, tpr, _thresholds = roc_curve(labels, scores, pos_label=positive_label)
    return {
        "auc": float(roc_auc_score(labels, scores)),
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "fpr": np.asarray(fpr, dtype=float),
        "tpr": np.asarray(tpr, dtype=float),
    }


def evaluate_detector(
    model: Pipeline,
    texts: np.ndarray,
    labels: np.ndarray,
    positive_label: int = 1,
) -> EvalResult:
    preds = model.predict(texts)
    return EvalResult(
        f1=float(f1_score(labels, preds, pos_label=positive_label, zero_division=0)),
        precision=float(
            precision_score(labels, preds, pos_label=positive_label, zero_division=0)
        ),
        recall=float(
            recall_score(labels, preds, pos_label=positive_label, zero_division=0)
        ),
        n=int(len(labels)),
    )


def run_holdout(
    train_texts: np.ndarray,
    train_labels: np.ndarray,
    human_texts: np.ndarray,
    human_labels: np.ndarray,
    ai_tests: Dict[str, tuple],
    held_out_family: str,
    random_state: int = 0,
) -> Dict[str, object]:
    """
    Entrena una vez y mide cada familia por separado.

    Cada test junta los mismos humanos de prueba con los 200 textos de una
    familia. F1 visto es el promedio de las familias que sí entraron al
    entrenamiento. F1 no visto es la familia dejada afuera.
    """
    if held_out_family not in ai_tests:
        raise ValueError(f"No hay test para la familia {held_out_family}.")

    model = build_detector(random_state=random_state)
    model.fit(train_texts, train_labels)

    per_family: Dict[str, EvalResult] = {}
    for family, (texts, labels) in ai_tests.items():
        combo_x = np.concatenate([human_texts, texts])
        combo_y = np.concatenate([human_labels, labels])
        per_family[family] = evaluate_detector(model, combo_x, combo_y)

    seen = [per_family[name] for name in ai_tests if name != held_out_family]
    unseen = per_family[held_out_family]
    if len(seen) != 4:
        raise ValueError("Se esperaban 4 familias vistas.")

    f1_seen = float(np.mean([item.f1 for item in seen]))
    precision_seen = float(np.mean([item.precision for item in seen]))
    recall_seen = float(np.mean([item.recall for item in seen]))
    unseen_texts, unseen_labels = ai_tests[held_out_family]
    combo_x = np.concatenate([human_texts, unseen_texts])
    combo_y = np.concatenate([human_labels, unseen_labels])
    roc = operating_point(model, combo_x, combo_y)
    return {
        "f1_seen": f1_seen,
        "precision_seen": precision_seen,
        "recall_seen": recall_seen,
        "f1_unseen": unseen.f1,
        "precision_unseen": unseen.precision,
        "recall_unseen": unseen.recall,
        "n_test": int(unseen.n),
        "drop": f1_seen - unseen.f1,
        "per_family_f1": {name: item.f1 for name, item in per_family.items()},
        "auc_unseen": roc["auc"],
        "tp_unseen": roc["tp"],
        "fp_unseen": roc["fp"],
        "tn_unseen": roc["tn"],
        "fn_unseen": roc["fn"],
        "roc_fpr": roc["fpr"],
        "roc_tpr": roc["tpr"],
    }


def run_poc(
    train_texts: np.ndarray,
    train_labels: np.ndarray,
    seen_texts: np.ndarray,
    seen_labels: np.ndarray,
    unseen_texts: np.ndarray,
    unseen_labels: np.ndarray,
    random_state: int = 42,
) -> Dict[str, float]:
    model = build_detector(random_state=random_state)
    model.fit(train_texts, train_labels)
    seen = evaluate_detector(model, seen_texts, seen_labels)
    unseen = evaluate_detector(model, unseen_texts, unseen_labels)
    return {
        "f1_seen": seen.f1,
        "precision_seen": seen.precision,
        "recall_seen": seen.recall,
        "n_seen": float(seen.n),
        "f1_unseen": unseen.f1,
        "precision_unseen": unseen.precision,
        "recall_unseen": unseen.recall,
        "n_unseen": float(unseen.n),
        "drop": seen.f1 - unseen.f1,
    }
