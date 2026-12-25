"""Testes para o módulo parser."""

import os
import tempfile

import pandas as pd

from src.parser import parse_dna_file, filter_autosomal, count_missing


def test_parse_23andme_like():
    """Testa parsing de formato 23andMe-like."""
    content = """# comment line
rs123456	1	100	AA
rs234567	2	200	AG
rs345678	X	300	GG
"""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
        f.write(content)
        path = f.name

    try:
        result = parse_dna_file(path)
        assert result.n_snps == 3
        assert "chr1" in result.df["chromosome"].values or "1" in result.df["chromosome"].values
        assert len(result.df) == 3
    finally:
        os.unlink(path)


def test_filter_autosomal():
    """Testa remoção de cromossomos não autossômicos."""
    df = pd.DataFrame({
        "rsid": ["rs1", "rs2", "rs3", "rs4"],
        "chromosome": ["1", "2", "X", "Y"],
        "position": [100, 200, 300, 400],
        "allele1": ["A", "A", "A", "A"],
        "allele2": ["A", "G", "G", "G"],
        "genotype": ["AA", "AG", "GG", "GG"],
    })
    result = filter_autosomal(df)
    assert len(result) == 2
    assert not set(result["chromosome"]).intersection({"X", "Y", "MT", "M"})


def test_count_missing():
    """Testa contagem de genótipos ausentes."""
    df = pd.DataFrame({
        "rsid": ["rs1", "rs2", "rs3"],
        "chromosome": ["1", "1", "1"],
        "position": [100, 200, 300],
        "allele1": ["A", "-", ""],
        "allele2": ["A", "-", ""],
        "genotype": ["AA", "--", ""],
    })
    missing = count_missing(df)
    assert missing == 2


def test_empty_file_raises():
    """Testa que arquivo vazio lança exceção."""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
        f.write("# apenas comentários\n")
        path = f.name

    try:
        try:
            parse_dna_file(path)
            assert False, "Deveria ter lançado ValueError"
        except ValueError:
            pass
    finally:
        os.unlink(path)


if __name__ == "__main__":
    test_parse_23andme_like()
    test_filter_autosomal()
    test_count_missing()
    test_empty_file_raises()
    print("Todos os testes do parser passaram!")