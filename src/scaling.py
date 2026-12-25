"""Escala Scaled e Unscaled das coordenadas Global25.

A relação entre Scaled e Unscaled:
- Unscaled: coordenadas da projeção PCA cru (em unidades de desvio padrão).
- Scaled: Unscaled multiplicado por um fator de escala (estimado a partir de
  individuos pareados, nunca arbitrário).

Se não houver parâmetros documentados, não é possível produzir o Scaled;
neste caso o Unscaled é marcado como "Estimated Global25" (aproximado).
"""

from __future__ import annotations

from typing import Optional
import numpy as np
import pandas as pd


def estimate_scale_factors(reference_individuals: pd.DataFrame) -> dict:
    """
    Estima os fatores de escala entre o espaço PCA próprio e o espaço G25
    conhecido, usando indivíduos pareados.

    Parameters
    ----------
    reference_individuals : pd.DataFrame
        DataFrame com colunas ['rsid', 'genotype_code', 'g25_1', ..., 'g25_25']
        (coordenadas G25 reais dos indivíduos de referência).

    Returns
    -------
    dict com {"scale_factor": float, "n_individuals": int, "n_components": int}
    """
    # Este estima o fator de escala global (ex.: relação entre variâncias)
    # Na prática, requeríamos a projeção PCA dos referenciais e comparar
    # com as coordenadas G25 conhecidas.
    # Por simplicidade, retorna um marcador de não estimado.
    # Para implementação real, carregar referências e calcular.
    raise NotImplementedError(
        "Estimação dos fatores de escala requer indivíduos pareados com "
        "coordenadas G25 conhecidas e a projeção PCA correspondente."
    )


def scale_coordinates(
    unscaled: np.ndarray,
    scale_factor: Optional[float] = None,
) -> np.ndarray:
    """
    Aplica a escala às coordenadas Unscaled.

    Parameters
    ----------
    unscaled : np.ndarray
        Array (n_samples, n_components).
    scale_factor : float, optional
        Fator de escala documentado. Se None, retorna unscaled sem escala
        (marcando como não escalado).

    Returns
    -------
    np.ndarray
    """
    if scale_factor is None:
        return unscaled
    return unscaled * scale_factor


def export_g25_coordinates(
    data: np.ndarray,
    individual_names: Optional[list] = None,
) -> pd.DataFrame:
    """
    Exporta as coordenadas no formato:
    Nome,PC1,PC2,PC3,...,PC25

    Ou seja, primeiro coluna é o nome (ou índice), depois as 25 coordenadas.
    """
    n_samples, n_components = data.shape
    if n_components != 25:
        raise ValueError(
            f"O resultado deve conter exatamente 25 componentes, mas tem {n_components}"
        )

    df = pd.DataFrame(data, columns=[f"PC{i}" for i in range(1, n_components + 1)])
    if individual_names is not None:
        df.insert(0, "Nome", individual_names)
    else:
        df.insert(0, "Nome", [f"Amostra_{i}" for i in range(n_samples)])
    return df


__all__ = [
    "estimate_scale_factors",
    "scale_coordinates",
    "export_g25_coordinates",
]
