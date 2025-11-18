import asyncio
from playwright.async_api import async_playwright

# Função para selecionar UF e município
async def selecionar_uf_municipio(page, uf_padrao="Bahia"):
    # Aguarda o carregamento do select de UF
    await page.wait_for_selector("#uf")

    # Seleciona a UF (padrão: Bahia)
    await page.select_option("#uf", label=uf_padrao)

    # Aguarda o carregamento dos municípios
    await page.wait_for_selector("#cod")

    # Lista os municípios disponíveis
    municipios = await page.locator("#cod option").all_inner_texts()
    print("Municípios disponíveis:")
    for i, municipio in enumerate(municipios[1:], start=1):  # Ignora o primeiro item (placeholder)
        print(f"{i}. {municipio}")

    # Solicita ao usuário que escolha um município
    escolha = int(input("Digite o número do município desejado: "))
    municipio_selecionado = municipios[escolha]

    # Seleciona o município
    await page.select_option("#cod", label=municipio_selecionado)

    return municipio_selecionado

# Função principal
async def main():
    async with async_playwright() as p:
        # Inicia o navegador
        browser = await p.webkit.launch(headless=False)  # headless=False para ver o navegador em ação
        page = await browser.new_page()

        # Acessa a página do IBGE
        await page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/pages/mapas")

        # Seleciona UF e município

        uf_padrao = input("Digite a UF desejada (ou pressione Enter para usar Bahia como padrão): ") or "Bahia"
        municipio_selecionado = await selecionar_uf_municipio(page, uf_padrao)

        # Clica no botão "Carregar Dados"
        await page.click("button[type='submit']")

        # Aguarda o carregamento dos dados
        await page.wait_for_selector("#exportPDF:not([disabled])")

        # Clica no botão "Iniciar download" para gerar o PDF
        async with page.expect_download() as download_info:
            await page.click("#exportPDF")
        download = await download_info.value

        # Salva o PDF no diretório atual
        caminho_pdf = f"panorama_{municipio_selecionado.replace(' ', '_')}.pdf"
        await download.save_as(caminho_pdf)
        print(f"PDF salvo como: {caminho_pdf}")

        # Fecha o navegador
        await browser.close()

# Executa o script
asyncio.run(main())
