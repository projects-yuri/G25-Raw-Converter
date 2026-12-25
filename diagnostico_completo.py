#!/usr/bin/env python3
"""
Ferramenta de diagnóstico completo para arquivos RAW DNA.
Este script ajuda a identificar problemas no formato do arquivo.
"""

import sys
import os

def diagnosticar_arquivo(caminho_arquivo):
    """Diagnostica um arquivo RAW DNA e mostra o que está acontecendo."""

    print("=" * 80)
    print("DIAGNÓSTICO COMPLETO DO ARQUIVO RAW DNA")
    print("=" * 80)
    print(f"\n📁 Arquivo: {caminho_arquivo}")

    if not os.path.exists(caminho_arquivo):
        print(f"\n❌ ERRO: Arquivo não encontrado!")
        return False

    tamanho = os.path.getsize(caminho_arquivo)
    print(f"📊 Tamanho: {tamanho:,} bytes ({tamanho / (1024*1024):.2f} MB)")

    # Tenta ler o arquivo
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8', errors='replace') as f:
            linhas = f.readlines()
    except Exception as e:
        print(f"\n❌ ERRO ao ler o arquivo: {e}")
        return False

    print(f"\n📄 Total de linhas: {len(linhas):,}")

    # Mostra as primeiras 30 linhas
    print("\n" + "=" * 80)
    print("PRIMEIRAS 30 LINHAS DO ARQUIVO:")
    print("=" * 80)
    for i, linha in enumerate(linhas[:30], 1):
        # Mostra a linha com caracteres especiais visíveis
        linha_visivel = linha.rstrip().replace('\t', '<TAB>')
        print(f"{i:3d}: {linha_visivel[:100]}")

    # Analisa o formato
    print("\n" + "=" * 80)
    print("ANÁLISE DO FORMATO:")
    print("=" * 80)

    # Conta linhas de comentário
    linhas_comentario = sum(1 for l in linhas if l.strip().startswith('#'))
    print(f"\n💬 Linhas de comentário (começam com #): {linhas_comentario:,}")

    # Conta linhas vazias
    linhas_vazias = sum(1 for l in linhas if not l.strip())
    print(f"⭕ Linhas vazias: {linhas_vazias:,}")

    # Procura por linhas de dados (não vazias, não comentário)
    linhas_dados = [l for l in linhas if l.strip() and not l.strip().startswith('#')]
    print(f"📊 Linhas de dados (não vazias, não comentário): {len(linhas_dados):,}")

    if linhas_dados:
        print(f"\n📋 Exemplo de linha de dados:")
        print(f"   '{linhas_dados[0].strip()[:100]}'")

        # Analisa a primeira linha de dados
        primeira_linha = linhas_dados[0].strip()

        # Detecta separador
        if '\t' in primeira_linha:
            print(f"\n🔧 Separador detectado: TAB (\\t)")
            partes = primeira_linha.split('\t')
        elif ',' in primeira_linha:
            print(f"\n🔧 Separador detectado: VÍRGULA (,)")
            partes = primeira_linha.split(',')
        else:
            print(f"\n🔧 Separador detectado: ESPAÇO")
            partes = primeira_linha.split()

        print(f"📊 Número de colunas: {len(partes)}")
        print(f"📋 Conteúdo das colunas:")
        for i, parte in enumerate(partes[:6], 1):
            print(f"   Coluna {i}: '{parte.strip()[:50]}'")

        # Verifica se parece ser um formato 23andMe
        if len(partes) >= 4:
            print(f"\n✅ Formato parece ser compatível com 23andMe/AncestryDNA:")
            print(f"   Coluna 1 (rsid): {partes[0].strip()}")
            print(f"   Coluna 2 (chromosome): {partes[1].strip()}")
            print(f"   Coluna 3 (position): {partes[2].strip()}")
            print(f"   Coluna 4 (genotype): {partes[3].strip()}")

            # Tenta validar
            try:
                chrom = partes[1].strip()
                pos = int(partes[2].strip())
                genotype = partes[3].strip()

                print(f"\n🔍 Validação:")
                print(f"   Cromossomo '{chrom}': {'✅ Válido' if chrom in [str(i) for i in range(1,23)] + ['X', 'Y', 'MT'] else '❌ Inválido'}")
                print(f"   Posição {pos}: {'✅ Válido' if pos > 0 else '❌ Inválido'}")
                print(f"   Genótipo '{genotype}': {'✅ Válido' if len(genotype) >= 2 else '❌ Muito curto'}")

            except Exception as e:
                print(f"\n❌ Erro na validação: {e}")

    # Verifica se há um cabeçalho
    print("\n" + "=" * 80)
    print("PROCURA POR CABEÇALHO:")
    print("=" * 80)

    for i, linha in enumerate(linhas[:50], 1):
        linha_lower = linha.lower()
        if 'rsid' in linha_lower or 'chromosome' in linha_lower or 'position' in linha_lower:
            print(f"\n✅ Possível cabeçalho encontrado na linha {i}:")
            print(f"   '{linha.strip()[:100]}'")
            break
    else:
        print("\n⚠️  Nenhum cabeçalho óbvio encontrado nas primeiras 50 linhas")

    print("\n" + "=" * 80)
    print("RESUMO E RECOMENDAÇÕES:")
    print("=" * 80)

    if len(linhas_dados) == 0:
        print("\n❌ PROBLEMA: Nenhuma linha de dados encontrada!")
        print("\nPossíveis causas:")
        print("1. O arquivo está completamente vazio ou só contém comentários")
        print("2. O arquivo está em um formato não suportado")
        print("3. O arquivo está corrompido")
    elif len(partes) < 4:
        print(f"\n⚠️  PROBLEMA: Linhas de dados têm apenas {len(partes)} colunas (esperado: 4+)")
        print("\nFormato esperado: rsid<TAB>chromosome<TAB>position<TAB>genotype")
    else:
        print("\n✅ O arquivo parece estar em um formato válido!")
        print("\nSe o parser ainda estiver falhando, pode ser:")
        print("1. Problema de encoding")
        print("2. Validação muito estrita no parser")
        print("3. Caracteres especiais no arquivo")

    print("\n" + "=" * 80)
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python diagnostico_completo.py <caminho_do_arquivo>")
        print("Exemplo: python diagnostico_completo.py '23andme (1).txt'")
        sys.exit(1)

    caminho = sys.argv[1]
    diagnosticar_arquivo(caminho)