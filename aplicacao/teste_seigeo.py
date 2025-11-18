from playwright.sync_api import sync_playwright
import os
import time

class SeiGeoPortal:
    def __init__(self):
        self.download_dir = os.path.join(os.getcwd(), "seigeo_downloads")
        os.makedirs(self.download_dir, exist_ok=True)
        
    def run(self):
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            
            try:
                # Acessar página inicial
                self._access_initial_page(page)
                
                # Acessar aplicativo de mapas
                self._access_map_application(page)
                
                # Configurar interface do mapa
                self._setup_map_interface(page)
                
                # Loop principal para interação do usuário
                self._user_interaction_loop(page)
                
            except Exception as e:
                print(f"Erro durante execução: {e}")
            finally:
                browser.close()
    
    def _access_initial_page(self, page):
        print("Acessando portal SEI-GEO...")
        page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/pages/mapas")
        page.wait_for_load_state("networkidle")
        
    def _access_map_application(self, page):
        print("Acessando aplicativo de mapas...")
        page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore")
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('.esri-view-root', timeout=90000)
        
    def _setup_map_interface(self, page):
        # Aguardar e ativar controles do mapa
        print("Configurando interface do mapa...")
        page.wait_for_timeout(3000)
        
        # Ativar painel de camadas
        try:
            layer_button = page.locator('button[aria-label="Lista de Camadas"]').first
            layer_button.click()
            time.sleep(2)
            
            # Expandir todas as camadas
            layer_toggles = page.locator('.esri-layer-list__item-toggle').all()
            for toggle in layer_toggles:
                toggle.click()
                time.sleep(0.5)
        except Exception as e:
            print(f"Erro ao configurar camadas: {e}")
            
    def _search_municipality(self, page, municipality):
        print(f"Pesquisando município: {municipality}")
        try:
            # Ativar barra de pesquisa
            search_button = page.locator('button[aria-label="Pesquisar"]').first
            search_button.click()
            time.sleep(1)
            
            # Realizar pesquisa
            search_input = page.locator('.esri-search__input').first
            search_input.fill(municipality)
            page.keyboard.press('Enter')
            time.sleep(2)
            
            # Selecionar resultado
            result = page.locator('.esri-search-result').first
            result.click()
            time.sleep(2)
            
            return True
        except Exception as e:
            print(f"Erro na pesquisa: {e}")
            return False
            
    def _download_pdf(self, page, municipality):
        try:
            with page.expect_download(timeout=30000) as download_info:
                download_button = page.locator('button:has-text("Download")').first
                download_button.click()
              
            download = download_info.value
            pdf_path = os.path.join(self.download_dir, f"{municipality}.pdf")
            download.save_as(pdf_path)
            print(f"PDF salvo em: {pdf_path}")
            return True
        except Exception as e:
            print(f"Erro ao baixar PDF: {e}")
            return False
            
    def _user_interaction_loop(self, page):
        while True:
            print("\n=== Menu de Interação ===")
            print("1. Pesquisar município")
            print("2. Sair")
            
            choice = input("Escolha uma opção: ")
            
            if choice == "1":
                municipality = input("Digite o nome do município: ")
                if self._search_municipality(page, municipality):
                    self._download_pdf(page, municipality)
            elif choice == "2":
                break
            else:
                print("Opção inválida!")

def main():
    portal = SeiGeoPortal()
    portal.run()

if __name__ == "__main__":
    main()