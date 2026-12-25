"""Script de diagnóstico para identificar problemas no parser."""

import sys
import os

# Adiciona o diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.parser import parse_dna_file, _parse_23andme_like, _normalize_chromosome

def diagnose_file(file_path: str):
    """Diagnostica um arquivo RAW DNA."""

    print("=" * 60)
    print("DIAGNÓSTICO DO PARSER")
    print("=" * 60)
    print(f"\nArquivo: {file_path}")
    print(f"Tamanho: {os.path.getsize(file_path) / (1024*1024):.2f} MB")

    # Tenta ler as primeiras linhas
    try:
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()[:50]

        print(f"\n📄 Primeiras 50 linhas do arquivo:")
        for i, line in enumerate(lines[:20], 1):
            print(f"  {i:2d}: {line.rstrip()}")

        # Testa o parsing manual
        print("\n🔍 Testando parsing manual (_parse_23andme_like):")
        df = _parse_23andme_like(lines, file_path)
        print(f"  SNPs encontrados: {len(df)}")

        if len(df) > 0:
            print(f"\n  Primeiras 5 linhas parseadas:")
            print(df.head())

            print(f"\n  Estatísticas:")
            print(f"    Cromossomos únicos: {df['chromosome'].nunique()}")
            print(f"    Range de posições: {df['position'].min()} - {df['position'].max()}")
        else:
            print("  ⚠️ Nenhum SNP parseado!")
            print("  Possíveis causas:")
            print("    - Formato não reconhecido")
            print("    - Cabeçalho muito longo")
            print("    - Separadores diferentes")

        # Testa o parse completo
        print("\n🔄 Testando parse_dna_file completo:")
        try:
            result = parse_dna_file(file_path)
            print(f"  ✅ Sucesso!")
            print(f"  Formato detectado: {result.detected_format}")
            print(f"  SNPs totais: {result.n_snps}")
            print(f"  Build detectado: {result.detected_build}")
        except Exception as e:
            print(f"  ❌ Erro: {e}")

    except Exception as e:
        print(f"\n❌ Erro ao ler o arquivo: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python diagnose_parser.py <caminho_do_arquivo>")
        print("Exemplo: python diagnose_parser.py '23andme (1).txt'")
        sys.exit(1)

    file_path = sys.argv[1]
    if not os.path.exists(file_path):
        print(f"❌ Arquivo não encontrado: {file_path}")
        sys.exit(1)

    diagnose_file(file_path)