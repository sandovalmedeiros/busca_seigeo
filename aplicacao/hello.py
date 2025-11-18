def main():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.webkit.launch(headless=False)
        page = browser.new_page()
        page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/pages/mapas")
        title = page.title()
        print(title)
        browser
        page.close()
        browser.close()
    
if __name__ == "__main__":
    main()
