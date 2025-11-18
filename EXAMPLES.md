# Exemplos de Uso - Busca SEI-GEO

Este documento contém exemplos práticos de uso das ferramentas do projeto.

## 📚 Índice

1. [Exemplos Básicos](#exemplos-básicos)
2. [Exemplos Avançados](#exemplos-avançados)
3. [Scripts Personalizados](#scripts-personalizados)
4. [Casos de Uso Reais](#casos-de-uso-reais)

---

## Exemplos Básicos

### 1. Download Simples do IBGE

```python
from playwright.sync_api import sync_playwright
import os

def download_ibge_simples():
    """Exemplo básico de download do IBGE"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Criar diretório de downloads
        os.makedirs("downloads", exist_ok=True)

        # Navegar para o portal
        page.goto("https://cidades.ibge.gov.br/panorama-impresso")
        page.wait_for_load_state("networkidle")

        # Selecionar Bahia (29)
        page.select_option('select[name="uf"]', value="29")

        # Aguardar carregamento dos municípios
        page.wait_for_selector('select[name="cod"] option[value]', timeout=30000)

        # Selecionar Salvador (2927408)
        page.select_option('select[name="cod"]', value="2927408")

        # Carregar dados
        page.click('button:has-text("CARREGAR DADOS")')
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(3000)

        # Download
        with page.expect_download() as download_info:
            page.click('button:has-text("INICIAR DOWNLOAD")')

        download = download_info.value
        download.save_as("downloads/salvador.pdf")

        print("Download concluído: downloads/salvador.pdf")

        browser.close()

if __name__ == "__main__":
    download_ibge_simples()
```

### 2. Busca no Portal SEI-GEO

```python
from playwright.sync_api import sync_playwright
import time

def buscar_municipio_seigeo(municipio):
    """Busca e visualiza município no portal SEI-GEO"""
    with sync_playwright() as p:
        # Firefox é mais compatível com SEI-GEO
        browser = p.firefox.launch(headless=False)
        page = browser.new_page()

        # Acessar portal
        print(f"Buscando {municipio}...")
        page.goto("https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/apps/3b7a2ecc5ad64b77b3c2886235d31857/explore")
        page.wait_for_load_state("networkidle")

        # Aguardar mapa carregar
        page.wait_for_selector('.esri-view-root', timeout=60000)
        print("Mapa carregado!")

        # Usar campo de busca
        page.click('.esri-search__input')
        page.fill('.esri-search__input', municipio)
        page.keyboard.press('Enter')
        time.sleep(3)

        # Clicar no primeiro resultado
        page.wait_for_selector('.esri-search-result')
        page.click('.esri-search-result:first-child')
        print(f"Resultado encontrado para {municipio}")

        # Manter aberto para visualização
        input("Pressione Enter para fechar...")
        browser.close()

if __name__ == "__main__":
    buscar_municipio_seigeo("Salvador")
```

---

## Exemplos Avançados

### 3. Download em Lote - Múltiplos Municípios

```python
from playwright.sync_api import sync_playwright
import os

def download_lote_ibge(municipios):
    """
    Baixa PDFs de múltiplos municípios do IBGE.

    Args:
        municipios: Lista de tuplas (cod_uf, cod_municipio, nome)
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        os.makedirs("downloads_lote", exist_ok=True)

        for cod_uf, cod_municipio, nome in municipios:
            try:
                print(f"Baixando {nome}...")

                # Navegar (apenas na primeira vez)
                if not page.url.startswith("https://cidades.ibge.gov.br"):
                    page.goto("https://cidades.ibge.gov.br/panorama-impresso")
                    page.wait_for_load_state("networkidle")

                # Selecionar UF
                page.select_option('select[name="uf"]', value=cod_uf)
                page.wait_for_selector('select[name="cod"] option[value]', timeout=30000)

                # Selecionar município
                page.select_option('select[name="cod"]', value=cod_municipio)

                # Carregar dados
                page.click('button:has-text("CARREGAR DADOS")')
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(2000)

                # Download
                with page.expect_download() as download_info:
                    page.click('button:has-text("INICIAR DOWNLOAD")')

                download = download_info.value
                download.save_as(f"downloads_lote/{nome}.pdf")

                print(f"✓ {nome} concluído")

                # Recarregar página para próximo download
                page.reload()
                page.wait_for_load_state("networkidle")

            except Exception as e:
                print(f"✗ Erro em {nome}: {e}")

        browser.close()

# Exemplo de uso
if __name__ == "__main__":
    municipios_bahia = [
        ("29", "2927408", "Salvador"),
        ("29", "2910800", "Feira de Santana"),
        ("29", "2933307", "Vitoria da Conquista"),
    ]

    download_lote_ibge(municipios_bahia)
```

### 4. Download com Retry e Timeout

```python
from playwright.sync_api import sync_playwright, TimeoutError
import time

def download_com_retry(cod_uf, cod_municipio, nome, max_tentativas=3):
    """Download com sistema de retry automático"""

    for tentativa in range(1, max_tentativas + 1):
        try:
            print(f"Tentativa {tentativa}/{max_tentativas} para {nome}")

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()

                # Configurar timeouts mais longos
                page.set_default_timeout(90000)  # 90 segundos

                page.goto("https://cidades.ibge.gov.br/panorama-impresso")
                page.wait_for_load_state("networkidle")

                page.select_option('select[name="uf"]', value=cod_uf)
                page.wait_for_selector('select[name="cod"] option[value]')

                page.select_option('select[name="cod"]', value=cod_municipio)
                page.click('button:has-text("CARREGAR DADOS")')
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(3000)

                with page.expect_download() as download_info:
                    page.click('button:has-text("INICIAR DOWNLOAD")')

                download = download_info.value
                download.save_as(f"downloads/{nome}.pdf")

                browser.close()

                print(f"✓ Sucesso: {nome}")
                return True

        except TimeoutError as e:
            print(f"✗ Timeout na tentativa {tentativa}: {e}")
            if tentativa < max_tentativas:
                print(f"Aguardando 5s antes de tentar novamente...")
                time.sleep(5)

        except Exception as e:
            print(f"✗ Erro na tentativa {tentativa}: {e}")
            if tentativa < max_tentativas:
                time.sleep(5)

    print(f"✗ Falhou após {max_tentativas} tentativas")
    return False

# Uso
if __name__ == "__main__":
    download_com_retry("29", "2927408", "Salvador", max_tentativas=3)
```

### 5. Validação de Download

```python
import os

def validar_pdf(caminho, tamanho_minimo=10240):
    """
    Valida se o PDF foi baixado corretamente.

    Args:
        caminho: Caminho do arquivo PDF
        tamanho_minimo: Tamanho mínimo esperado em bytes (padrão: 10KB)

    Returns:
        bool: True se válido, False caso contrário
    """
    if not os.path.exists(caminho):
        print(f"✗ Arquivo não encontrado: {caminho}")
        return False

    tamanho = os.path.getsize(caminho)

    if tamanho < tamanho_minimo:
        print(f"✗ Arquivo muito pequeno: {tamanho} bytes")
        return False

    # Verificar cabeçalho PDF
    with open(caminho, 'rb') as f:
        header = f.read(4)
        if header != b'%PDF':
            print(f"✗ Arquivo não é PDF válido")
            return False

    print(f"✓ PDF válido: {tamanho:,} bytes")
    return True

# Uso integrado
def download_e_validar(cod_uf, cod_municipio, nome):
    """Download com validação automática"""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # ... código de download ...

        download = download_info.value
        caminho = f"downloads/{nome}.pdf"
        download.save_as(caminho)

        browser.close()

        # Validar
        if validar_pdf(caminho):
            print(f"✓ Download completo e validado: {nome}")
            return caminho
        else:
            print(f"✗ Download corrompido: {nome}")
            os.remove(caminho)
            return None
```

---

## Scripts Personalizados

### 6. Script para Listar Municípios da API IBGE

```python
import requests
import json

def listar_municipios_uf(cod_uf):
    """
    Obtém lista completa de municípios de uma UF via API IBGE.

    Args:
        cod_uf: Código IBGE da UF (ex: "29" para Bahia)

    Returns:
        dict: {cod_municipio: nome_municipio}
    """
    url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{cod_uf}/municipios"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        municipios = {}
        for mun in response.json():
            municipios[str(mun['id'])] = mun['nome']

        print(f"✓ Encontrados {len(municipios)} municípios")
        return municipios

    except requests.RequestException as e:
        print(f"✗ Erro ao buscar municípios: {e}")
        return {}

def salvar_municipios_json(cod_uf, arquivo="municipios.json"):
    """Salva lista de municípios em arquivo JSON"""
    municipios = listar_municipios_uf(cod_uf)

    if municipios:
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(municipios, f, ensure_ascii=False, indent=2)
        print(f"✓ Salvo em {arquivo}")

# Uso
if __name__ == "__main__":
    # Listar municípios da Bahia
    municipios_ba = listar_municipios_uf("29")

    # Exibir primeiros 5
    for cod, nome in list(municipios_ba.items())[:5]:
        print(f"{cod}: {nome}")

    # Salvar todos
    salvar_municipios_json("29", "municipios_bahia.json")
```

### 7. Script de Monitoramento de Downloads

```python
import os
import time
from datetime import datetime

def monitorar_diretorio(diretorio="temp_downloads", intervalo=2):
    """
    Monitora diretório de downloads em tempo real.

    Args:
        diretorio: Diretório a monitorar
        intervalo: Intervalo de checagem em segundos
    """
    print(f"Monitorando {diretorio}...")
    print(f"Pressione Ctrl+C para parar\n")

    arquivos_anteriores = set()

    try:
        while True:
            if not os.path.exists(diretorio):
                print(f"Aguardando criação de {diretorio}...")
                time.sleep(intervalo)
                continue

            arquivos_atuais = set(os.listdir(diretorio))

            # Novos arquivos
            novos = arquivos_atuais - arquivos_anteriores
            for arquivo in novos:
                caminho = os.path.join(diretorio, arquivo)
                tamanho = os.path.getsize(caminho)
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] ✓ Novo: {arquivo} ({tamanho:,} bytes)")

            # Arquivos removidos
            removidos = arquivos_anteriores - arquivos_atuais
            for arquivo in removidos:
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] ✗ Removido: {arquivo}")

            arquivos_anteriores = arquivos_atuais
            time.sleep(intervalo)

    except KeyboardInterrupt:
        print("\nMonitoramento encerrado")

if __name__ == "__main__":
    monitorar_diretorio()
```

---

## Casos de Uso Reais

### 8. Pesquisa Acadêmica: Download de Todos os Municípios de uma UF

```python
"""
Caso de Uso: Pesquisador precisa de panoramas de todos os municípios da Bahia
para análise comparativa.
"""

import requests
from playwright.sync_api import sync_playwright
import time
import os

def caso_uso_pesquisa_academica():
    """Download completo de todos os municípios da Bahia"""

    # 1. Obter lista de municípios da API IBGE
    print("1. Obtendo lista de municípios da Bahia...")
    url = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/29/municipios"
    response = requests.get(url)
    municipios = response.json()

    total = len(municipios)
    print(f"Total de municípios: {total}\n")

    # 2. Criar diretório organizado
    output_dir = "pesquisa_bahia_2024"
    os.makedirs(output_dir, exist_ok=True)

    # 3. Download com progresso
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        sucesso = 0
        falhas = []

        for idx, mun in enumerate(municipios, 1):
            cod = str(mun['id'])
            nome = mun['nome']

            print(f"[{idx}/{total}] Baixando {nome}...")

            try:
                # Navegar (apenas na primeira)
                if idx == 1:
                    page.goto("https://cidades.ibge.gov.br/panorama-impresso")
                    page.wait_for_load_state("networkidle")

                # Download
                page.select_option('select[name="uf"]', value="29")
                page.wait_for_selector('select[name="cod"] option[value]', timeout=30000)
                page.select_option('select[name="cod"]', value=cod)
                page.click('button:has-text("CARREGAR DADOS")')
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(2000)

                with page.expect_download() as download_info:
                    page.click('button:has-text("INICIAR DOWNLOAD")')

                download = download_info.value
                filename = f"{cod}_{nome.replace(' ', '_')}.pdf"
                download.save_as(os.path.join(output_dir, filename))

                sucesso += 1
                print(f"✓ Concluído ({sucesso}/{total})\n")

                # Recarregar para próximo
                page.reload()
                page.wait_for_load_state("networkidle")

                # Delay para não sobrecarregar servidor
                time.sleep(2)

            except Exception as e:
                falhas.append((nome, str(e)))
                print(f"✗ Erro: {e}\n")

        browser.close()

    # 4. Relatório final
    print("\n" + "="*50)
    print("RELATÓRIO FINAL")
    print("="*50)
    print(f"Total de municípios: {total}")
    print(f"Downloads bem-sucedidos: {sucesso}")
    print(f"Falhas: {len(falhas)}")

    if falhas:
        print("\nMunicípios com falha:")
        for nome, erro in falhas:
            print(f"  - {nome}: {erro}")

    print(f"\nArquivos salvos em: {output_dir}/")

if __name__ == "__main__":
    caso_uso_pesquisa_academica()
```

### 9. Automação de Relatórios: Exportar Lista de Downloads

```python
"""
Caso de Uso: Gerar relatório CSV de todos os PDFs baixados com metadados.
"""

import os
import csv
from datetime import datetime
import hashlib

def gerar_relatorio_downloads(diretorio="temp_downloads", output="relatorio.csv"):
    """Gera relatório CSV de PDFs baixados"""

    if not os.path.exists(diretorio):
        print(f"Diretório {diretorio} não existe")
        return

    dados = []

    for arquivo in os.listdir(diretorio):
        if not arquivo.endswith('.pdf'):
            continue

        caminho = os.path.join(diretorio, arquivo)

        # Metadados
        tamanho = os.path.getsize(caminho)
        modificado = datetime.fromtimestamp(os.path.getmtime(caminho))

        # Hash MD5
        with open(caminho, 'rb') as f:
            conteudo = f.read()
            md5 = hashlib.md5(conteudo).hexdigest()

        dados.append({
            'arquivo': arquivo,
            'tamanho_bytes': tamanho,
            'tamanho_mb': round(tamanho / 1024 / 1024, 2),
            'data_download': modificado.strftime('%Y-%m-%d %H:%M:%S'),
            'md5': md5
        })

    # Ordenar por data
    dados.sort(key=lambda x: x['data_download'], reverse=True)

    # Salvar CSV
    with open(output, 'w', newline='', encoding='utf-8') as f:
        if dados:
            writer = csv.DictWriter(f, fieldnames=dados[0].keys())
            writer.writeheader()
            writer.writerows(dados)

    print(f"✓ Relatório gerado: {output}")
    print(f"  Total de arquivos: {len(dados)}")
    print(f"  Tamanho total: {sum(d['tamanho_mb'] for d in dados):.2f} MB")

if __name__ == "__main__":
    gerar_relatorio_downloads()
```

### 10. Integração com Streamlit: Dashboard de Downloads

```python
"""
Caso de Uso: Dashboard interativo para gerenciar downloads.
"""

import streamlit as st
import os
import pandas as pd
from datetime import datetime

def dashboard_downloads():
    """Dashboard Streamlit para visualizar downloads"""

    st.title("📊 Dashboard de Downloads IBGE")

    # Diretório de downloads
    download_dir = "temp_downloads"

    if not os.path.exists(download_dir):
        st.warning(f"Diretório {download_dir} não existe ainda")
        return

    # Listar arquivos
    arquivos = [f for f in os.listdir(download_dir) if f.endswith('.pdf')]

    if not arquivos:
        st.info("Nenhum download encontrado")
        return

    # Coletar dados
    dados = []
    for arquivo in arquivos:
        caminho = os.path.join(download_dir, arquivo)
        tamanho = os.path.getsize(caminho)
        modificado = datetime.fromtimestamp(os.path.getmtime(caminho))

        dados.append({
            'Arquivo': arquivo,
            'Tamanho (MB)': round(tamanho / 1024 / 1024, 2),
            'Data': modificado
        })

    # DataFrame
    df = pd.DataFrame(dados)
    df = df.sort_values('Data', ascending=False)

    # Métricas
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Arquivos", len(dados))
    col2.metric("Tamanho Total", f"{df['Tamanho (MB)'].sum():.2f} MB")
    col3.metric("Último Download", df['Data'].max().strftime('%d/%m/%Y'))

    # Tabela
    st.subheader("Arquivos Baixados")
    st.dataframe(df, use_container_width=True)

    # Download individual
    st.subheader("Download de Arquivos")
    arquivo_selecionado = st.selectbox("Selecione um arquivo:", arquivos)

    if arquivo_selecionado:
        caminho = os.path.join(download_dir, arquivo_selecionado)
        with open(caminho, 'rb') as f:
            st.download_button(
                label=f"📥 Baixar {arquivo_selecionado}",
                data=f,
                file_name=arquivo_selecionado,
                mime="application/pdf"
            )

if __name__ == "__main__":
    dashboard_downloads()
```

---

## 🎯 Dicas Finais

### Otimização de Performance

- Use `headless=True` para downloads em lote
- Implemente delays entre requisições (`time.sleep(2)`)
- Limite workers em downloads paralelos (máx 3-5)

### Tratamento de Erros

- Sempre use try/except
- Implemente retry logic
- Valide downloads antes de processar

### Boas Práticas

- Feche sempre o navegador (`finally` block)
- Crie diretórios antes de salvar
- Use nomes de arquivo seguros (sanitize)

---

Para mais exemplos, consulte:
- README.md - Uso básico
- DOCS.md - Documentação técnica
- CONTRIBUTING.md - Contribuindo com exemplos
