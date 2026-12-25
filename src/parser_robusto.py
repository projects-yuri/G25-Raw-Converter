"""Parser robusto para arquivos de DNA bruto (RAW DNA).

Versão melhorada que lida especificamente com arquivos 23andMe e outros formatos.
"""

from __future__ import annotations

import gzip
import os
import re
import zipfile
from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd


@dataclass
class ParseResult:
    """Resultado do parsing de um arquivo RAW DNA."""
    df: pd.DataFrame
    detected_format: str
    detected_build: Optional[str]
    source: str
    n_snps: int
    warnings: list[str]


# Cromossomos válidos
VALID_CHROMOSOMES = {str(i) for i in range(1, 23)} | {"X", "Y", "MT", "M"}
AUTOSOMAL_CHROMOSOMES = {str(i) for i in range(1, 23)}


def _normalize_chromosome(value: str) -> str:
    """Normaliza cromossomo para string canônica."""
    if pd.isna(value):
        return ""
    v = str(value).strip().upper()
    # Remove prefixo "CHR" se presente
    v = re.sub(r"^CHR", "", v)
    # Mapeia números para letras
    mapping = {"23": "X", "24": "Y", "25": "MT", "M": "MT"}
    return mapping.get(v, v)


def _detect_separator(line: str) -> str:
    """Detecta o separador usado na linha (tab, espaço, vírgula)."""
    if '\t' in line:
        return '\t'
    elif ',' in line:
        return ','
    else:
        return r'\s+'  # espaço ou múltiplos espaços


def _parse_23andme_file(file_path: str) -> pd.DataFrame:
    """Parser específico e robusto para arquivos 23andMe e similares."""

    records = []
    skipped_lines = 0
    total_lines = 0

    # Tenta diferentes encodings
    encodings = ['utf-8', 'latin-1', 'cp1252']

    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding, errors='replace') as f:
                lines = f.readlines()
            break
        except:
            continue
    else:
        raise ValueError("Não foi possível ler o arquivo com nenhum encoding conhecido")

    for line_num, line in enumerate(lines, 1):
        total_lines += 1
        line = line.strip()

        # Pula linhas vazias e comentários
        if not line or line.startswith("#"):
            skipped_lines += 1
            continue

        # Detecta separador
        sep = _detect_separator(line)
        parts = re.split(sep, line)

        # Precisa ter pelo menos 4 colunas
        if len(parts) < 4:
            skipped_lines += 1
            continue

        rsid = parts[0].strip()
        chrom_raw = parts[1].strip()
        pos_raw = parts[2].strip()
        genotype = parts[3].strip()

        # Normaliza cromossomo
        chrom = _normalize_chromosome(chrom_raw)

        # Valida cromossomo
        if chrom not in VALID_CHROMOSOMES:
            skipped_lines += 1
            continue

        # Converte posição
        try:
            pos = int(pos_raw)
        except ValueError:
            skipped_lines += 1
            continue

        # Extrai alelos
        if len(genotype) >= 2:
            allele1 = genotype[0].upper()
            allele2 = genotype[1].upper()
        else:
            allele1 = genotype.upper()
            allele2 = ""

        # Valida alelos (deve ser A, C, G, T ou -)
        valid_alleles = {'A', 'C', 'G', 'T', '-'}
        if allele1 not in valid_alleles or (allele2 and allele2 not in valid_alleles):
            skipped_lines += 1
            continue

        records.append((rsid, chrom, pos, allele1, allele2))

    if not records:
        raise ValueError(
            f"Nenhum SNP válido encontrado após processar {total_lines} linhas. "
            f"Linhas puladas: {skipped_lines}. "
            f"Verifique se o arquivo está no formato correto (rsid, chromosome, position, genotype)."
        )

    df = pd.DataFrame(records, columns=["rsid", "chromosome", "position", "allele1", "allele2"])
    df["genotype"] = df["allele1"] + df["allele2"]

    return df


def parse_dna_file(path: str) -> ParseResult:
    """Faz o parsing de um arquivo RAW DNA de forma robusta.

    Detecta automaticamente formato, separador, cabeçalho e build quando
    identificável.
    """
    warnings: list[str] = []
    detected_build: Optional[str] = None

    # Verifica se é ZIP
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            if not names:
                raise ValueError("O ZIP está vazio.")

            # Pega o primeiro arquivo de texto
            text_file = None
            for name in names:
                if name.lower().endswith(('.txt', '.csv', '.tsv')):
                    text_file = name
                    break

            if not text_file:
                raise ValueError("Nenhum arquivo de texto encontrado no ZIP.")

            with zf.open(text_file) as f:
                content = f.read().decode('utf-8', errors='replace')

            # Salva temporariamente
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as tmp:
                tmp.write(content)
                tmp_path = tmp.name

            df = _parse_23andme_file(tmp_path)
            os.unlink(tmp_path)
            detected_format = "zip"
            source = os.path.basename(text_file)

    # Verifica se é GZ
    elif path.lower().endswith('.gz'):
        import gzip
        with gzip.open(path, 'rt', encoding='utf-8', errors='replace') as f:
            content = f.read()

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        df = _parse_23andme_file(tmp_path)
        os.unlink(tmp_path)
        detected_format = "gz"
        source = os.path.basename(path)

    # Arquivo normal
    else:
        df = _parse_23andme_file(path)
        detected_format = "txt"
        source = os.path.basename(path)

    # Estatísticas
    n_snps = len(df)
    n_autosomal = len(df[df["chromosome"].isin(AUTOSOMAL_CHROMOSOMES)])

    if n_snps == 0:
        raise ValueError("Nenhum SNP válido encontrado no arquivo.")

    return ParseResult(
        df=df[["rsid", "chromosome", "position", "allele1", "allele2", "genotype"]],
        detected_format=detected_format,
        detected_build=detected_build,
        source=source,
        n_snps=n_snps,
        warnings=warnings,
    )


def filter_autosomal(df: pd.DataFrame) -> pd.DataFrame:
    """Remove cromossomos não autossômicos."""
    return df[df["chromosome"].isin(AUTOSOMAL_CHROMOSOMES)].copy()


def count_missing(df: pd.DataFrame) -> int:
    """Conta genótipos ausentes."""
    return int((df["allele1"] == "-").sum() + (df["allele2"] == "-").sum())


__all__ = [
    "parse_dna_file",
    "filter_autosomal",
    "count_missing",
    "ParseResult",
    "AUTOSOMAL_CHROMOSOMES",
]