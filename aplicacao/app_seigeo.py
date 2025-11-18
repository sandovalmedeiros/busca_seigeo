import os
import streamlit as st
from playwright.sync_api import sync_playwright
import time

def acessar_seigeo(municipio):
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=False)  # Set to False for development/debugging
        page = browser.new_page()

        try:
            # Criar pasta temporária
            temp_dir = os.path.join(os.getcwd(), "temp_downloads")
            os.makedirs(temp_dir, exist_ok=True)

            # Acessar o portal SEI-GEO
            page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/pages/mapas")
            page.wait_for_load_state("networkidle")

            # Aguardar carregamento do mapa
            page.wait_for_selector('.esri-view-root', timeout=90000)

            # Abrir painel de camadas
            page.click('button[title="Camadas"]')
            page.wait_for_timeout(2000)

            # Pesquisar município
            page.click('.esri-search__input')
            page.fill('.esri-search__input', municipio)
            page.keyboard.press('Enter')
            page.wait_for_timeout(3000)

            # Aguardar resultados da pesquisa
            page.wait_for_selector('.esri-search-result')
            
            # Clicar no primeiro resultado
            page.click('.esri-search-result:first-child')
            page.wait_for_timeout(2000)

            # Configurar download do PDF
            with page.expect_download() as download_info:
                # Clicar no botão de download (ajuste o seletor conforme necessário)
                page.click('button:has-text("Download")')

            download = download_info.value
            pdf_path = os.path.join(temp_dir, f"seigeo_{municipio}.pdf")
            download.save_as(pdf_path)

            return pdf_path

        except Exception as e:
            st.error(f"Erro durante a execução: {e}")
            return None

        finally:
            page.close()
            browser.close()

def main():
    st.title("Consulta SEI-GEO Bahia")
    st.write("Selecione um município para visualizar suas informações.")

    # Lista de municípios da Bahia
    municipios_ba = {
        "Salvador": "2927408",
        "Feira de Santana": "2910800",
        "Vitória da Conquista": "2933307",
        # Adicione mais municípios conforme necessário
    }

    # Seleção do município
    municipio_selecionado = st.selectbox(
        "Selecione o município:",
        list(municipios_ba.keys())
    )

    if st.button("Buscar Informações"):
        st.write(f"Processando dados de {municipio_selecionado}...")
        
        caminho_pdf = acessar_seigeo(municipio_selecionado)

        if caminho_pdf:
            st.success("Dados obtidos com sucesso!")
            
            # Exibir link para download
            with open(caminho_pdf, "rb") as pdf_file:
                st.download_button(
                    label="Baixar PDF do relatório",
                    data=pdf_file,
                    file_name=f"seigeo_{municipio_selecionado}.pdf",
                    mime="application/pdf"
                )
        else:
            st.error("Não foi possível obter os dados do município.")

if __name__ == "__main__":
    main()