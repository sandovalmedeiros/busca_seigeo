# Documentação Técnica - Busca SEI-GEO

## 📚 Índice

1. [Arquitetura do Sistema](#arquitetura-do-sistema)
2. [Fluxos de Automação](#fluxos-de-automação)
3. [Estrutura de Código](#estrutura-de-código)
4. [Guia de Desenvolvimento](#guia-de-desenvolvimento)
5. [API e Integrações](#api-e-integrações)
6. [Troubleshooting Avançado](#troubleshooting-avançado)

---

## Arquitetura do Sistema

### Visão Geral

```
┌─────────────────────────────────────────────────────────────┐
│                    Usuário (Navegador)                      │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Interface Streamlit (app.py)                   │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │   Seleção de UF      │  │  Seleção Município   │        │
│  └──────────────────────┘  └──────────────────────┘        │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         Camada de Automação (Playwright)                    │
│  ┌──────────────────────┐  ┌──────────────────────┐        │
│  │  Chromium/Firefox    │  │   Gerenciamento de   │        │
│  │     Headless         │  │       Downloads      │        │
│  └──────────────────────┘  └──────────────────────┘        │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┴────────────────┐
        ▼                                ▼
┌──────────────────┐          ┌────────────────────┐
│   Portal IBGE    │          │  Portal SEI-GEO    │
│  (HTTP/HTTPS)    │          │   (ArcGIS Maps)    │
└──────────────────┘          └────────────────────┘
        │                                │
        ▼                                ▼
┌──────────────────┐          ┌────────────────────┐
│  PDF Panorama    │          │   PDF Mapa Mun.    │
└──────────────────┘          └────────────────────┘
        │                                │
        └───────────────┬────────────────┘
                        ▼
              ┌──────────────────┐
              │  temp_downloads/ │
              └──────────────────┘
```

### Componentes Principais

#### 1. Interface Web (Streamlit)
- **Responsabilidade**: Apresentação e interação com usuário
- **Tecnologia**: Streamlit 1.42.2+
- **Arquivos**: `app.py`, `app_seigeo.py`

#### 2. Camada de Automação (Playwright)
- **Responsabilidade**: Automação de navegadores
- **Tecnologia**: Playwright (pytest-playwright)
- **Navegadores**: Chromium (IBGE), Firefox (SEI-GEO)

#### 3. Gerenciamento de Arquivos
- **Responsabilidade**: Download e armazenamento de PDFs
- **Diretórios**: `temp_downloads/`, `downloads/`

---

## Fluxos de Automação

### Fluxo 1: Download IBGE (app.py)

```
Início
  │
  ├─> Usuário seleciona UF
  │
  ├─> Sistema filtra municípios da UF
  │
  ├─> Usuário seleciona município
  │
  ├─> Clique em "Baixar PDF"
  │
  ├─> baixar_pdf(cod_uf, cod_municipio)
  │     │
  │     ├─> Lança Chromium (headless)
  │     │
  │     ├─> Navega para portal IBGE
  │     │     https://cidades.ibge.gov.br/panorama-impresso
  │     │
  │     ├─> Aguarda networkidle
  │     │
  │     ├─> select_option('uf', cod_uf)
  │     │
  │     ├─> Aguarda carregamento dinâmico de municípios (90s)
  │     │
  │     ├─> select_option('cod', cod_municipio)
  │     │
  │     ├─> Clique em "CARREGAR DADOS"
  │     │
  │     ├─> Aguarda networkidle + 3s
  │     │
  │     ├─> Configura captura de download
  │     │
  │     ├─> Clique em "INICIAR DOWNLOAD"
  │     │
  │     ├─> Captura download
  │     │
  │     ├─> Salva em temp_downloads/panorama_{cod}.pdf
  │     │
  │     └─> Retorna caminho do arquivo
  │
  ├─> Exibe sucesso
  │
  ├─> Disponibiliza botão de download
  │
Fim
```

### Fluxo 2: Busca SEI-GEO (app_seigeo.py)

```
Início
  │
  ├─> Usuário seleciona município
  │
  ├─> Clique em "Buscar Informações"
  │
  ├─> acessar_seigeo(municipio)
  │     │
  │     ├─> Lança Firefox (modo visual)
  │     │
  │     ├─> Navega para portal SEI-GEO
  │     │     https://portal.geo.sei.ba.gov.br/...
  │     │
  │     ├─> Aguarda networkidle
  │     │
  │     ├─> Aguarda .esri-view-root (90s)
  │     │
  │     ├─> Clique em botão "Camadas"
  │     │
  │     ├─> Delay 2s
  │     │
  │     ├─> Clique em .esri-search__input
  │     │
  │     ├─> Digita nome do município
  │     │
  │     ├─> Pressiona Enter
  │     │
  │     ├─> Delay 3s
  │     │
  │     ├─> Aguarda .esri-search-result
  │     │
  │     ├─> Clique no primeiro resultado
  │     │
  │     ├─> Delay 2s
  │     │
  │     ├─> [PROBLEMA] Captura link de PDF
  │     │     - Seletor pode não existir
  │     │     - Depende do tipo de feição
  │     │
  │     └─> Retorna caminho (ou None)
  │
  ├─> Exibe resultado
  │
Fim
```

### Fluxo 3: Teste Direto SEI-GEO (teste_GPT_4_1.py)

```
Início
  │
  ├─> Lança Firefox (modo visual)
  │
  ├─> Configura accept_downloads
  │
  ├─> Navega para portal SEI-GEO
  │
  ├─> Aguarda networkidle + 5s
  │
  ├─> Clique programático no mapa
  │     page.mouse.click(x, y)
  │
  ├─> Delay 3s (aguarda popup)
  │
  ├─> Procura link de PDF
  │     .esri-popup__content a[href$=".pdf"]
  │
  ├─> Se encontrado:
  │     ├─> Captura URL do PDF
  │     ├─> Configura captura de download
  │     ├─> Clique no link
  │     └─> Salva arquivo
  │
  └─> Se não encontrado:
        └─> Erro/Timeout
```

---

## Estrutura de Código

### Padrão de Funções

#### Função de Automação Típica

```python
def baixar_pdf(cod_uf: str, cod_municipio: str) -> str | None:
    """
    Automatiza download de PDF do IBGE.

    Args:
        cod_uf: Código IBGE da UF (ex: "29")
        cod_municipio: Código IBGE do município (ex: "2927408")

    Returns:
        str: Caminho do arquivo baixado
        None: Em caso de erro

    Raises:
        Exception: Capturada e exibida via st.error()
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            # Configurações iniciais
            temp_dir = os.path.join(os.getcwd(), "temp_downloads")
            os.makedirs(temp_dir, exist_ok=True)

            # Navegação
            page.goto(URL, wait_until="networkidle")

            # Interações
            page.select_option('selector', value=valor)
            page.click('selector')

            # Download
            with page.expect_download() as download_info:
                page.click('button')

            download = download_info.value
            pdf_path = os.path.join(temp_dir, filename)
            download.save_as(pdf_path)

            return pdf_path

        except Exception as e:
            st.error(f"Erro: {e}")
            return None

        finally:
            page.close()
            browser.close()
```

### Padrão de Interface Streamlit

```python
def main():
    """Interface principal Streamlit"""
    st.title("Título da Aplicação")
    st.write("Descrição")

    # Dados
    opcoes = {"chave": "valor"}

    # Widgets
    selecao = st.selectbox(
        "Label:",
        list(opcoes.keys()),
        format_func=lambda x: opcoes[x]
    )

    # Ação
    if st.button("Executar"):
        st.write("Processando...")

        resultado = funcao_automacao(selecao)

        if resultado:
            st.success("Sucesso!")

            with open(resultado, "rb") as file:
                st.download_button(
                    label="Download",
                    data=file,
                    file_name="arquivo.pdf",
                    mime="application/pdf"
                )
        else:
            st.error("Erro durante execução.")

if __name__ == "__main__":
    main()
```

---

## Guia de Desenvolvimento

### Adicionando Novo Estado/UF no app.py

1. **Adicionar código da UF no dicionário:**

```python
ufs = {
    "29": "Bahia",
    "35": "São Paulo",
    "33": "Rio de Janeiro",
    "31": "Minas Gerais",  # NOVO
}
```

2. **Adicionar municípios da nova UF:**

```python
municipios_por_uf = {
    # ...
    "31": {  # NOVO
        "3106200": "Belo Horizonte",
        "3143906": "Uberlândia",
        "3118601": "Contagem",
    },
}
```

3. **Testar:**
```bash
streamlit run aplicacao/app.py
```

### Adicionando Municípios no app_seigeo.py

```python
municipios_ba = {
    "Salvador": "2927408",
    "Feira de Santana": "2910800",
    "Vitória da Conquista": "2933307",
    "Ilhéus": "2913606",  # NOVO
}
```

### Criando Novo Script de Teste

1. **Estrutura básica:**

```python
from playwright.sync_api import sync_playwright, TimeoutError
import time

def main():
    with sync_playwright() as p:
        try:
            # Configuração do navegador
            browser = p.firefox.launch(headless=False)
            page = browser.new_page()

            # Lógica de teste
            print("Iniciando teste...")
            page.goto("https://exemplo.com")
            page.wait_for_load_state("networkidle")

            # Interações
            page.click('button')
            time.sleep(2)

            print("Teste concluído!")
            input("Pressione Enter para fechar...")

        except TimeoutError as e:
            print(f"Timeout: {e}")
        except Exception as e:
            print(f"Erro: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    main()
```

2. **Executar:**
```bash
python nome_do_script.py
```

### Debug de Seletores CSS

1. **Capturar screenshot:**

```python
page.screenshot(path="debug_step1.png")
page.click('selector')
page.screenshot(path="debug_step2.png")
```

2. **Imprimir HTML de elemento:**

```python
elemento = page.query_selector('selector')
html = elemento.inner_html()
print(html)
```

3. **Listar todos os seletores:**

```python
elementos = page.query_selector_all('a')
for elem in elementos:
    print(elem.get_attribute('href'))
```

4. **Usar DevTools do navegador:**
   - Executar script com `headless=False`
   - Adicionar `input("Pause...")` antes da interação
   - Inspecionar elementos manualmente

---

## API e Integrações

### API IBGE (Potencial Expansão)

#### Endpoint: Listar Municípios por UF

```
GET https://servicodados.ibge.gov.br/api/v1/localidades/estados/{UF}/municipios
```

**Exemplo:**
```bash
curl https://servicodados.ibge.gov.br/api/v1/localidades/estados/29/municipios
```

**Resposta:**
```json
[
  {
    "id": 2927408,
    "nome": "Salvador",
    "microrregiao": {...},
    "regiao-imediata": {...}
  },
  ...
]
```

#### Integração Proposta

```python
import requests

def obter_municipios(cod_uf):
    """Obtém todos os municípios de uma UF via API IBGE"""
    url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{cod_uf}/municipios"
    response = requests.get(url)

    if response.status_code == 200:
        municipios = {}
        for mun in response.json():
            municipios[str(mun['id'])] = mun['nome']
        return municipios

    return {}

# Uso no Streamlit
ufs = {"29": "Bahia", "35": "São Paulo"}
uf_selecionada = st.selectbox("UF:", list(ufs.keys()))

# Carregar municípios dinamicamente
municipios = obter_municipios(uf_selecionada)
municipio_selecionado = st.selectbox("Município:", list(municipios.keys()))
```

### ArcGIS REST API (SEI-GEO)

O portal SEI-GEO usa ArcGIS. É possível acessar diretamente via API REST:

#### Endpoint Potencial

```
https://portal.geo.sei.ba.gov.br/server/rest/services/[ServicoID]/MapServer
```

#### Query de Features

```
GET /query?where=NOME_MUN='Salvador'&outFields=*&f=json
```

**Implementação Exemplo:**

```python
import requests

def buscar_feature_arcgis(municipio):
    """Busca feature de município via ArcGIS REST API"""
    base_url = "https://portal.geo.sei.ba.gov.br/server/rest/services/..."
    params = {
        "where": f"NOME_MUN='{municipio}'",
        "outFields": "*",
        "f": "json"
    }

    response = requests.get(f"{base_url}/query", params=params)

    if response.status_code == 200:
        data = response.json()
        if data['features']:
            return data['features'][0]

    return None
```

**Nota:** A URL exata do serviço precisa ser descoberta inspecionando as chamadas de rede do portal.

---

## Troubleshooting Avançado

### Problema: Elemento não encontrado

**Sintoma:**
```
playwright._impl._api_types.TimeoutError: Timeout 30000ms exceeded.
waiting for selector ".elemento" to be visible
```

**Soluções:**

1. **Aumentar timeout:**
```python
page.wait_for_selector('.elemento', timeout=90000)
```

2. **Verificar se elemento existe:**
```python
if page.query_selector('.elemento'):
    page.click('.elemento')
else:
    print("Elemento não encontrado")
```

3. **Usar XPath alternativo:**
```python
page.click('xpath=//button[contains(text(), "Texto")]')
```

4. **Esperar por múltiplas condições:**
```python
page.wait_for_load_state("networkidle")
page.wait_for_load_state("domcontentloaded")
page.wait_for_timeout(5000)  # Delay adicional
```

### Problema: Download não capturado

**Sintoma:**
```
Timeout waiting for download event
```

**Soluções:**

1. **Verificar accept_downloads:**
```python
context = browser.new_context(accept_downloads=True)
page = context.new_page()
```

2. **Verificar se clique triggera download:**
```python
# Inspecionar href do link
link = page.query_selector('a.pdf-link')
href = link.get_attribute('href')
print(f"Link: {href}")

# Se for link direto, usar requests
import requests
response = requests.get(href)
with open('file.pdf', 'wb') as f:
    f.write(response.content)
```

3. **Usar timeout maior:**
```python
with page.expect_download(timeout=60000) as download_info:
    page.click('button')
```

### Problema: Portal SEI-GEO não carrega mapa

**Sintoma:**
Mapa ArcGIS fica em loop de carregamento

**Soluções:**

1. **Verificar JavaScript:**
```python
# Aguardar variável global do ArcGIS
page.wait_for_function("typeof esri !== 'undefined'")
```

2. **Desabilitar cache:**
```python
context = browser.new_context(
    bypass_csp=True,
    ignore_https_errors=True
)
```

3. **Simular interação humana:**
```python
# Mover mouse antes de clicar
page.mouse.move(x, y)
time.sleep(0.5)
page.mouse.click(x, y)
```

4. **Verificar console:**
```python
page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))
```

### Problema: PDFs corrompidos

**Sintoma:**
Arquivo baixado não abre

**Soluções:**

1. **Verificar tamanho do arquivo:**
```python
import os
file_size = os.path.getsize(pdf_path)
if file_size < 1024:  # Menos de 1KB
    print("Arquivo muito pequeno, provavelmente erro")
```

2. **Validar tipo MIME:**
```python
import magic
file_type = magic.from_file(pdf_path, mime=True)
if file_type != 'application/pdf':
    print(f"Tipo incorreto: {file_type}")
```

3. **Aguardar download completo:**
```python
download = download_info.value
# Aguardar finalização
path = download.path()
download.save_as(pdf_path)
```

### Problema: Múltiplas instâncias de navegador

**Sintoma:**
Processos de navegador não fecham

**Soluções:**

1. **Sempre usar context manager:**
```python
with sync_playwright() as p:
    # código
# Fecha automaticamente
```

2. **Garantir finally:**
```python
try:
    # código
finally:
    browser.close()
```

3. **Matar processos manualmente:**
```bash
# Linux
pkill -f "chromium|firefox"

# Ou via Python
import subprocess
subprocess.run(["pkill", "-f", "chromium"])
```

---

## Performance e Otimização

### Execução em Paralelo

Para baixar múltiplos PDFs:

```python
from concurrent.futures import ThreadPoolExecutor

def baixar_multiplos(lista_municipios):
    """Baixa PDFs de múltiplos municípios em paralelo"""
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = []
        for uf, cod in lista_municipios:
            future = executor.submit(baixar_pdf, uf, cod)
            futures.append(future)

        # Aguardar conclusão
        for future in futures:
            result = future.result()
            print(f"Baixado: {result}")
```

**Atenção:** Não exceder 3-5 workers para evitar sobrecarga nos servidores.

### Cache de Downloads

```python
import hashlib

def cache_path(cod_uf, cod_municipio):
    """Gera caminho de cache baseado nos códigos"""
    key = f"{cod_uf}_{cod_municipio}"
    return f"cache/{hashlib.md5(key.encode()).hexdigest()}.pdf"

def baixar_com_cache(cod_uf, cod_municipio):
    """Verifica cache antes de baixar"""
    cached = cache_path(cod_uf, cod_municipio)

    if os.path.exists(cached):
        print("Usando versão em cache")
        return cached

    # Baixar e salvar em cache
    result = baixar_pdf(cod_uf, cod_municipio)
    if result:
        os.rename(result, cached)
        return cached

    return None
```

---

## Segurança

### Validação de Entrada

```python
def validar_codigo_ibge(codigo):
    """Valida formato de código IBGE"""
    if not codigo.isdigit():
        raise ValueError("Código deve conter apenas dígitos")
    if len(codigo) != 7:
        raise ValueError("Código IBGE deve ter 7 dígitos")
    return True

# Uso
try:
    validar_codigo_ibge(cod_municipio)
    baixar_pdf(uf, cod_municipio)
except ValueError as e:
    st.error(f"Código inválido: {e}")
```

### Sanitização de Nomes de Arquivo

```python
import re

def sanitizar_nome_arquivo(nome):
    """Remove caracteres inválidos de nome de arquivo"""
    # Remover caracteres especiais
    nome = re.sub(r'[<>:"/\\|?*]', '', nome)
    # Limitar tamanho
    nome = nome[:255]
    return nome

# Uso
nome_arquivo = sanitizar_nome_arquivo(f"mapa_{municipio}.pdf")
```

---

## Conclusão

Esta documentação técnica cobre os aspectos principais da aplicação Busca SEI-GEO. Para dúvidas ou contribuições, consulte o README principal ou abra uma issue no repositório.
