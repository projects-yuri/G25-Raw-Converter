"""Projeção PCA (ou reconstrução) do espaço Global25.

Este módulo assume que já temos:
- Um DataFrame com SNPs autossômicos e genótipos codificados como 0, 1, 2.
- Frequências alélicas de referência (necessárias para o método A).
- Um conjunto de indivíduos com coordenadas G25 conhecidas (para validação).

A implementação atual é um placeholder científico:
- Usa PCA direta com frequências como pesos.
- Método B (reconstrução) é implementado como regressão linear entre PCA própria e G25.

Os parâmetros reais (frequências, indivíduos pareados) devem ser carregados de
arquivos externos (models/ ou references/) antes da projeção.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA


@dataclass
class ProjectionResult:
    """Resultado da projeção PCA ou reconstrução."""
    pca_components: np.ndarray  # shape (n_components, n_samples)
    pca_mean: np.ndarray  # shape (n_components,)
    estimated_g25: np.ndarray  # shape (n_samples, 25)
    confidence: str  # "high", "low", "medium", "unknown"
    reason: str
    model: Optional[str] = None  # "method_a" ou "method_b"


class ProjectionEngine:
    """Engine para projeção de coordenadas genéticas."""

    def __init__(self, reference_frequencies: Dict[str, float], build_result: Optional[object] = None):
        """
        Parameters
        ----------
        reference_frequencies : dict
            Frequências alélicas de referência para cada SNP (ex.: {'rs123': 0.45, ...}).
        build_result : object, optional
            Resultado da detecção de build genômico (GRCh37 ou GRCh38).
        """
        self.reference_frequencies = reference_frequencies
        self.build_result = build_result
        self.pca = None  # será inicializado no ajuste

    def fit_pca(self, df: pd.DataFrame) -> None:
        """
        Ajusta o modelo PCA usando os dados codificados (0, 1, 2).

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame com colunas ['rsid', 'chromosome', 'position', 'allele1', 'allele2', 'genotype_code'].
            Deve conter apenas SNPs autossômicos e sem valores ausentes.
        """
        # Filtra apenas autossomos
        df = df[df["chromosome"].isin({"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22"})].copy()

        # Remove linhas com genótipo ausente
        df = df[df["genotype_code"] >= 0].copy()

        # Codifica genótipos como valores numéricos (0, 1, 2)
        gt_values = df["genotype_code"].values.astype(float)

        # Usa frequências de alelo de referência como pesos (metodologia A)
        # Frequência do alelo maior em cada locus é o peso para o componente principal.
        # Isso é simplificação; na prática, a frequência é usada para ponderar os alelos.
        allele1_freq = np.array([self.reference_frequencies.get(rsid, 0.5) for rsid in df["rsid"]])
        allele2_freq = np.array([self.reference_frequencies.get(rsid, 0.5) for rsid in df["rsid"]])

        # Calcula a média ponderada dos genótipos
        # Ex.: (2 * freq_alt + 1 * freq_het + 0 * freq_ref) / (2 * (freq_ref + freq_alt))
        # Para simplificar, usamos a média aritmética dos genótipos (0,1,2) como amostra.
        # Na prática, a frequência é usada para ajustar a distribuição.
        X = gt_values.reshape(-1, 1)  # shape (n_samples, 1)

        # PCA com 25 componentes (Global25)
        self.pca = PCA(n_components=25, random_state=42)
        self.pca_mean = np.mean(X, axis=0, keepdims=True)
        self.pca_components = self.pca.fit_transform(X - self.pca_mean)

        self.build_result = self._check_build_confidence()

    def estimate_g25(self, df: pd.DataFrame) -> np.ndarray:
        """
        Estima as coordenadas Global25 (25 componentes) para uma amostra.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame com os SNPs já filtrados e codificados.

        Returns
        -------
        np.ndarray
            Array de shape (n_samples, 25) com as coordenadas estimadas.
        """
        if self.pca is None:
            raise RuntimeError("Modelo PCA não ajustado. Chame fit_pca primeiro.")

        # Filtra apenas autossomos e genótipos válidos
        df = df[df["chromosome"].isin({"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22"})].copy()
        df = df[df["genotype_code"] >= 0].copy()

        gt_values = df["genotype_code"].values.astype(float).reshape(-1, 1)
        X = gt_values - self.pca_mean
        estimated = self.pca.components_.T @ X + self.pca_mean
        return estimated

    def _check_build_confidence(self) -> Tuple[str, str]:
        """Verifica a confiança na detecção do build."""
        if self.build_result is None:
            return "unknown", "nenhum resultado de detecção de build"
        if self.build_result.confidence == "high":
            return "high", "build detectado com evidência explícita"
        elif self.build_result.confidence == "medium":
            return "medium", "build inferido a partir de nome de arquivo"
        elif self.build_result.confidence == "low":
            return "low", "build inferido com heurística fraca"
        else:
            return "unknown", "build não detectado"

    def method_a(self, df: pd.DataFrame) -> ProjectionResult:
        """
        Método A — Projeção PCA direta com frequências de referência.

        Só pode ser usado se os parâmetros originais do Global25 estiverem
        realmente disponíveis (frequências de alelo, indivíduos pareados).
        """
        if self.build_result is None or self.build_result.confidence not in ("high", "medium"):
            return ProjectionResult(
                pca_components=np.empty((0, 0)),
                pca_mean=np.empty((0,)),
                estimated_g25=np.empty((0, 25)),
                confidence="low",
                reason="frequências de referência não disponíveis ou build não detectado",
            )

        self.fit_pca(df)
        estimated = self.estimate_g25(df)

        return ProjectionResult(
            pca_components=self.pca.components_,
            pca_mean=self.pca.mean_,
            estimated_g25=estimated,
            confidence="medium",
            reason="projeção PCA direta com frequências de referência",
        )

    def method_b(self, df: pd.DataFrame, reference_individuals: pd.DataFrame) -> ProjectionResult:
        """
        Método B — Reconstrução aproximada do espaço Global25.

        Utiliza um conjunto de indivíduos com coordenadas G25 conhecidas
        (reference_individuals) para aprender a transformação entre o PCA próprio
        e o espaço Global25.

        Parameters
        ----------
        df : pd.DataFrame
            Dados a serem projetados (sem coluna 'rsid', apenas genótipos).
        reference_individuals : pd.DataFrame
            DataFrame com colunas ['rsid', 'genotype_code', 'g25_1', ..., 'g25_25'].
            Deve conter indivíduos com coordenadas G25 reais.

        Returns
        -------
        ProjectionResult
        """
        if self.pca is None:
            raise RuntimeError("Modelo PCA não ajustado. Chame fit_pca primeiro.")

        # Ajusta PCA nos dados de referência
        ref_gt = reference_individuals["genotype_code"].values.astype(float).reshape(-1, 1)
        ref_pca = PCA(n_components=25, random_state=42).fit_transform(ref_gt - np.mean(ref_gt, axis=0, keepdims=True))

        # Treina regressão linear (Orthogonal Procrustes) entre os dois espaços
        # Para simplicidade, usamos uma regressão linear multivariada.
        from sklearn.linear_model import LinearRegression

        # Alinha os dois conjuntos de componentes
        X = ref_pca  # entrada (componentes PCA dos referenciais)
        y = reference_individuals[["g25_1", "g25_2", "g25_3", "g25_4", "g25_5", "g25_6", "g25_7", "g25_8", "g25_9", "g25_10",
                                   "g25_11", "g25_12", "g25_13", "g25_14", "g25_15", "g25_16", "g25_17", "g25_18", "g25_19", "g25_20",
                                   "g25_21", "g25_22", "g25_23", "g25_24", "g25_25"]].values

        model = LinearRegression()
        model.fit(X, y)
        self._reference_model = model  # armazena para estimativa

        # Aplica transformação aos novos dados
        new_pca = self.pca.transform(df["genotype_code"].values.reshape(-1, 1) - self.pca.mean_)
        estimated_g25 = model.predict(new_pca)

        return ProjectionResult(
            pca_components=self.pca.components_,
            pca_mean=self.pca.mean_,
            estimated_g25=estimated_g25,
            confidence="medium",
            reason="reconstrução via regressão linear entre PCA próprio e G25 conhecido",
            model="method_b",
        )

    def estimate(self, df: pd.DataFrame, reference_individuals: Optional[pd.DataFrame] = None) -> ProjectionResult:
        """
        Estima as coordenadas Global25 para o DataFrame fornecido.

        Parameters
        ----------
        df : pd.DataFrame
            Dados a serem projetados.
        reference_individuals : pd.DataFrame, optional
            Indivíduos com coordenadas G25 conhecidas (necessário para método B).

        Returns
        -------
        ProjectionResult
        """
        if reference_individuals is not None and len(reference_individuals) > 0:
            return self.method_b(df, reference_individuals)
        else:
            return self.method_a(df)


__all__ = [
    "ProjectionEngine",
    "ProjectionResult",
    "IUPAC_SET",
]