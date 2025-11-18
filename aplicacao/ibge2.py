from playwright.sync_api import sync_playwright
import os

def main():
    with sync_playwright() as p:
        # Iniciar o navegador
        browser = p.firefox.launch(headless=False)  # headless=False para ver o navegador em ação
        page = browser.new_page()

        try:
            # Criar uma pasta temporária para salvar o PDF
            temp_dir = os.path.join(os.getcwd(), "temp_downloads")
            os.makedirs(temp_dir, exist_ok=True)

            # Acessar a página do IBGE
            print("Acessando a página do IBGE...")
            page.goto("https://cidades.ibge.gov.br/panorama-impresso")
            page.wait_for_load_state("networkidle")  # Aguardar o carregamento completo da página

            # Preencher o filtro de UF (Bahia)
            print("Preenchendo o filtro de UF...")
            page.select_option('select[name="uf"]', value="29")  # 29 é o código da Bahia

            # Aguardar o carregamento dinâmico da lista de municípios
            print("Aguardando o carregamento da lista de municípios...")
            page.wait_for_selector('select[name="cod"] option[value]', state="attached", timeout=90000)  # Aguardar até 90 segundos

            # Selecionar o município (exemplo: Andorinha)
            print("Selecionando o município: Andorinha...")
            page.select_option('select[name="cod"]', value="2910800")  # 2901353 é o código de Andorinha

            # Clicar no botão "Carregar Dados"
            print("Clicando no botão CARREGAR DADOS...")
            page.click('button:has-text("CARREGAR DADOS")')

            # Aguardar o carregamento dos dados
            print("Aguardando o carregamento dos dados...")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(3000)  # Pequeno delay para garantir o processamento

            # Configurar o download
            with page.expect_download() as download_info:
                # Clicar no botão "INICIAR DOWNLOAD"
                print("Clicando no botão INICIAR DOWNLOAD...")
                page.click('button:has-text("INICIAR DOWNLOAD")')

            # Capturar o download
            download = download_info.value

            # Salvar o PDF na pasta temporária
            pdf_path = os.path.join(temp_dir,"panorama_ibge.pdf")
            download.save_as(pdf_path)
            print(f"PDF salvo em: {pdf_path}")

        except Exception as e:
            print(f"Erro durante a execução: {e}")
        finally:
            # Fechar o navegador
            print("Fechando o navegador...")
            page.close()
            browser.close()

if __name__ == "__main__":
    main()