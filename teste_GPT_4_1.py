from playwright.sync_api import sync_playwright, TimeoutError
import time
import os

def main():
    download_dir = os.path.join(os.getcwd(), "downloads")
    os.makedirs(download_dir, exist_ok=True)

    with sync_playwright() as p:
        try:
            browser = p.firefox.launch(
                headless=False,
                firefox_user_prefs={
                    "browser.version_reduction_experiment.enabled": True,
                    "browser.version_reduction.experiment": 133
                }
            )
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True,
                accept_downloads=True
            )
            page = context.new_page()

            print("Accessing SEI-GEO portal...")
            page.goto(
                "https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore",
                wait_until="domcontentloaded"
            )
            page.wait_for_load_state("networkidle")
            time.sleep(5)

            # Exemplo: clicar em um ponto/polígono do mapa (ajuste as coordenadas conforme necessário)
            print("Clicando em uma feição do mapa...")
            page.mouse.click(900, 500)  # Ajuste as coordenadas para o local desejado
            time.sleep(3)  # Aguarde o popup abrir

            # Espera o popup do ArcGIS aparecer
            print("Procurando link do PDF no popup...")
            popup_selector = '.esri-popup__content a[href$=".pdf"]'
            page.wait_for_selector(popup_selector, timeout=15000)
            pdf_link = page.query_selector(popup_selector)
            pdf_url = pdf_link.get_attribute("href")
            print(f"PDF encontrado: {pdf_url}")

            # Baixar o PDF via Playwright
            with page.expect_download() as download_info:
                page.click(popup_selector)
            download = download_info.value
            filename = os.path.basename(pdf_url)
            download.save_as(os.path.join(download_dir, filename))
            print(f"Download concluído: {filename}")

            input("Pressione Enter para fechar o navegador...")

        except TimeoutError as e:
            print(f"Timeout Error: {e}")
        except Exception as e:
            print(f"Error: {type(e).__name__}: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    main()