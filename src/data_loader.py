"""Carga y partición reproducible del dataset DAIGT V2."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# Familias usadas en el diseño experimental.
FAMILY_SOURCES: Dict[str, str] = {
    "GPT": "chat_gpt_moth",
    "Llama": "llama2_chat",
    "Mistral": "mistral7binstruct_v2",
    "Claude": "darragh_claude_v7",
    "Falcon": "falcon_180b_v1",
}

HUMAN_SOURCE = "persuade_corpus"
DEFAULT_CSV_NAME = "train_v2_drcat_02.csv"
N_HUMAN = 3400
N_PER_FAMILY = 1000
MIN_CHARS = 200


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_raw_path() -> Path:
    return _project_root() / "data" / "raw" / DEFAULT_CSV_NAME


def ensure_dataset(
    csv_path: Optional[str | Path] = None,
    drive_file_id: Optional[str] = None,
) -> Path:
    """
    Devuelve la ruta al CSV.

    Orden:
    1. csv_path si existe
    2. data/raw/train_v2_drcat_02.csv
    3. descarga con gdown si hay DRIVE_FILE_ID / drive_file_id
    """
    path = Path(csv_path) if csv_path else default_raw_path()
    if path.exists():
        return path

    file_id = drive_file_id or os.environ.get("DRIVE_FILE_ID", "").strip()
    if not file_id or file_id == "TU_FILE_ID_PUBLICO":
        raise FileNotFoundError(
            f"No está el dataset en {path}.\n"
            "Opciones:\n"
            "1) Descarga DAIGT V2 de Kaggle y deja el CSV en data/raw/\n"
            "   https://www.kaggle.com/datasets/thedrcat/daigt-v2-train-dataset\n"
            "2) Súbelo a Google Drive (público) y define DRIVE_FILE_ID."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import gdown
    except ImportError as exc:
        raise ImportError("Instala gdown: pip install gdown") from exc

    url = f"https://drive.google.com/uc?id={file_id}"
    print(f"Descargando dataset desde Google Drive ({file_id})...")
    gdown.download(url, str(path), quiet=False)
    if not path.exists():
        raise FileNotFoundError(f"La descarga falló: no aparece {path}")
    return path


def _normalize_frame(df: pd.DataFrame) -> pd.DataFrame:
    needed = {"text", "label", "source"}
    missing = needed - set(df.columns)
    if missing:
        raise ValueError(f"El CSV no trae las columnas {sorted(missing)}. Tiene: {list(df.columns)}")

    out = df[["text", "label", "source"]].copy()
    out["text"] = out["text"].astype(str)
    out["label"] = out["label"].astype(int)
    out["source"] = out["source"].astype(str)
    out = out[out["text"].str.len() >= MIN_CHARS]
    out = out.drop_duplicates(subset=["text"]).reset_index(drop=True)
    return out


def load_raw_dataframe(
    csv_path: Optional[str | Path] = None,
    drive_file_id: Optional[str] = None,
) -> pd.DataFrame:
    path = ensure_dataset(csv_path=csv_path, drive_file_id=drive_file_id)
    df = pd.read_csv(path)
    return _normalize_frame(df)


def _sample_source(
    df: pd.DataFrame,
    source: str,
    n: int,
    rng: np.random.Generator,
) -> pd.DataFrame:
    subset = df[df["source"] == source]
    if len(subset) < n:
        raise ValueError(
            f"La fuente '{source}' tiene {len(subset)} filas útiles; se necesitan {n}."
        )
    idx = rng.choice(subset.index.to_numpy(), size=n, replace=False)
    return subset.loc[idx].copy()


def build_fixed_sample(
    df: pd.DataFrame,
    seed: int = 42,
    n_human: int = N_HUMAN,
    n_per_family: int = N_PER_FAMILY,
) -> pd.DataFrame:
    """Fija la muestra global del experimento (semilla 42)."""
    rng = np.random.default_rng(seed)
    parts: List[pd.DataFrame] = [
        _sample_source(df, HUMAN_SOURCE, n_human, rng)
    ]
    for family, source in FAMILY_SOURCES.items():
        part = _sample_source(df, source, n_per_family, rng)
        part = part.copy()
        part["family"] = family
        parts.append(part)

    human = parts[0].copy()
    human["family"] = "Human"
    parts[0] = human
    sample = pd.concat(parts, ignore_index=True)
    return sample


def split_poc(
    sample: pd.DataFrame,
    held_out_family: str = "Claude",
    seed: int = 42,
    train_ai: int = 800,
    test_ai: int = 200,
    train_human: int = 3200,
    test_human: int = 200,
) -> Dict[str, pd.DataFrame]:
    """
    Una sola corrida PoC: deja afuera una familia.

    Devuelve train, test_seen y test_unseen.
    """
    if held_out_family not in FAMILY_SOURCES:
        raise ValueError(
            f"Familia desconocida: {held_out_family}. Usa una de {list(FAMILY_SOURCES)}"
        )

    rng = np.random.default_rng(seed)
    humans = sample[sample["family"] == "Human"].copy()
    if len(humans) < train_human + test_human:
        raise ValueError("No hay suficientes ensayos humanos en la muestra.")

    h_idx = rng.permutation(humans.index.to_numpy())
    human_train = humans.loc[h_idx[:train_human]]
    human_test = humans.loc[h_idx[train_human : train_human + test_human]]

    train_parts = [human_train]
    seen_test_parts = [human_test]
    unseen_test_parts = [human_test]

    for family in FAMILY_SOURCES:
        fam = sample[sample["family"] == family].copy()
        if len(fam) < train_ai + test_ai:
            raise ValueError(f"No hay suficientes textos de {family}.")
        f_idx = rng.permutation(fam.index.to_numpy())
        fam_train = fam.loc[f_idx[:train_ai]]
        fam_test = fam.loc[f_idx[train_ai : train_ai + test_ai]]

        if family == held_out_family:
            unseen_test_parts.append(fam_test)
        else:
            train_parts.append(fam_train)
            seen_test_parts.append(fam_test)

    return {
        "train": pd.concat(train_parts, ignore_index=True),
        "test_seen": pd.concat(seen_test_parts, ignore_index=True),
        "test_unseen": pd.concat(unseen_test_parts, ignore_index=True),
        "held_out_family": held_out_family,
    }


def split_holdout(
    sample: pd.DataFrame,
    held_out_family: str = "Claude",
    seed: int = 0,
    train_ai: int = 800,
    test_ai: int = 200,
    train_human: int = 3200,
    test_human: int = 200,
) -> Dict[str, object]:
    """
    Partición del experimento confirmatorio.

    El muestreo sigue el mismo orden que split_poc, pero no junta las
    familias vistas en un solo test. Cada familia queda con 200 textos de
    prueba. Los 200 humanos de prueba son los mismos para todas. El bloque
    de entrenamiento de la familia que queda afuera no entra al train.
    """
    if held_out_family not in FAMILY_SOURCES:
        raise ValueError(
            f"Familia desconocida: {held_out_family}. Usa una de {list(FAMILY_SOURCES)}"
        )

    rng = np.random.default_rng(seed)
    humans = sample[sample["family"] == "Human"].copy()
    if len(humans) < train_human + test_human:
        raise ValueError("No hay suficientes ensayos humanos en la muestra.")

    h_idx = rng.permutation(humans.index.to_numpy())
    human_train = humans.loc[h_idx[:train_human]]
    human_test = humans.loc[h_idx[train_human : train_human + test_human]]

    train_parts = [human_train]
    ai_test: Dict[str, pd.DataFrame] = {}

    for family in FAMILY_SOURCES:
        fam = sample[sample["family"] == family].copy()
        if len(fam) < train_ai + test_ai:
            raise ValueError(f"No hay suficientes textos de {family}.")
        f_idx = rng.permutation(fam.index.to_numpy())
        fam_train = fam.loc[f_idx[:train_ai]]
        fam_test = fam.loc[f_idx[train_ai : train_ai + test_ai]]
        ai_test[family] = fam_test.reset_index(drop=True)
        if family != held_out_family:
            train_parts.append(fam_train)

    return {
        "train": pd.concat(train_parts, ignore_index=True),
        "human_test": human_test.reset_index(drop=True),
        "ai_test": ai_test,
        "held_out_family": held_out_family,
    }


def make_xy(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    return df["text"].to_numpy(), df["label"].to_numpy()
