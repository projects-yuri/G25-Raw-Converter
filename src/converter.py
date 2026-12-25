"""Orquestrador da conversão de arquivo RAW DNA para coordenadas Global25.

Une parser, harmonização, controle de qualidade, detecção de build, projeção
e exportação em um único pipeline determinístico e reproduzível.

Este módulo NÃO executa treinamento nem simula dados. Se os parâmetros de
referência não estiverem disponíveis, retorna erro de validação limitada.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List

import numpy as np
import pandas as pd

from .parser import parse_dna_file, filter_autosomal, count_missing
from .harmonization import harmonize_alleles, standardize_genotype
from .quality_control import filter_quality, quality_report
from .genome_build import detect_build, BUILD_GRCH37, BUILD_GRCH38
from .projection import ProjectionEngine, ProjectionResult
from .scaling import scale_coordinates, export_g25_coordinates


@dataclass
class ConversionResult:
    """Resultado completo da conversão de um arquivo."""

    sample_name: str
    source_file: str
    detected_format: str
    detected_build: Optional[str]
    build_confidence: str
    build_reason: str
    n_snps_total: int
    n_snps_autosomal: int
    n_snps_used: int
    n_missing: int
    coverage: Optional[float] = None
    quality: Optional[dict] = None
    scaled: Optional[np.ndarray] = None  # shape (1, 25)
    unscaled: Optional[np.ndarray] = None  # shape (1, 25)
    conversion_valid: bool = False
    conversion_reason: str = ""
    model: str = ""  # "method_a" ou "method_b"
    g25_type: str = "Estimated Global25"  # ou "Global25"
    warnings: List[str] = field(default_factory=list)


class G25Converter:
    """Conversor Global25."""

    def __init__(self, reference_path: Optional[str] = None):
        """
        Parameters
        ----------
        reference_path : str, optional
            Caminho para arquivo com parâmetros de referência (frequências,
            indivíduos pareados). Se None, o conversor roda em modo de
            validação limitada (sem coordenadas Global25 válidas).
        """
        self.reference_path = reference_path
        self.reference_frequencies: Dict[str, float] = {}
        self.reference_individuals: Optional[pd.DataFrame] = None
        self._load_reference_if_available()

    def _load_reference_if_available(self) -> None:
        """Tenta carregar referências se existirem."""
        if self.reference_path is None:
            return
        try:
            # formato esperado: CSV com colunas rsid, freq, ...
            df = pd.read_csv(self.reference_path)
            if "rsid" in df.columns and "freq" in df.columns:
                self.reference_frequencies = dict(zip(df["rsid"], df["freq"]))
        except FileNotFoundError:
            pass

    def convert(
        self,
        file_path: str,
        sample_name: Optional[str] = None,
        genome_build: Optional[str] = None,
    ) -> ConversionResult:
        """Executa o pipeline completo de conversão.

        Parameters
        ----------
        file_path : str
            Caminho para o arquivo RAW DNA.
        sample_name : str, optional
            Nome da amostra.
        genome_build : str, optional
            "GRCh37" ou "GRCh38". Se None, tenta detectar automaticamente.

        Returns
        -------
        ConversionResult
        """
        warnings: List[str] = []

        # 1. Parsing
        parsed = parse_dna_file(file_path)
        df = parsed.df.copy()
        warnings.extend(parsed.warnings)

        # 2. Detecção de build
        if genome_build is not None:
            build = genome_build
            build_confidence = "high"
            build_reason = "build informado pelo usuário"
        else:
            br = detect_build(df, source_hint=parsed.source)
            build = br.build
            build_confidence = br.confidence
            build_reason = br.reason
            if build is None:
                warnings.append(
                    "Não foi possível detectar o build genômico. "
                    "Selecione GRCh37 ou GRCh38 manualmente."
                )

        # 3. Filtro autossômico
        df_auto = filter_autosomal(df)

        # 4. Harmonização
        df_harm = harmonize_alleles(df_auto)

        # 5. Controle de qualidade
        df_qc = filter_quality(df_harm)
        qc_report = quality_report(df_qc)

        # 6. Codificação de genótipos (0,1,2)
        df_std = standardize_genotype(df_qc)

        n_total = len(df)
        n_auto = len(df_auto)
        n_used = len(df_std)
        n_missing = count_missing(df_std)

        # 7. Projeção (método A ou B)
        converted = False
        g25_type = "Estimated Global25"
        model_used = ""
        scaled = None
        unscaled = None
        conversion_reason = ""

        if self.reference_frequencies:
            # Método A - projeção direta com frequências de referência
            engine = ProjectionEngine(
                reference_frequencies=self.reference_frequencies,
                build_result=None,
            )
            proj = engine.method_a(df_std)
            unscaled = proj.estimated_g25
            scaled = scale_coordinates(unscaled)
            converted = proj.confidence != "low"
            conversion_reason = proj.reason
            model_used = proj.model or "method_a"
            g25_type = "Global25" if converted else "Estimated Global25"
        elif self.reference_individuals is not None and len(self.reference_individuals) > 0:
            # Método B - reconstrução com indivíduos pareados
            engine = ProjectionEngine(
                reference_frequencies={},
                build_result=None,
            )
            proj = engine.method_b(df_std, self.reference_individuals)
            unscaled = proj.estimated_g25
            scaled = scale_coordinates(unscaled)
            converted = proj.confidence != "low"
            conversion_reason = proj.reason
            model_used = proj.model or "method_b"
            g25_type = "Global25" if converted else "Estimated Global25"
        else:
            conversion_reason = (
                "Parâmetros de referência Global25 não disponíveis. "
                "A conversão Global25 não pode ser realizada sem os parâmetros originais "
                "ou indivíduos com coordenadas G25 conhecidas pareadas."
            )

        coverage = None
        if n_auto > 0:
            coverage = n_used / n_auto

        return ConversionResult(
            sample_name=sample_name or "Amostra",
            source_file=parsed.source,
            detected_format=parsed.detected_format,
            detected_build=build,
            build_confidence=build_confidence,
            build_reason=build_reason,
            n_snps_total=n_total,
            n_snps_autosomal=n_auto,
            n_snps_used=n_used,
            n_missing=n_missing,
            coverage=coverage,
            quality=qc_report,
            scaled=scaled,
            unscaled=unscaled,
            conversion_valid=converted,
            conversion_reason=conversion_reason,
            model=model_used,
            g25_type=g25_type,
            warnings=warnings,
        )

    def export_txt(self, result: ConversionResult, path: str) -> str:
        """Exporta coordenadas no formato TXT: Nome,PC1,...,PC25."""
        coords = result.scaled if result.scaled is not None else result.unscaled
        if coords is None:
            raise ValueError("Nenhuma coordenada para exportar.")
        df = export_g25_coordinates(coords, [result.sample_name])
        df.to_csv(path, sep="\t", index=False)
        return path

    def export_csv(self, result: ConversionResult, path: str) -> str:
        """Exporta coordenadas no formato CSV: Nome,PC1,...,PC25."""
        coords = result.scaled if result.scaled is not None else result.unscaled
        if coords is None:
            raise ValueError("Nenhuma coordenada para exportar.")
        df = export_g25_coordinates(coords, [result.sample_name])
        df.to_csv(path, index=False)
        return path


__all__ = ["G25Converter", "ConversionResult"]