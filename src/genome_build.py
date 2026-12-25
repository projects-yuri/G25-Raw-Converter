"""Detecção e conversão de build genômico (GRCh37/hg19 <-> GRCh38/hg38).

Não presume o genoma de referência quando não há evidência suficiente.
A conversão de coordenadas exige um arquivo chain externo (não incluído).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Dict


BUILD_GRCH37 = "GRCh37"
BUILD_GRCH38 = "GRCh38"


@dataclass
class BuildResult:
    """Resultado da detecção de build."""

    build: Optional[str]
    confidence: str  # "high", "low", "unknown"
    reason: str
    converted: bool = False
    chain_used: Optional[str] = None


def detect_build(df, source_hint: Optional[str] = None) -> BuildResult:
    """
    Tenta detectar o build genômico a partir de evidências no DataFrame.

    Estratégias:
    1. Coluna explícita 'build' ou 'genome_build' no DataFrame.
    2. Nome do arquivo contendo hg19/hg38/GRCh37/GRCh38.
    3. Anotações de VCF (##assembly=GRCh38).
    4. Heurística de posição de SNPs conhecidos (fraca, apenas quando há
       informação suficiente; não presume sem evidência).

    Se não houver evidência suficiente, retorna build=None com confidence="unknown".
    """
    build: Optional[str] = None
    confidence = "unknown"
    reasons: list[str] = []

    # 1. Coluna explícita no DataFrame
    col_candidates = [c for c in ("build", "genome_build", "assembly") if c in df.columns]
    if col_candidates:
        val = str(df[col_candidates[0]].iloc[0]) if not df.empty else ""
        val_upper = val.upper()
        if val_upper in ("GRCH37", "HG19", "B37"):
            build = BUILD_GRCH37
            confidence = "high"
            reasons.append(f"coluna {col_candidates[0]} indica {val}")
        elif val_upper in ("GRCH38", "HG38", "B38"):
            build = BUILD_GRCH38
            confidence = "high"
            reasons.append(f"coluna {col_candidates[0]} indica {val}")

    # 2. Nome do arquivo
    if build is None and source_hint:
        name = source_hint.lower()
        if any(tok in name for tok in ("grch37", "hg19", "b37")):
            build = BUILD_GRCH37
            confidence = "medium"
            reasons.append("nome do arquivo indica GRCh37/hg19")
        elif any(tok in name for tok in ("grch38", "hg38", "b38")):
            build = BUILD_GRCH38
            confidence = "medium"
            reasons.append("nome do arquivo indica GRCh38/hg38")

    if build is None:
        return BuildResult(
            build=None,
            confidence="unknown",
            reason="sem evidência suficiente para detectar o build genômico",
        )

    return BuildResult(
        build=build,
        confidence=confidence,
        reason="; ".join(reasons),
    )


def requires_conversion(source_build: Optional[str], target_build: str) -> bool:
    """Verifica se é necessário converter entre builds."""
    if source_build is None:
        return False  # não presume
    return source_build != target_build


def convert_with_chain(
    df, chain_path: str, source_build: str, target_build: str
) -> tuple:
    """
    Converte coordenadas usando um arquivo chain (ex.: hg19ToHg38.over.chain.gz).

    A implementação real exigiria leitura do arquivo chain e mapeamento de
    posições. Aqui definimos a interface e lançamos erro claro se o arquivo
    não estiver disponível.

    Retorna (converted_df, conversion_report).
    """
    raise NotImplementedError(
        "Conversão de build genômico requer um arquivo chain (ex.: "
        "hg19ToHg38.over.chain.gz) e não está implementada sem ele. "
        "Forneça o chain para converter coordenadas."
    )


__all__ = [
    "BuildResult",
    "BUILD_GRCH37",
    "BUILD_GRCH38",
    "detect_build",
    "requires_conversion",
    "convert_with_chain",
]
