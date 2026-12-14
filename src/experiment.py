"""50 entrenamientos: 5 familias afuera × 10 semillas de partición."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

import numpy as np
import pandas as pd

from data_loader import (
    FAMILY_SOURCES,
    build_fixed_sample,
    load_raw_dataframe,
    make_xy,
    split_holdout,
)
from models import run_holdout
from stats_tests import (
    bootstrap_median_ci,
    family_summary,
    seed_level_drops,
    sensitivity_t_test,
    wilcoxon_one_sided_drop,
)

SAMPLE_SEED = 42
SPLIT_SEEDS = tuple(range(10))
ROC_ORDER = ("Llama", "Claude", "Falcon", "Mistral", "GPT")
ROC_GRID = np.linspace(0.0, 1.0, 201)


def run_one(sample: pd.DataFrame, held_out_family: str, seed: int) -> tuple[dict, dict]:
    parts = split_holdout(sample, held_out_family=held_out_family, seed=seed)
    train_x, train_y = make_xy(parts["train"])
    human_x, human_y = make_xy(parts["human_test"])
    ai_tests = {
        family: make_xy(frame) for family, frame in parts["ai_test"].items()
    }

    train_texts = set(train_x.tolist())
    if train_texts & set(human_x.tolist()):
        raise RuntimeError("Un texto humano de prueba también está en el train.")
    for family, (texts, _labels) in ai_tests.items():
        if len(texts) != 200:
            raise RuntimeError(f"{family} no tiene 200 textos de prueba.")
        if train_texts & set(texts.tolist()):
            raise RuntimeError(f"Un texto de {family} está en train y en test.")
    if len(human_x) != 200:
        raise RuntimeError("El test humano no tiene 200 textos.")

    metrics = run_holdout(
        train_x,
        train_y,
        human_x,
        human_y,
        ai_tests,
        held_out_family,
        random_state=seed,
    )
    row = {
        "seed": int(seed),
        "held_out_family": held_out_family,
        "f1_seen": metrics["f1_seen"],
        "precision_seen": metrics["precision_seen"],
        "recall_seen": metrics["recall_seen"],
        "f1_unseen": metrics["f1_unseen"],
        "precision_unseen": metrics["precision_unseen"],
        "recall_unseen": metrics["recall_unseen"],
        "n_test": metrics["n_test"],
        "drop": metrics["drop"],
    }
    for family, f1 in metrics["per_family_f1"].items():
        row[f"f1_{family}"] = f1
    row["auc_unseen"] = metrics["auc_unseen"]
    row["tp_unseen"] = metrics["tp_unseen"]
    row["fp_unseen"] = metrics["fp_unseen"]
    row["tn_unseen"] = metrics["tn_unseen"]
    row["fn_unseen"] = metrics["fn_unseen"]
    if int(row["n_test"]) != 400:
        raise RuntimeError("Cada test debe tener 200 humanos + 200 textos de IA.")
    if int(row["tp_unseen"]) + int(row["fn_unseen"]) != 200:
        raise RuntimeError("Los textos de IA de la prueba no suman 200.")
    if int(row["fp_unseen"]) + int(row["tn_unseen"]) != 200:
        raise RuntimeError("Los humanos de la prueba no suman 200.")
    curve = {
        "seed": int(seed),
        "held_out_family": held_out_family,
        "auc": metrics["auc_unseen"],
        "fp": metrics["fp_unseen"],
        "fn": metrics["fn_unseen"],
        "tp": metrics["tp_unseen"],
        "tn": metrics["tn_unseen"],
        "fpr": metrics["roc_fpr"],
        "tpr": metrics["roc_tpr"],
    }
    return row, curve


def run_all(
    sample: pd.DataFrame,
    seeds: Iterable[int] = SPLIT_SEEDS,
) -> pd.DataFrame:
    rows = []
    curves = []
    families = list(FAMILY_SOURCES)
    for seed in seeds:
        for family in families:
            row, curve = run_one(sample, family, int(seed))
            rows.append(row)
            curves.append(curve)
            print(
                f"semilla {seed:>2}  afuera {family:<8}  "
                f"F1 visto {row['f1_seen']:.3f}  "
                f"F1 no visto {row['f1_unseen']:.3f}  "
                f"caida {row['drop']:.3f}  "
                f"AUC {row['auc_unseen']:.3f}",
                flush=True,
            )
    frame = pd.DataFrame(rows)
    frame.attrs["roc_curves"] = curves
    return frame


def build_inference(runs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    drops = seed_level_drops(runs)
    primary = wilcoxon_one_sided_drop(drops)
    primary.update(bootstrap_median_ci(drops))
    primary.update(sensitivity_t_test(drops))
    primary["n_seeds_positive"] = float((drops > 0).sum())
    primary["n_runs"] = float(len(runs))
    return pd.DataFrame([primary]), family_summary(runs)


def _interp_tpr(fpr: np.ndarray, tpr: np.ndarray, grid: np.ndarray) -> np.ndarray:
    fpr = np.asarray(fpr, dtype=float)
    tpr = np.asarray(tpr, dtype=float)
    order = np.argsort(fpr, kind="mergesort")
    fpr = fpr[order]
    tpr = tpr[order]
    uniq, inverse = np.unique(fpr, return_inverse=True)
    collapsed = np.zeros(uniq.size, dtype=float)
    for index, value in enumerate(tpr):
        slot = int(inverse[index])
        if value > collapsed[slot]:
            collapsed[slot] = value
    return np.interp(grid, uniq, collapsed)


def summarize_roc(curves: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Media de la curva por familia. Descripción: no entra al Wilcoxon."""
    grouped: dict[str, list[dict]] = {}
    for curve in curves:
        grouped.setdefault(curve["held_out_family"], []).append(curve)
    summary_rows = []
    mean_rows = []
    order = [name for name in ROC_ORDER if name in grouped] + [
        name for name in grouped if name not in ROC_ORDER
    ]
    for family in order:
        items = grouped[family]
        tprs = np.vstack([_interp_tpr(item["fpr"], item["tpr"], ROC_GRID) for item in items])
        mean_tpr = tprs.mean(axis=0)
        mean_tpr[0] = 0.0
        mean_tpr[-1] = 1.0
        summary_rows.append(
            {
                "held_out_family": family,
                "n": len(items),
                "mean_auc": float(np.mean([item["auc"] for item in items])),
                "mean_fp": float(np.mean([item["fp"] for item in items])),
                "mean_fn": float(np.mean([item["fn"] for item in items])),
                "mean_tp": float(np.mean([item["tp"] for item in items])),
                "mean_tn": float(np.mean([item["tn"] for item in items])),
            }
        )
        for fpr, tpr in zip(ROC_GRID, mean_tpr):
            mean_rows.append(
                {"held_out_family": family, "fpr": float(fpr), "tpr": float(tpr)}
            )
    return pd.DataFrame(summary_rows), pd.DataFrame(mean_rows)


