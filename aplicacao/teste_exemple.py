from playwright.sync_api import Page, expect, sync_playwright
import re

def run(self):
    with sync_playwright() as p:
        # Configurar versão específica do Firefox
        browser = p.firefox.launch(
            headless=False,
            channel="firefox",  # ou "firefox-beta", "firefox-esr"
            args=['--browser-version=133.0']  # especifica a versão
        )
# ...existing code...

def test_has_title(page: Page):
    page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore")

    # Expect a title "to contain" a substring.
    expect(page).to_have_title(re.compile("Playwright"))

def test_get_started_link(page: Page):
    page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore")

    # Click the get started link.
    page.get_by_role("link", name="Get started").click()

    # Expects page to have a heading with the name of Installation.
    expect(page.get_by_role("heading", name="Installation")).to_be_visible()