"""Controle de qualidade (quality control) de dados genéticos.

Implementa: filtra SNPs ambíguos, de duplicatas, de qualidade baixa,
genótipos ausentes, e reporta cobertura genética.
"""

from __future__ import annotations

import re
from typing import List, Tuple, Dict

import pandas as pd


IUPAC_SET = {"R", "Y", "S", "W", "K", "M", "B", "D", "H", "V", "N"}


def is_ambiguous_allele(allele: str) -> bool:
    """True se o alelo for um código IUPAC ambíguo."""
    return str(allele).upper() in IUPAC_SET


def find_duplicate_snps(df: pd.DataFrame) -> List[Tuple[str, str, int, int]]:
    """Encontra SNPs duplicados (mesmo cromossomo, posição e alleles)."""
    seen: dict = {}
    dupes: List[Tuple[str, str, int, int]] = []
    for idx, row in df.iterrows():
        key = (row["chromosome"], row["position"])
        if key in seen:
            dupes.append((row["chromosome"], row["position"], seen[key], idx))
        else:
            seen[key] = idx
    return dupes


def filter_quality(
    df: pd.DataFrame,
    min_call_rate: float = 0.0,
    max_ambiguous_frac: float = 0.0,
) -> pd.DataFrame:
    """
    Filtra SNPs de baixa qualidade.

    - Remove SNPs ambíguos (IUPAC).
    - Remove genótipos incompletos ou com calls ambígos.
    - Opcionalmente filtra por taxa de chamada mínima.
    """
    df = df.copy()

    # Remove alelos ambíguos
    keep_mask = []
    for _, row in df.iterrows():
        a1_ok = not is_ambiguous_allele(row["allele1"])
        a2_ok = not is_ambiguous_allele(row["allele2"])
        keep_mask.append(a1_ok and a2_ok)
    df = df[keep_mask]

    # Remove genótipos ausentes (ambos os alelos vazios ou calls de '.')
    def _has_call(row) -> bool:
        a1, a2 = row["allele1"], row["allele2"]
        if str(a1) in ("", "-", "0") and str(a2) in ("", "-", "0"):
            return False
        return True

    keep_mask = [_has_call(r) for _, r in df.iterrows()]
    df = df[keep_mask]

    # Filtra por taxa de chamada (opcional)
    if min_call_rate > 0 and len(df) > 0:
        complete = df.apply(lambda r: not (str(r["allele1"]) in ("", "-") and str(r["allele2"]) in ("", "-")), axis=1)
        n_complete = int(complete.sum())
        if n_complete / max(len(df), 1) < min_call_rate:
            raise ValueError(
                f"Taxa de chamada insuficiente: {n_complete}/{len(df)} = {n_complete/max(len(df),1):.2f} (mínimo {min_call_rate})"
            )

    if max_ambiguous_frac > 0:
        amb_frac = df.apply(lambda r: is_ambiguous_allele(r["allele1"]) or is_ambiguous_allele(r["allele2"]), axis=1).mean()
        if amb_frac > max_ambiguous_frac:
            df = df[~df.apply(lambda r: is_ambiguous_allele(r["allele1"]) or is_ambiguous_allele(r["allele2"]), axis=1)]

    return df


def compute_coverage(df: pd.DataFrame, genome_positions: dict) -> dict:
    """
    Calcula cobertura genética.

    `genome_positions`: dict {(chrom, pos): True} com os SNPs esperados.

    Retorna dicionário com métricas de cobertura.
    """
    if not genome_positions:
        return {"total": len(df), "matched": len(df), "coverage": 1.0}

    matched = sum(1 for _, r in df.iterrows() if (r["chromosome"], r["position"]) in genome_positions)
    total = len(genome_positions)
    coverage = matched / total if total > 0 else 0.0
    return {"total": total, "matched": matched, "coverage": coverage}


def quality_report(df: pd.DataFrame) -> dict:
    """Gera relatório de qualidade dos dados."""
    n = len(df)
    amb = df.apply(lambda r: is_ambiguous_allele(r["allele1"]) or is_ambiguous_allele(r["allele2"]), axis=1).sum()
    missing = df.apply(
        lambda r: str(r["allele1"]) in ("", "-") and str(r["allele2"]) in ("", "-"), axis=1
    ).sum()
    return {
        "n_snps": n,
        "n_ambiguous": int(amb),
        "n_missing": int(missing),
        "n_complete": n - int(amb) - int(missing),
    }


__all__ = ["filter_quality", "compute_coverage", "quality_report", "is_ambiguous_allele", "find_duplicate_snps"]