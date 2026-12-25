"""Exportação de coordenadas Global25 para TXT e CSV.

Formato esperado:
Nome,PC1,PC2,PC3,...,PC25
"""

from __future__ import annotations

from typing import Optional, List

import numpy as np
import pandas as pd


def to_dataframe(
    coords: np.ndarray,
    individual_names: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Converte um array (n_samples, 25) em DataFrame com colunas Nome, PC1..PC25.
    """
    n_samples, n_components = coords.shape
    if n_components != 25:
        raise ValueError(f"Esperado 25 componentes, obteve {n_components}")
    df = pd.DataFrame(coords, columns=[f"PC{i}" for i in range(1, n_components + 1)])
    if individual_names is not None:
        df.insert(0, "Nome", individual_names[:n_samples])
    else:
        df.insert(0, "Nome", [f"Amostra_{i}" for i in range(n_samples)])
    return df


def save_txt(df: pd.DataFrame, path: str) -> str:
    """Salva em TSV (separado por tabulação)."""
    df.to_csv(path, sep="\t", index=False)
    return path


def save_csv(df: pd.DataFrame, path: str) -> str:
    """Salva em CSV (separado por vírgula)."""
    df.to_csv(path, index=False)
    return path


__all__ = ["to_dataframe", "save_txt", "save_csv"]
