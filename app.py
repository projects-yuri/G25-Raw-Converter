"""Aplicação Streamlit para o G25 Converter.

Interface para upload de arquivos RAW DNA, conversão para coordenadas Global25,
exibição de resultados e download das coordenadas.
"""

from __future__ import annotations

import os
import tempfile
import zipfile

import streamlit as st

from src.converter import G25Converter
from src.parser import parse_dna_file
from src.export import to_dataframe


# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="G25 Converter",
    page_icon="🧬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.title("🧬 G25 Converter")
st.markdown(
    """
Convert your raw DNA into Global25 coordinates.

* **Supported formats**: TXT, CSV, TSV, GZ, CSV.GZ, ZIP, VCF, VCF.GZ
* **Supported sources**: 23andMe, AncestryDNA, MyHeritage, FamilyTreeDNA, Genera, MeuDNA, Ethnos, Living DNA
* **Genome builds**: Detects or allows selection of GRCh37/hg19 or GRCh38/hg38
* **Output**: Scaled (Global25) and Unscaled (estimated) coordinates, plus quality metrics
* **Privacy**: Files are processed temporarily and deleted after conversion
"""
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

st.sidebar.header("⚙️ Configurações")

uploaded_file = st.sidebar.file_uploader(
    "📤 Envie seu arquivo RAW DNA",
    type=["txt", "csv", "tsv", "gz", "zip"],
    accept_multiple_files=False,
)

# ---------------------------------------------------------------------------
# Main logic
# ---------------------------------------------------------------------------

if uploaded_file is not None:
    # Salva upload em arquivo temporário (mantido enquanto o script rodar)
    suffix = os.path.splitext(uploaded_file.name)[1] or ".tmp"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        tmp_path = tmp.name

    # Detecta formato automaticamente e mostra informações básicas
    try:
        parsed = parse_dna_file(tmp_path)
    except Exception as e:
        st.error(f"❌ Erro ao analisar o arquivo: {e}")
        os.unlink(tmp_path)
        st.stop()

    st.subheader(f"📄 {parsed.source}")
    st.write(f"**Formato detectado:** {parsed.detected_format}")
    st.write(f"**SNPs totais:** {parsed.n_snps}")
    st.write(f"**SNPs autossômicos:** {parsed.n_snps_autosomal}")

    # Detecção de build genômico (heurística — usuário pode sobrescrever)
    selected_build = st.sidebar.selectbox(
        "🧬 Selecione o build genômico (se conhecido)",
        options=["", "GRCh37", "GRCh38"],
        index=0,
        placeholder="Se desconhecido, deixe em branco",
    )
    genome_build = selected_build if selected_build else None

    if parsed.warnings:
        for w in parsed.warnings:
            st.warning(w)

    # Nome da amostra
    sample_name = st.text_input("🧪 Nome da amostra", value="Amostra 1")

    # Botão de conversão
    if st.button("🔄 Converter DNA"):
        with st.spinner("🔄 Convertendo DNA..."):
            try:
                result = G25Converter().convert(
                    file_path=tmp_path,
                    sample_name=sample_name,
                    genome_build=genome_build,
                )
            except Exception as exc:
                st.error(f"❌ Erro durante a conversão: {exc}")
                os.unlink(tmp_path)
                st.stop()
            finally:
                # Apaga o arquivo temporário só depois de tudo
                os.unlink(tmp_path)

        # -------------------------------------------------------------------
        # Exibe resultados
        # -------------------------------------------------------------------
        st.subheader("📊 Resultados da Conversão")
        st.write(f"**SNPs totais:** {result.n_snps_total}")
        st.write(f"**SNPs autossômicos:** {result.n_snps_autosomal}")
        st.write(f"**SNPs usados:** {result.n_snps_used}")
        st.write(f"**SNPs ausentes:** {result.n_missing}")
        if result.coverage is not None:
            st.write(f"**Cobertura genética:** {result.coverage:.1%}")

        # Qualidade
        if result.quality:
            st.subheader("🔬 Qualidade dos Dados")
            st.write(f"- SNPs ambíguos: {result.quality['n_ambiguous']}")
            st.write(f"- SNPs ausentes: {result.quality['n_missing']}")
            st.write(f"- SNPs completos: {result.quality['n_complete']}")

        # Conversão Global25
        st.subheader("🧭 Conversão Global25")
        if result.conversion_valid:
            st.success("✅ Conversão Global25 concluída com sucesso!")
            st.write(f"**Tipo:** {result.g25_type}")
            st.write(f"**Modelo usado:** {result.model}")
            st.write(f"**Motivo:** {result.conversion_reason}")

            st.subheader("📈 Coordenadas Global25")
            cols = st.columns(5)
            for i, pc in enumerate([f"PC{i+1}" for i in range(25)]):
                with cols[i % 5]:
                    st.metric(label=pc, value=f"{result.scaled[0, i]:.4f}")

            # Download
            st.subheader("💾 Download")
            scaled_df = to_dataframe(result.scaled, [result.sample_name])

            # Converte DataFrame para string TSV e CSV para download
            tsv_content = scaled_df.to_csv(sep="\t", index=False)
            csv_content = scaled_df.to_csv(index=False)

            st.download_button(
                label="📄 Download TXT (TSV)",
                data=tsv_content.encode("utf-8"),
                file_name="global25_scaled.txt",
                mime="text/tab-separated-values",
            )

            st.download_button(
                label="📄 Download CSV",
                data=csv_content.encode("utf-8"),
                file_name="global25_scaled.csv",
                mime="text/csv",
            )
        else:
            st.warning("⚠️ Conversão Global25 não concluída. Verifique os parâmetros de referência.")
            st.write("**Motivo:**")
            st.write(result.conversion_reason)

else:
    st.info("👈 Faça upload de um arquivo RAW DNA para começar.")

# ---------------------------------------------------------------------------
# Rodapé
# ---------------------------------------------------------------------------
st.markdown(
    """
*Este é um protótipo científico. Para uso em produção, adicione parâmetros de referência Global25 verificados e valide o algoritmo conforme descrito na documentação.*
*© 2026 G25 Converter – Projeto educacional e de pesquisa.*
"""
)