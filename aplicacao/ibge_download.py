from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        # Iniciar o navegador
        browser = p.chromium.launch(headless=False)  # headless=False para ver o navegador em ação
        page = browser.new_page()

        try:
            # Acessar a página do IBGE
            print("Acessando a página do IBGE...")
            page.goto("https://cidades.ibge.gov.br/panorama-impresso")
            page.wait_for_load_state("networkidle")  # Aguardar o carregamento completo da página

            # Selecionar a UF (Bahia)
            print("Selecionando a UF: Bahia...")
            page.select_option('select[name="uf"]', value="29")  # 29 é o código da Bahia

            # Aguardar o carregamento dinâmico do campo de município
            print("Aguardando o carregamento do campo de município...")
            page.wait_for_selector('select[name="municipio"]', state="attached", timeout=60000)  # Aguardar até 60 segundos

            # Selecionar o município (exemplo: Salvador)
            print("Selecionando o município: Salvador...")
            page.select_option('select[name="municipio"]', value="2927408")  # 2927408 é o código de Salvador

            #//*[@id="formSelect"]/button # CARREGAR DADOS

            #//*[@id="exportPDF"] # INICIAR DOWNLOAD
            
            # Clicar no botão "INICIAR DOWNLOAD"
            print("Clicando no botão INICIAR DOWNLOAD...")
            page.click('button:has-text("INICIAR DOWNLOAD")')

            # Aguardar o download (opcional: adicionar um tempo de espera)
            print("Aguardando o download...")
            page.wait_for_timeout(5000)  # Aguardar 5 segundos (ajuste conforme necessário)

            # Fechar o navegador
            print("Download concluído. Fechando o navegador...")
        except Exception as e:
            print(f"Erro durante a execução: {e}")
        finally:
            page.close()
            browser.close()

if __name__ == "__main__":
    main()