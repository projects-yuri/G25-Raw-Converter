"""Teste específico para o formato 23andMe."""

import tempfile
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.parser import parse_dna_file

# Cria um arquivo de teste no formato 23andMe
test_content = """# This is a sample 23andMe raw DNA data file
# genotype data - checksum: Internal Use Only
# dataset generation date: 01JAN2024
# rsid	chromosome	position	genotype
rs1234567	1	12345	AG
rs2345678	1	23456	GG
rs3456789	2	34567	AA
rs4567890	2	45678	CT
rs5678901	3	56789	TT
rs6789012	3	67890	AC
rs7890123	4	78901	GG
rs8901234	4	89012	AA
rs9012345	5	90123	CT
rs0123456	5	12345	GG
rs1111111	6	11111	AA
rs2222222	6	22222	AG
rs3333333	7	33333	TT
rs4444444	7	44444	GG
rs5555555	8	55555	AC
rs6666666	8	66666	AA
rs7777777	9	77777	CT
rs8888888	9	88888	GG
rs9999999	10	99999	AA
rs0000000	10	10101	TT
"""

def test_23andme_parser():
    """Testa o parser com um arquivo 23andMe de exemplo."""

    # Cria arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_content)
        temp_path = f.name

    try:
        print("🧪 Testando parser com arquivo 23andMe de exemplo...")
        print(f"\nConteúdo do teste:")
        print("-" * 40)
        print(test_content[:500])  # Primeiras 500 chars
        print("-" * 40)

        # Tenta o parsing
        result = parse_dna_file(temp_path)

        print(f"\n✅ Parser funcionou!")
        print(f"  Formato detectado: {result.detected_format}")
        print(f"  SNPs totais: {result.n_snps}")
        print(f"  SNPs autossômicos: {len(result.df[result.df['chromosome'].isin([str(i) for i in range(1,23)]])}")
        print(f"  Build detectado: {result.detected_build}")

        print(f"\n  Primeiras linhas do DataFrame:")
        print(result.df.head())

    except Exception as e:
        print(f"\n❌ Erro no parser: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Remove arquivo temporário
        os.unlink(temp_path)

if __name__ == "__main__":
    test_23andme_parser()