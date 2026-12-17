"""Contrastes del experimento confirmatorio.

La unidad del test es la semilla: una caída por semilla, el promedio de las
cinco familias. Las filas sueltas no entran al Wilcoxon.
"""

from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd
from scipy.stats import shapiro, ttest_1samp, wilcoxon


def wilcoxon_one_sided_drop(drops: np.ndarray, alpha: float = 0.05) -> Dict[str, float]:
    """
    Contrasta si la mediana de la caída (F1 visto − F1 no visto) es > 0.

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


def seed_level_drops(runs: pd.DataFrame) -> np.ndarray:
    """Una caída por semilla: promedio de las cinco familias de esa semilla."""
    if "seed" not in runs.columns or "drop" not in runs.columns:
        raise ValueError("runs necesita las columnas seed y drop.")
    grouped = runs.groupby("seed", sort=True)["drop"].mean()
    return grouped.to_numpy(dtype=float)


def bootstrap_median_ci(
    drops: np.ndarray,
    n_boot: int = 10_000,
    alpha: float = 0.05,
    seed: int = 42,
) -> Dict[str, float]:
    """Intervalo percentil de la mediana. No reemplaza al Wilcoxon."""
    arr = np.asarray(drops, dtype=float)
    if arr.size < 2:
        raise ValueError("Se necesitan al menos 2 caídas para el intervalo.")
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, arr.size, size=(n_boot, arr.size))
    medians = np.median(arr[draws], axis=1)
    low, high = np.quantile(medians, [alpha / 2.0, 1.0 - alpha / 2.0])
    return {
        "ci_low": float(low),
        "ci_high": float(high),
        "n_boot": float(n_boot),
    }


def sensitivity_t_test(drops: np.ndarray, alpha: float = 0.05) -> Dict[str, float]:
    """
    t de una muestra solo si las caídas por semilla no rechazan simetría.

    Shapiro es un filtro, no el resultado. Si no se ve simetría, t_reported
    queda en 0 y el contraste que vale es Wilcoxon.
    """
    arr = np.asarray(drops, dtype=float)
    if arr.size < 3:
        raise ValueError("Shapiro necesita al menos 3 caídas.")
    shapiro_w, shapiro_p = shapiro(arr)
    symmetric = bool(shapiro_p >= alpha)
    t_result = ttest_1samp(arr, popmean=0.0, alternative="greater")
    return {
        "shapiro_w": float(shapiro_w),
        "shapiro_p": float(shapiro_p),
        "t_statistic": float(t_result.statistic),
        "t_p_value": float(t_result.pvalue) if symmetric else float("nan"),
        "t_reported": float(symmetric),
    }


def family_summary(runs: pd.DataFrame) -> pd.DataFrame:
    """Caída por familia dejada afuera. Es descripción, no un segundo test."""
    rows = []
    for family, group in runs.groupby("held_out_family", sort=True):
        rows.append(
            {
                "held_out_family": family,
                "n": int(len(group)),
                "median_drop": float(group["drop"].median()),
                "mean_drop": float(group["drop"].mean()),
                "mean_f1_seen": float(group["f1_seen"].mean()),
                "mean_f1_unseen": float(group["f1_unseen"].mean()),
                "n_positive": int((group["drop"] > 0).sum()),
                "role": "exploratorio",
            }
        )
    return pd.DataFrame(rows)
