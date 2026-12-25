"""Validação científica do conversor Global25.

Métricas: MAE, RMSE, R² por componente, distância euclidiana, correlação por
componente, erro médio por população, erro por quantidade de SNPs disponíveis,
validação cruzada e Leave-One-Population-Out.

Evita vazamento de dados entre treinamento e validação.
"""

from __future__ import annotations

from typing import Optional, Dict, List

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.linear_model import Ridge


def mae(true: np.ndarray, estimated: np.ndarray) -> np.ndarray:
    """Erro médio absoluto por componente."""
    return np.mean(np.abs(true - estimated), axis=0)


def rmse(true: np.ndarray, estimated: np.ndarray) -> np.ndarray:
    """Erro quadrático médio raiz por componente."""
    return np.sqrt(np.mean((true - estimated) ** 2, axis=0))


def r2_per_component(true: np.ndarray, estimated: np.ndarray) -> np.ndarray:
    """Coeficiente de determinação R² por componente."""
    ss_res = np.sum((true - estimated) ** 2, axis=0)
    ss_tot = np.sum((true - np.mean(true, axis=0)) ** 2, axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        r2 = 1 - ss_res / np.where(ss_tot == 0, np.nan, ss_tot)
    return r2


def euclidean_distance(true: np.ndarray, estimated: np.ndarray) -> np.ndarray:
    """Distância euclidiana entre coordenadas verdadeiras e estimadas."""
    return np.sqrt(np.sum((true - estimated) ** 2, axis=1))


def correlation_per_component(true: np.ndarray, estimated: np.ndarray) -> np.ndarray:
    """Correlação de Pearson por componente."""
    true_centered = true - np.mean(true, axis=0)
    est_centered = estimated - np.mean(estimated, axis=0)
    denom = np.sqrt(
        np.sum(true_centered ** 2, axis=0) * np.sum(est_centered ** 2, axis=0)
    )
    corr = np.sum(true_centered * est_centered, axis=0) / np.where(
        denom == 0, np.nan, denom
    )
    return corr


def mean_error_by_population(
    true: np.ndarray,
    estimated: np.ndarray,
    populations: List[str],
) -> Dict[str, np.ndarray]:
    """Erro médio absoluto por população."""
    pops = np.array(populations)
    result: Dict[str, np.ndarray] = {}
    for pop in np.unique(pops):
        mask = pops == pop
        result[pop] = np.mean(np.abs(true[mask] - estimated[mask]), axis=0)
    return result


def error_by_snps_available(
    true: np.ndarray,
    estimated: np.ndarray,
    snp_counts: List[int],
) -> Dict[str, np.ndarray]:
    """Erro médio absoluto por quantidade de SNPs disponíveis."""
    snp_counts = np.array(snp_counts)
    # agrupa por bins de SNPs
    bins = [0, 10000, 50000, 100000, 500000, 1_000_000, np.inf]
    labels = ["<10k", "10k-50k", "50k-100k", "100k-500k", "500k-1M", ">1M"]
    result: Dict[str, np.ndarray] = {}
    for label, lo, hi in zip(labels, bins[:-1], bins[1:]):
        mask = (snp_counts >= lo) & (snp_counts < hi)
        if np.any(mask):
            result[label] = np.mean(np.abs(true[mask] - estimated[mask]), axis=0)
    return result


def leave_one_population_out(
    X: np.ndarray,
    y_true: np.ndarray,
    populations: List[str],
    model_factory=None,
) -> Dict[str, np.ndarray]:
    """
    Validação Leave-One-Population-Out: treina com todas as populações exceto
    uma e testa na população excluída.

    Returns dicionário {populacao: metricas (mae, rmse, r2, euclidiana)}.
    """
    pops = np.array(populations)
    results: Dict[str, dict] = {}

    if model_factory is None:
        # default: regressão Ridge simples
        model_factory = lambda: Ridge(alpha=1.0, random_state=42)

    for pop in np.unique(pops):
        mask_train = pops != pop
        mask_test = pops == pop

        model = model_factory()
        model.fit(X[mask_train], y_true[mask_train])
        y_pred = model.predict(X[mask_test])

        mae_v = float(np.mean(np.abs(y_true[mask_test] - y_pred)))
        rmse_v = float(np.sqrt(np.mean((y_true[mask_test] - y_pred) ** 2)))
        results[pop] = {"mae": mae_v, "rmse": rmse_v}

    return results


def cross_validate(
    X: np.ndarray,
    y_true: np.ndarray,
    n_splits: int = 5,
    model_factory=None,
) -> dict:
    """Validação cruzada K-fold simples."""
    if model_factory is None:
        model_factory = lambda: Ridge(alpha=1.0, random_state=42)

    kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
    maes = []
    rmses = []
    for train_idx, test_idx in kf.split(X):
        model = model_factory()
        model.fit(X[train_idx], y_true[train_idx])
        y_pred = model.predict(X[test_idx])
        maes.append(float(np.mean(np.abs(y_true[test_idx] - y_pred))))
        rmses.append(float(np.sqrt(np.mean((y_true[test_idx] - y_pred) ** 2))))

    return {
        "mae_mean": float(np.mean(maes)),
        "mae_std": float(np.std(maes)),
        "rmse_mean": float(np.mean(rmses)),
        "rmse_std": float(np.std(rmses)),
        "n_splits": n_splits,
    }


def validate(
    true: np.ndarray,
    estimated: np.ndarray,
    populations: Optional[List[str]] = None,
    snp_counts: Optional[List[int]] = None,
) -> dict:
    """
    Gera relatório completo de validação.

    Parameters
    ----------
    true : np.ndarray
        Coordenadas G25 verdadeiras (n_samples, 25).
    estimated : np.ndarray
        Coordenadas G25 estimadas (n_samples, 25).
    populations : list[str], optional
        População de cada indivíduo.
    snp_counts : list[int], optional
        Quantidade de SNPs disponíveis para cada indivíduo.

    Returns
    -------
    dict com métricas globais e por população.
    """
    report: dict = {}

    # Métricas globais
    report["mae_per_component"] = mae(true, estimated).tolist()
    report["rmse_per_component"] = rmse(true, estimated).tolist()
    report["r2_per_component"] = r2_per_component(true, estimated).tolist()
    report["correlation_per_component"] = correlation_per_component(true, estimated).tolist()
    report["euclidean_distance_mean"] = float(np.mean(euclidean_distance(true, estimated)))
    report["euclidean_distance_median"] = float(np.median(euclidean_distance(true, estimated)))

    # Por população
    if populations is not None:
        report["by_population"] = mean_error_by_population(
            true, estimated, populations
        )
        for pop, vec in report["by_population"].items():
            report["by_population"][pop] = vec.tolist()

    # Por quantidade de SNPs
    if snp_counts is not None:
        report["by_snps"] = error_by_snps_available(true, estimated, snp_counts)
        for label, vec in report["by_snps"].items():
            report["by_snps"][label] = vec.tolist()

    return report


__all__ = [
    "mae",
    "rmse",
    "r2_per_component",
    "euclidean_distance",
    "correlation_per_component",
    "mean_error_by_population",
    "error_by_snps_available",
    "leave_one_population_out",
    "cross_validate",
    "validate",
]
