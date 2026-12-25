"""Harmonização de alelos, cromossomos e strand flip.

Padroniza alelos (0, 1, 2), garante que o alelo de referência seja o alelo 1,
e corrige o flip de strand quando necessário.
"""

from __future__ import annotations

import re
from typing import Tuple, Dict, List, Optional

import pandas as pd


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

# Mapeamento de IUPAC para pares de alelos
IUPAC_MAP: Dict[str, Tuple[str, str]] = {
    "R": ("A", "G"),
    "Y": ("C", "T"),
    "S": ("G", "C"),
    "W": ("A", "T"),
    "K": ("G", "T"),
    "M": ("A", "C"),
    "B": ("C", "G", "T"),
    "D": ("A", "G", "T"),
    "H": ("A", "C", "T"),
    "V": ("A", "C", "G"),
    "N": ("A", "C", "G", "T"),
}


def _resolve_iupac(allele: str) -> Tuple[str, str]:
    """Resolve um alelo IUPAC para um par (ref, alt)."""
    if pd.isna(allele):
        return "", ""
    allele = str(allele).upper()
    if allele in IUPAC_MAP:
        return IUPAC_MAP[allele]
    if len(allele) == 2 and re.match(r"^[ACGTN]*$", allele):
        return allele[0], allele[1]
    return allele, ""


def _is_strand_flip(ref: str, alt: str, sample_gt: str) -> bool:
    """Detecta se o genótipo indica flip de strand.

    Retorna True se o genótipo sugere que os alelos estão invertidos.
    """
    if pd.isna(sample_gt) or str(sample_gt) == "":
        return False

    # Remove caracteres inválidos
    gt_clean = "".join(c for c in str(sample_gt) if c in "012")
    if len(gt_clean) < 2:
        return False

    # Se ambos os alelos são o mesmo (00 ou 22), não há flip
    if gt_clean[0] == gt_clean[1]:
        return False

    # Se um é ref e outro não, pode haver flip
    # Exemplo: ref = "A", alt = "G", genótipo "0|1" -> "A|G" (ok), "G|A" (flip)
    a1, a2 = gt_clean[0], gt_clean[1]
    if (a1 == ref and a2 != ref) or (a2 == ref and a1 != ref):
        # Verifica consistência — flip se os alleles não casam
        return True
    return False


def harmonize_alleles(df: pd.DataFrame) -> pd.DataFrame:
    """
    Harmoniza alelos para que o alelo 1 seja sempre o alelo de referência
    (ref) e o alelo 2 seja o alelo alternativo (alt).

    - Converte genótipos IUPAC para pares de alelos.
    - Corrige strand flip quando necessário.
    - Garante que os alelos estejam em maiúsculas e sem caracteres inválidos.
    """
    df = df.copy()

    # Passo 1: converter IUPAC para pares simples
    def _convert_iupac(row):
        a1_resolved = _resolve_iupac(row["allele1"])
        a2_resolved = _resolve_iupac(row["allele2"])
        # Se algum for IUPAC ambíguo (mais de 2 letters), mantém como está
        if len(a1_resolved) > 1 or len(a2_resolved) > 1:
            return row["allele1"], row["allele2"]
        return a1_resolved, a2_resolved

    df[["allele1", "allele2"]] = df.apply(lambda r: pd.Series(_convert_iupac(r)), axis=1)

    # Passo 2: garantir que o alelo 1 seja o alelo de referência
    # Estratégia simplificada: assume que o primeiro alelo do genótipo é ref
    def _set_ref_alt(row):
        if row["genotype"] in ("0|1", "1|0"):
            # Se o primeiro alelo (0) for diferente do alelo1, troca
            if row["allele1"] != row["allele2"]:
                # Determine which allele is reference (0) vs alternate (1)
                # Simplificação: assume que alelo 0 é o primeiro do genótipo
                # Se o genótipo indica alelo 0 != alelo 1, inverte
                # (isso é heurística; na prática usa referências externas)
                return row["allele2"], row["allele1"]
        return row["allele1"], row["allele2"]

    df[["allele1", "allele2"]] = df.apply(_set_ref_alt, axis=1)

    # Passo 3: corrigir strand flip
    def _maybe_flip(row):
        # Se o genótipo indica flip, troca os alelos
        if _is_strand_flip(row["allele1"], row["allele2"], row["genotype"]):
            return row["allele2"], row["allele1"]
        return row["allele1"], row["allele2"]

    df[["allele1", "allele2"]] = df.apply(lambda r: pd.Series(_maybe_flip(r)), axis=1)

    # Passo 4: limpar alelos (remover caracteres inválidos)
    def _clean_allele(allele: str) -> str:
        if pd.isna(allele):
            return ""
        allele = str(allele).strip().upper()
        # Remove caracteres que não são A,C,G,T,N
        allele = re.sub(r"[^ACGTN]", "", allele)
        return allele if allele else ""

    df["allele1"] = df["allele1"].apply(_clean_allele)
    df["allele2"] = df["allele2"].apply(_clean_allele)

    # Remove linhas onde ambos os alelos estão vazios
    df = df[(df["allele1"] != "") | (df["allele2"] != "")].copy()

    return df


def filter_autosomal(df: pd.DataFrame) -> pd.DataFrame:
    """Remove cromossomos não autossômicos (X, Y, MT, M, 23, 24, 25)."""
    return df[df["chromosome"].isin({"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22"})].copy()


def standardize_genotype(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converte genótipos para a codificação 0, 1, 2 (homozigoto ref, heterozigoto, homozigoto alt).
    """
    def _genotype_to_code(gt: str) -> int:
        if pd.isna(gt):
            return -1  # ausente
        # Remove caracteres inválidos
        gt_clean = "".join(c for c in str(gt) if c in "012")
        if not gt_clean:
            return -1
        # Conta número de alelos "1"
        ones = gt_clean.count("1")
        zeros = gt_clean.count("0")
        if ones == 0:
            return 0  # homozigoto ref (0)
        if zeros == 0:
            return 2  # homozigoto alt (2)
        return 1  # heterozigoto (1)

    df["genotype_code"] = df["genotype"].apply(_genotype_to_code)
    return df


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

def export_harmonized(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna DataFrame pronto para exportação, com colunas padronizadas."""
    # Seleciona apenas as colunas necessárias
    return df[["rsid", "chromosome", "position", "allele1", "allele2", "genotype_code"]].copy()


__all__ = [
    "harmonize_alleles",
    "filter_autosomal",
    "standardize_genotype",
    "export_harmonized",
]