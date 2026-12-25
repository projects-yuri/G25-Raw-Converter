# Metodologia Científica — G25 Converter

## Objetivo

Converter dados genéticos brutos (RAW DNA) em coordenadas Global25 (G25) de forma científica, reproduzível e transparente.

## Abordagens investigadas

### Método A — Projeção PCA direta

Utiliza os parâmetros originais do Global25 (painel de SNPs, frequências alélicas de referência, componentes principais originais e fatores de escala). Este método só pode ser aplicado quando tais parâmetros estão realmente disponíveis.

Fluxo:

1. Identificação do painel original de SNPs.
2. Harmonização de alelos (controle de strand flip, SNPs ambíguos A/T e C/G).
3. Codificação dos genótipos em dosagens 0, 1 e 2.
4. Aplicação das frequências alélicas de referência.
5. Centralização e normalização dos genótipos.
6. Projeção da amostra nos 25 componentes principais originais.
7. Aplicação da escala correspondente.
8. Exportação das coordenadas no formato `Nome,PC1,...,PC25`.

### Método B — Reconstrução aproximada do espaço Global25

Quando os parâmetros originais não estão disponíveis:

1. Construção de um painel genético de referência diversificado.
2. Encontrar indivíduos com genótipos brutos e coordenadas G25 correspondentes.
3. Harmonização de SNPs entre referências.
4. Construção de um PCA genético próprio.
5. Aprendizado da transformação entre o PCA próprio e o espaço Global25 (regressão linear multivariada, Ridge, Orthogonal Procrustes).
6. Validação da transformação com indivíduos independentes.

## Qualidade e controle de qualidade (QC)

O pipeline implementa:

- Identificação de rsIDs.
- Harmonização de cromossomos.
- Normalização dos genótipos.
- Identificação de alelos de referência e alternativos.
- Controle de strand flip.
- Tratamento de SNPs ambíguos A/T e C/G.
- Remoção de SNPs duplicados.
- Tratamento de genótipos ausentes.
- Filtragem de cromossomos não autossômicos.
- Controle de qualidade e cobertura.
- Compatibilidade entre diferentes chips genéticos.
- Interseção com o painel de referência.
- Correção de diferenças de cobertura.

Genótipos ausentes NÃO são tratados como homozigotos de referência.

## Global25 Scaled e Unscaled

- **Unscaled**: coordenadas da projeção PCA crua (em unidades de desvio padrão).
- **Scaled**: Unscaled multiplicado por fator de escala documentado e estimado a partir de indivíduos pareados.

O resultado final contém exatamente 25 valores numéricos por indivíduo, com precisão decimal adequada (4 casas decimais exibidas na interface).

Resultados aproximados são identificados claramente como **"Estimated Global25"**.

## Limitações científicas atuais

1. Os parâmetros originais do Global25 (painel de SNPs, frequências, componentes principais e fatores de escala) **não estão incluídos** neste repositório e não são distribuídos com licença compatível.
2. Sem esses parâmetros, a aplicação roda em modo de validação limitada: processa o arquivo, calcula cobertura e qualidade, mas **não produz coordenadas Global25 válidas**.
3. A detecção de build genômico (GRCh37/hg19 vs GRCh38/hg38) é heurística quando não há evidência explícita.
4. Não são usadas APIs de inteligência artificial para calcular coordenadas genéticas.

## Reproduzibilidade

Todo o processamento é determinístico (semente fixa 42 onde aplicável) e roda exclusivamente em CPU. Não há dependência de GPU.