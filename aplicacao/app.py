import os
import streamlit as st
from playwright.sync_api import sync_playwright

# Função para executar o Playwright e baixar o PDF
def baixar_pdf(cod_uf, cod_municipio):
    with sync_playwright() as p:
        # Iniciar o navegador
        browser = p.chromium.launch(headless=True)  # headless=True para rodar em segundo plano
        page = browser.new_page()

        try:
            # Criar uma pasta temporária para salvar o PDF
            temp_dir = os.path.join(os.getcwd(), "temp_downloads")
            os.makedirs(temp_dir, exist_ok=True)

            # Acessar a página do IBGE
            page.goto("https://cidades.ibge.gov.br/panorama-impresso")
            page.wait_for_load_state("networkidle")  # Aguardar o carregamento completo da página

            # Preencher o filtro de UF
            page.select_option('select[name="uf"]', value=cod_uf)

            # Aguardar o carregamento dinâmico da lista de municípios
            page.wait_for_selector('select[name="cod"] option[value]', state="attached", timeout=90000)

            # Selecionar o município
            page.select_option('select[name="cod"]', value=cod_municipio)

            # Clicar no botão "Carregar Dados"
            page.click('button:has-text("CARREGAR DADOS")')

            # Aguardar o carregamento dos dados
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(3000)  # Pequeno delay para garantir o processamento

            # Configurar o download
            with page.expect_download() as download_info:
                # Clicar no botão "INICIAR DOWNLOAD"
                page.click('button:has-text("INICIAR DOWNLOAD")')

            # Capturar o download
            download = download_info.value

            # Salvar o PDF na pasta temporária
            pdf_path = os.path.join(temp_dir, f"panorama_{cod_municipio}.pdf")
            download.save_as(pdf_path)

            return pdf_path

        except Exception as e:
            st.error(f"Erro durante a execução: {e}")
            return None

        finally:
            # Fechar o navegador
            page.close()
            browser.close()

# Interface Streamlit
def main():
    st.title("Extração de PDF do IBGE")
    st.write("Selecione a UF e o município para baixar o PDF.")

    # Dicionário de UFs e municípios (código: nome)
    ufs = {
        "29": "Bahia",
        "35": "São Paulo",
        "33": "Rio de Janeiro",
        # Adicione outras UFs conforme necessário
    }

    municipios_por_uf = {
        "29": {"2901353": "Andorinha", "2927408": "Salvador", "2910800": "Feira de Santana"},
        "35": {"3550308": "São Paulo", "3509502": "Campinas", "3548500": "Santos"},
        "33": {"3304557": "Rio de Janeiro", "3303302": "Niterói", "3303500": "Nova Iguaçu"},
        # Adicione outros municípios conforme necessário
    }

    # Selecionar UF
    uf_selecionada = st.selectbox("Selecione a UF:", list(ufs.keys()), format_func=lambda x: ufs[x])

    # Selecionar município com base na UF escolhida
    municipio_selecionado = st.selectbox(
        "Selecione o município:",
        list(municipios_por_uf[uf_selecionada].keys()),
        format_func=lambda x: municipios_por_uf[uf_selecionada][x],
    )

    # Botão para iniciar o processo
    if st.button("Baixar PDF"):
        st.write(f"Processando: {municipios_por_uf[uf_selecionada][municipio_selecionado]}, {ufs[uf_selecionada]}...")

        # Executar o Playwright para baixar o PDF
        caminho_pdf = baixar_pdf(uf_selecionada, municipio_selecionado)

        if caminho_pdf:
            st.success("Download concluído com sucesso!")
            st.write(f"O PDF foi salvo em: {caminho_pdf}")

            # Exibir link para download do PDF
            with open(caminho_pdf, "rb") as pdf_file:
                st.download_button(
                    label="Clique aqui para baixar o PDF",
                    data=pdf_file,
                    file_name=f"panorama_{municipios_por_uf[uf_selecionada][municipio_selecionado]}.pdf",
                    mime="application/pdf",
                )
        else:
            st.error("Ocorreu um erro durante o download.")

# Executar a interface
if __name__ == "__main__":
    main()