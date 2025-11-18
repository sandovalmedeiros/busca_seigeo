from playwright.sync_api import sync_playwright, TimeoutError
import time

def main():
    with sync_playwright() as p:
        try:
            # Launch Firefox version 133
            browser = p.firefox.launch(
                headless=False,
                firefox_user_prefs={
                    "browser.version_reduction_experiment.enabled": True,
                    "browser.version_reduction.experiment": 133,
                    # Add preferences for PDF handling
                    "pdfjs.disabled": False,
                    "browser.download.folderList": 2,
                    "browser.download.manager.showWhenStarting": False,
                    "browser.download.dir": "c:\\downloads\\seigeo",
                    "browser.helperApps.neverAsk.saveToDisk": "application/pdf"
                }
            )
            
            # Create new context with specific settings and permissions
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True,
                accept_downloads=True  # Enable download handling
            )
            
            # Create new page from context
            page = context.new_page()
            
            # Setup download handler
            page.on("download", lambda download: print(f"Download started: {download.suggested_filename}"))
            
            # Navigate to SEI-GEO portal
            print("Accessing SEI-GEO portal...")
            page.goto(
                "https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore",
                wait_until="domcontentloaded"
            )
            
            # Wait for map and file server content
            print("Waiting for content to load...")
            page.wait_for_load_state("networkidle")
            
            # Handle file server request
            with page.expect_download() as download_info:
                # Click the element that triggers the PDF download
                page.click('.pdf-download-button')  # Adjust selector as needed
                
            download = download_info.value
            print(f"Downloading {download.suggested_filename}...")
            
            # Save the PDF
            download.save_as(f"./downloads/{download.suggested_filename}")
            
            print("Download completed!")
            input("Press Enter to close the browser...")
            
        except TimeoutError as e:
            print(f"Timeout Error: {e}")
        except Exception as e:
            print(f"Error: {type(e).__name__}: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    main()