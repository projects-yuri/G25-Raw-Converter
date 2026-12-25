# Validação Científica — G25 Converter

## Métricas implementadas

O módulo `src/validation.py` calcula:

- **MAE** (Erro Médio Absoluto) por componente
- **RMSE** (Erro Quadrático Médio Raiz) por componente
- **R²** por componente
- **Distância euclidiana** entre coordenadas verdadeiras e estimadas
- **Correlação** de Pearson por componente
- **Erro médio por população**
- **Erro por quantidade de SNPs disponíveis**
- **Validação cruzada** K-fold
- **Leave-One-Population-Out**

## Critérios mínimos de qualidade

Estabelecer critérios mínimos com base nos resultados reais da validação:

1. MAE médio por componente abaixo de um limiar definido empiricamente após validação com dados reais.
2. R² médio por componente acima de um limiar definido.
3. Distância euclidiana mediana aceitável.
4. Cobertura genética mínima (ex.: > 90% de SNPs autossômicos utilizados).

## Princípios de validação

- Evitar vazamento de dados entre treinamento e validação.
- Separar indivíduos relacionados geneticamente entre os conjuntos.
- Simular diferentes coberturas de SNPs para avaliar robustez.
- Não declarar porcentagem de precisão sem fundamentação estatística.

## Estado atual

A aplicação está em **modo de validação limitada** pois os parâmetros de referência Global25 não estão disponíveis. Quando os dados forem adicionados, executar:

```bash
python scripts/evaluate_model.py
```

e revisar o relatório gerado em `reports/validation_report.json`.