def plot_roc(mean_curves: pd.DataFrame, summary: pd.DataFrame, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {
        "Llama": "#8C3E1E",
        "Claude": "#0C5E5A",
        "Falcon": "#3D7A74",
        "Mistral": "#5C6770",
        "GPT": "#142836",
    }
    auc_by_family = {
        row.held_out_family: row.mean_auc for row in summary.itertuples(index=False)
    }
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    for family in summary["held_out_family"]:
        part = mean_curves[mean_curves["held_out_family"] == family]
        auc = auc_by_family[family]
        label = f"{family}   {auc:.3f}".replace(".", ",")
        ax.plot(
            part["fpr"],
            part["tpr"],
            color=colors.get(family, "#142836"),
            linewidth=2.0,
            label=label,
        )
    ax.plot([0, 1], [0, 1], color="#B0B8B6", linewidth=1.0, linestyle="--")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Humanos marcados como IA", fontsize=12)
    ax.set_ylabel("Textos de IA marcados como IA", fontsize=12)
    ax.legend(title="Área bajo la curva", frameon=False, fontsize=11)
    ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_results(
    runs: pd.DataFrame,
    inference: pd.DataFrame,
    families: pd.DataFrame,
    out_dir: str | Path = "results",
) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs.to_csv(out / "runs_50.csv", index=False)
    inference.to_csv(out / "inference.csv", index=False)
    families.to_csv(out / "family_summary.csv", index=False)
    curves = runs.attrs.get("roc_curves")
    if curves:
        summary, mean_curves = summarize_roc(curves)
        summary.to_csv(out / "roc_summary.csv", index=False)
        mean_curves.to_csv(out / "roc_curve_mean.csv", index=False)
        plot_roc(mean_curves, summary, out / "figures" / "roc_familias.png")


def load_results(out_dir: str | Path = "results") -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    out = Path(out_dir)
    return (
        pd.read_csv(out / "runs_50.csv"),
        pd.read_csv(out / "inference.csv"),
        pd.read_csv(out / "family_summary.csv"),
    )


def conclusion_lines(inference: pd.DataFrame, families: pd.DataFrame) -> list[str]:
    """Frases cortas para la notebook. Los números salen del CSV, no de memoria."""
    row = inference.iloc[0]
    n = int(row["n"])
    p_value = float(row["p_value"])
    median = float(row["median_drop"])
    low = float(row["ci_low"])
    high = float(row["ci_high"])
    n_pos = int(row["n_seeds_positive"])
    if float(row["reject_h0"]) == 1.0:
        head = (
            f"Se rechaza H0 (p = {p_value:.5f}). "
            f"En las {n} semillas la caída mediana es {median:.3f} "
            f"(intervalo {low:.3f} a {high:.3f}). "
            f"{n_pos} de {n} semillas quedan con caída positiva."
        )
    else:
        head = (
            f"No se rechaza H0 (p = {p_value:.5f}). "
            f"La caída mediana es {median:.3f} "
            f"(intervalo {low:.3f} a {high:.3f})."
        )

    ordered = families.sort_values("median_drop", ascending=False)
    bits = [
        (
            f"{fam['held_out_family']}: caída mediana {fam['median_drop']:.3f}, "
            f"F1 no visto {fam['mean_f1_unseen']:.3f}"
        )
        for _, fam in ordered.iterrows()
    ]
    if float(row["t_reported"]) == 1.0:
        t_p = float(row["t_p_value"])
        t_text = "p < 0,001" if t_p < 0.001 else f"p = {t_p:.3f}".replace(".", ",")
        check = (
            f"Chequeo: Shapiro p = {float(row['shapiro_p']):.3f}, "
            f"así que también miro la t ({t_text}). "
            "El test que decide sigue siendo Wilcoxon."
        )
    else:
        check = (
            f"Chequeo: Shapiro p = {float(row['shapiro_p']):.3f}. "
            "No uso la t. El test que decide es Wilcoxon."
        )
    scope = (
        "El promedio baja, pero no baja igual en todas las familias. "
        "Esto vale para TF-IDF + regresión logística en estos ensayos en inglés. "
        "No dice que cualquier detector falle, ni con cualquier texto."
    )
    return [head, "Por familia (exploratorio): " + "; ".join(bits) + ".", check, scope]


def results_ready(out_dir: str | Path = "results") -> bool:
    out = Path(out_dir)
    needed = (
        "runs_50.csv",
        "inference.csv",
        "family_summary.csv",
        "roc_summary.csv",
    )
    return all((out / name).exists() for name in needed)


def run_confirmatory(
    csv_path: Optional[str] = None,
    drive_file_id: Optional[str] = None,
    out_dir: str | Path = "results",
    sample_seed: int = SAMPLE_SEED,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    raw = load_raw_dataframe(csv_path=csv_path, drive_file_id=drive_file_id)
    sample = build_fixed_sample(raw, seed=sample_seed)
    print(f"muestra fija (semilla {sample_seed}): {len(sample)} textos", flush=True)
    runs = run_all(sample)
    inference, families = build_inference(runs)
    save_results(runs, inference, families, out_dir=out_dir)
    return runs, inference, families
