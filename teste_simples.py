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
                    "browser.version_reduction.experiment": 133
                }
            )
            
            # Create new context with specific settings
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
                viewport={'width': 1920, 'height': 1080},
                ignore_https_errors=True  # Add this to handle SSL issues
            )
            
            # Create new page from context
            page = context.new_page()
            
            # Navigate to SEI-GEO portal with longer initial timeout
            print("Accessing SEI-GEO portal...")
            page.goto(
                "https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore",
                timeout=60000,  # 1 minutes initial timeout
                wait_until="domcontentloaded"  # Changed from networkidle
            )
            
            # Wait for initial page load
            time.sleep(10)  # Give more time for initial load
            
            print("Waiting for map elements...")
            
            # Check for map container with retry
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    page.wait_for_selector('.esri-view-root', 
                                         state='visible', 
                                         timeout=30000)
                    print("Map container found!")
                    break
                except TimeoutError:
                    if attempt < max_retries - 1:
                        print(f"Retry attempt {attempt + 1} of {max_retries}")
                        time.sleep(5)
                    else:
                        raise
            
            print("Map loaded successfully!")
            input("Press Enter to close the browser...")
            
        except TimeoutError as e:
            print(f"Timeout Error: {e}")
            print("Try running the script again, as the portal may be slow to respond.")
        except Exception as e:
            print(f"Error: {type(e).__name__}: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    main()