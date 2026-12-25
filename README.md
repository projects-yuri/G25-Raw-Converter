# G25 Converter

Conversor de coordenadas Global25 (G25) a partir de dados genéticos brutos (RAW DNA).

## Aviso científico importante

Este projeto é um esqueleto de implementação científica. **Os dados de referência Global25 (painel de SNPs, frequências alélicas, componentes principais e fatores de escala) não estão incluídos neste repositório**, pois não são distribuídos livremente com licença compatível e não foram adquiridos pelo usuário.

Antes de utilizar o conversor em produção, você deve:

1. Adquirir os parâmetros originais do Global25 (ou um conjunto suficiente de indivíduos com genótipos brutos e coordenadas G25 conhecidas, pareadas).
2. Colocar os artefatos preparados em `g25-converter/models/` e `g25-converter/references/`.
3. Executar `scripts/prepare_references.py` para gerar os artefatos de inferência.
4. Revisar `docs/methodology.md`, `docs/sources.md` e `docs/validation.md`.

Até que esses dados estejam disponíveis, a aplicação roda em **modo de validação limitada**: processa o arquivo do usuário, calcula cobertura e qualidade, mas informa explicitamente que a conversão Global25 não pode ser realizada sem os parâmetros de referência.

Não simule conversões. Não invente coordenadas.

## Estrutura

```
g25-converter/
├── app.py                 # Interface Streamlit
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── config.toml
├── src/
│   ├── parser.py          # Parser universal de arquivos RAW DNA
│   ├── harmonization.py   # Harmonização de alelos e strand
│   ├── quality_control.py # Controle de qualidade
│   ├── genome_build.py    # Detecção/conversão de build genômico
│   ├── projection.py      # Projeção PCA / reconstrução do espaço G25
│   ├── scaling.py         # Coordenadas Scaled e Unscaled
│   ├── validation.py      # Validação científica (MAE, RMSE, R², etc.)
│   ├── converter.py       # Orquestrador da conversão
│   └── export.py          # Exportação TXT/CSV
├── scripts/
│   ├── download_references.py
│   ├── prepare_references.py
│   ├── train_model.py
│   └── evaluate_model.py
├── models/                # Artefatos de inferência (gerados offline)
├── references/            # Dados de referência públicos
├── tests/                 # Testes automatizados (pytest)
└── docs/
    ├── methodology.md
    ├── sources.md
    └── validation.md
```

## Tecnologias

Python, Streamlit, NumPy, Pandas, SciPy, Scikit-learn, Joblib, PyArrow, Plotly, Pytest.

## Executar localmente

```bash
cd g25-converter
pip install -r requirements.txt
streamlit run app.py
```

## Hospedagem

Destinado ao Streamlit Community Cloud (repositório GitHub público). Não publicar dados genéticos pessoais no repositório.

## Licença

Consulte `docs/sources.md` para as licenças das referências externas utilizadas.