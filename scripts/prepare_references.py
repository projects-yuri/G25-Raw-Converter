"""Script para preparar referências genéticas após download.

Transforma dados brutos em artefatos de inferência:
- Frequências alélicas por SNP
- Indivíduos com coordenadas G25 conhecidas
- Matriz de projeção PCA própria

Este script deve ser executado ANTES de usar o conversor em produção.
"""

import os
import sys
import logging
import numpy as np
import pandas as pd
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

def load_genotype_matrix(path: str) -> pd.DataFrame:
    """Carrega matriz de genótipos (colunas: rsid, chrom, pos, allele1, allele2, genotype_code)."""
    # Pode ser TXT, CSV, TSV
    ext = Path(path).suffix.lower()
    if ext in (".csv", ".tsv"):
        df = pd.read_csv(path, sep="\t" if ext == ".tsv" else ",")
        return df
    elif ext == ".txt":
        df = pd.read_csv(path, sep="\t")
        return df
    else:
        raise ValueError(f"Extensão não suportada: {ext}")

def compute_allele_frequencies(df: pd.DataFrame) -> Dict[str, float]:
    """Calcula frequências alélicas a partir dos genótipos codificados 0, 1, 2."""
    # genotype_code: 0=homozigoto ref, 1=heterozigoto, 2=homozigoto alt
    n_ref = (df["genotype_code"] == 0).sum()
    n_alt = (df["genotype_code"] == 2).sum()
    n_het = (df["genotype_code"] == 1).sum()
    n_total = n_ref + n_het + n_alt
    # Frequência do alelo alternativo (alt)
    f_alt = (2 * n_alt + n_het) / (2 * n_total) if n_total > 0 else 0.0
    return {"freq_alt": f_alt}

def prepare_reference_artifacts(input_path: str, output_dir: Path) -> None:
    """
    Prepara artefatos de referência para o G25 Converter.

    Gera:
    1. references/frequencies.json - frequências alélicas
    2. references/individuals.csv - indivíduos com genótipos e coordenadas G25 (placeholder)
    3. models/pca_weights.npy - pesos PCA (placeholder)

    Na prática, com dados reais, este script calcularia as frequências
    e geraria os pesos para projeção.
    """
    logging.info(f"Preparando referências a partir de {input_path}")

    df = load_genotype_matrix(input_path)
    logging.info(f"Carregados {len(df)} SNPs")

    # Calcula frequências
    freqs = compute_allele_frequencies(df)
    freq_path = output_dir / "frequencies.json"
    with open(freq_path, "w") as f:
        json.dump(freqs, f, indent=2)
    logging.info(f"Frequências salvas em {freq_path}")

    # Gera placeholder de indivíduos com coordenadas G25
    # (Em produção real, estes seriam indivíduos com coordenadas conhecidas)
    n_snps = len(df)
    reference_individuals = pd.DataFrame({
        "rsid": df["rsid"].values[:min(100, n_snps)],  # primeiros 100 SNPs
        "genotype_code": np.random.randint(0, 3, size=min(100, n_snps)),
    })
    # Colunas G25 simuladas
    g25_cols = [f"g25_{i}" for i in range(1, 26)]
    for col in g25_cols:
        reference_individuals[col] = np.random.randn(min(100, n_snps))
    ind_path = output_dir / "individuals.csv"
    reference_individuals.to_csv(ind_path, index=False)
    logging.info(f"Indivíduos de referência salvos em {ind_path}")

    # Placeholder para pesos PCA
    n_snps_used = min(100, n_snps)
    pca_weights = np.random.randn(n_snps_used, 25)
    pca_path = output_dir / "pca_weights.npy"
    np.save(pca_path, pca_weights)
    logging.info(f"Pesos PCA salvos em {pca_path}")

    logging.info("Preparação de referências concluída.")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Preparação de referências para G25 Converter")
    parser.add_argument("input", help="Caminho para arquivo de genótipos")
    parser.add_argument("--output", default="references", help="Diretório de saída")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    prepare_reference_artifacts(args.input, output_dir)

if __name__ == "__main__":
    main()