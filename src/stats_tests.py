"""Tests estadísticos (Entrega 3). En la PoC solo se deja el contraste preparado."""

from __future__ import annotations

from typing import Dict

import numpy as np
from scipy.stats import wilcoxon


def wilcoxon_one_sided_drop(drops: np.ndarray, alpha: float = 0.05) -> Dict[str, float]:
    """
    Contrasta si la caída media (F1_seen - F1_unseen) es > 0.

    H0: la mediana de las caídas es 0.
    H1: la mediana de las caídas es > 0.
    """
    arr = np.asarray(drops, dtype=float)
    if arr.size < 2:
        raise ValueError("Se necesitan al menos 2 caídas para Wilcoxon.")

    # zero_method='wilcox' ignora ceros; alternative='greater' es una cola.
    stat, p_two = wilcoxon(arr, zero_method="wilcox", alternative="greater")
    return {
        "statistic": float(stat),
        "p_value": float(p_two),
        "alpha": float(alpha),
        "reject_h0": float(p_two < alpha),
        "median_drop": float(np.median(arr)),
        "mean_drop": float(np.mean(arr)),
        "n": float(arr.size),
    }
