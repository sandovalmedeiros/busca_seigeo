# Guia de Contribuição

Obrigado por considerar contribuir com o projeto Busca SEI-GEO! Este documento fornece diretrizes para contribuições.

## 📋 Como Contribuir

### 1. Reportar Bugs

Se encontrar um bug, por favor abra uma issue incluindo:

- **Descrição clara** do problema
- **Passos para reproduzir** o comportamento
- **Comportamento esperado** vs. comportamento atual
- **Screenshots** se aplicável
- **Ambiente**:
  - Sistema operacional
  - Versão do Python
  - Versão dos navegadores (Chromium/Firefox)

**Template de Issue:**

```markdown
**Descrição do Bug**
[Descrição clara e concisa do problema]

**Passos para Reproduzir**
1. Execute '...'
2. Clique em '....'
3. Veja o erro

**Comportamento Esperado**
[O que deveria acontecer]

**Screenshots**
[Se aplicável, adicione screenshots]

**Ambiente:**
- OS: [ex: Ubuntu 22.04]
- Python: [ex: 3.12.0]
- Navegador: [ex: Firefox 133]
```

### 2. Sugerir Melhorias

Para sugerir novas funcionalidades:

- Verifique se já não existe uma issue similar
- Descreva claramente o benefício da funcionalidade
- Forneça exemplos de uso
- Considere alternativas e impactos

### 3. Pull Requests

#### Processo

1. **Fork** o repositório
2. **Clone** seu fork:
   ```bash
   git clone https://github.com/seu-usuario/busca_seigeo.git
   cd busca_seigeo
   ```

3. **Crie uma branch** para sua feature:
   ```bash
   git checkout -b feature/nome-da-feature
   ```

4. **Instale dependências**:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

5. **Faça suas alterações** seguindo as diretrizes de código

6. **Teste** suas alterações:
   ```bash
   # Teste manual
   streamlit run aplicacao/app.py

   # Teste scripts
   python teste_simples.py
   ```

7. **Commit** suas mudanças:
   ```bash
   git add .
   git commit -m "feat: adiciona nova funcionalidade X"
   ```

8. **Push** para sua branch:
   ```bash
   git push origin feature/nome-da-feature
   ```

9. **Abra um Pull Request** no repositório original

#### Checklist do PR

- [ ] Código segue as convenções do projeto
- [ ] Comentários adicionados em código complexo
- [ ] Documentação atualizada (README, DOCS)
- [ ] Testes manuais realizados
- [ ] Sem warnings ou erros
- [ ] Commit messages são descritivos

## 📝 Diretrizes de Código

### Estilo Python

Seguimos [PEP 8](https://pep8.org/) com algumas adaptações:

```python
# Bom ✓
def baixar_pdf(cod_uf: str, cod_municipio: str) -> str | None:
    """
    Baixa PDF do IBGE para o município especificado.

    Args:
        cod_uf: Código IBGE da UF
        cod_municipio: Código IBGE do município

    Returns:
        Caminho do arquivo ou None em caso de erro
    """
    temp_dir = os.path.join(os.getcwd(), "temp_downloads")
    os.makedirs(temp_dir, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # ...

# Ruim ✗
def download(a,b):
    p=sync_playwright()
    # Sem documentação, variáveis crípticas
```

### Convenções de Nomenclatura

- **Funções e variáveis**: `snake_case`
  ```python
  def acessar_seigeo(municipio):
  cod_municipio = "2927408"
  ```

- **Classes**: `PascalCase`
  ```python
  class DownloadManager:
  ```

- **Constantes**: `UPPER_SNAKE_CASE`
  ```python
  TIMEOUT_PADRAO = 90000
  BASE_URL = "https://..."
  ```

### Documentação de Funções

Use docstrings no formato Google:

```python
def funcao_exemplo(param1: str, param2: int) -> bool:
    """
    Breve descrição da função em uma linha.

    Descrição mais detalhada se necessário, explicando o comportamento,
    casos especiais, etc.

    Args:
        param1: Descrição do primeiro parâmetro
        param2: Descrição do segundo parâmetro

    Returns:
        Descrição do valor de retorno

    Raises:
        ValueError: Quando param2 é negativo

    Example:
        >>> funcao_exemplo("teste", 5)
        True
    """
    pass
```

### Tratamento de Erros

Sempre trate exceções adequadamente:

```python
# Bom ✓
try:
    page.click('button')
except TimeoutError as e:
    st.error(f"Timeout ao clicar no botão: {e}")
    return None
except Exception as e:
    st.error(f"Erro inesperado: {e}")
    return None
finally:
    browser.close()

# Ruim ✗
try:
    page.click('button')
except:
    pass  # Silenciar erros é ruim
```

### Uso do Playwright

#### Seletores

Prefira seletores semânticos e robustos:

```python
# Bom ✓
page.click('button:has-text("Carregar Dados")')
page.click('[data-testid="download-button"]')

# Aceitável
page.click('.esri-search__input')

# Evitar
page.click('body > div:nth-child(3) > button')  # Muito frágil
```

#### Timeouts

Use timeouts apropriados e explícitos:

```python
# Bom ✓
page.wait_for_selector('.elemento', timeout=30000)

# Ruim ✗
page.wait_for_selector('.elemento')  # Timeout padrão pode ser curto
time.sleep(10)  # Delay fixo é ineficiente
```

## 🧪 Testes

### Testes Manuais

Antes de submeter PR, teste:

1. **Aplicação IBGE**:
   ```bash
   streamlit run aplicacao/app.py
   ```
   - Testar diferentes UFs
   - Testar diferentes municípios
   - Verificar download completo

2. **Aplicação SEI-GEO**:
   ```bash
   streamlit run aplicacao/app_seigeo.py
   ```
   - Testar vários municípios
   - Verificar mensagens de erro

3. **Scripts de teste**:
   ```bash
   python teste_simples.py
   python teste_GPT_4_1.py
   ```

### Testes Automatizados (Futuro)

Planejamos adicionar testes automatizados. Se quiser contribuir:

```python
# pytest exemplo
def test_validar_codigo_ibge():
    from app import validar_codigo_ibge

    assert validar_codigo_ibge("2927408") == True

    with pytest.raises(ValueError):
        validar_codigo_ibge("123")  # Muito curto
```

## 📚 Documentação

### Quando Atualizar

Atualize documentação se você:

- Adicionar nova funcionalidade
- Modificar comportamento existente
- Adicionar novos arquivos/módulos
- Alterar instalação ou configuração

### Arquivos de Documentação

- **README.md**: Visão geral, instalação, uso básico
- **DOCS.md**: Documentação técnica detalhada
- **aplicacao/README.md**: Documentação específica dos módulos
- **CONTRIBUTING.md**: Este arquivo

### Exemplo de Documentação de Nova Feature

Se adicionar `app_ibge_estadual.py`:

1. Atualizar README.md principal:
   ```markdown
   ### Aplicação Streamlit - IBGE Estadual

   Interface para download de dados estaduais do IBGE:

   \`\`\`bash
   streamlit run aplicacao/app_ibge_estadual.py
   \`\`\`
   ```

2. Atualizar aplicacao/README.md:
   ```markdown
   #### `app_ibge_estadual.py`
   Aplicação para dados em nível estadual.

   **Funcionalidades:**
   - Lista completa
   - De funcionalidades
   ```

3. Adicionar em DOCS.md se houver aspectos técnicos complexos

## 🎯 Áreas que Precisam de Contribuição

### Alta Prioridade

- [ ] **Completar funcionalidade SEI-GEO**
  - Identificar seletores corretos para PDFs
  - Implementar clique programático em feições

- [ ] **Expandir lista de municípios**
  - Integrar com API IBGE
  - Adicionar todos os estados brasileiros

- [ ] **Adicionar testes automatizados**
  - Testes unitários para funções
  - Testes de integração com mocks

### Média Prioridade

- [ ] **Melhorias de UX**
  - Barra de progresso durante download
  - Histórico de downloads
  - Busca de municípios por nome

- [ ] **Cache e Performance**
  - Sistema de cache de PDFs
  - Download paralelo otimizado

### Baixa Prioridade

- [ ] **Exportação em outros formatos**
  - Converter PDF para imagem
  - Extrair dados de PDFs

- [ ] **Logging avançado**
  - Sistema de logs estruturado
  - Monitoramento de erros

## 💡 Dicas para Novos Contribuidores

### Começando

1. **Entenda o projeto**:
   - Leia README.md e DOCS.md
   - Execute as aplicações localmente
   - Experimente os scripts de teste

2. **Issues para iniciantes**:
   - Procure issues marcadas com `good first issue`
   - Comece com melhorias de documentação
   - Adicione municípios às listas existentes

3. **Peça ajuda**:
   - Não hesite em fazer perguntas nas issues
   - Compartilhe seu progresso
   - Peça revisão de código

### Debugando Playwright

```python
# Adicione print statements
print(f"Navegando para {url}")
page.goto(url)
print("Carregado!")

# Use screenshots
page.screenshot(path="debug.png")

# Pause execução
input("Pressione Enter para continuar...")

# Veja console do navegador
page.on("console", lambda msg: print(f"CONSOLE: {msg.text}"))
```

### Recursos Úteis

- [Playwright Python Docs](https://playwright.dev/python/docs/intro)
- [Streamlit Docs](https://docs.streamlit.io/)
- [PEP 8 Style Guide](https://pep8.org/)
- [API IBGE](https://servicodados.ibge.gov.br/api/docs)

## 🏆 Reconhecimento

Todos os contribuidores serão reconhecidos! Suas contribuições farão parte da história do projeto.

## 📧 Contato

Para questões não cobertas aqui:
- Abra uma issue no GitHub
- Entre em contato com os mantenedores

---

**Obrigado por contribuir! 🎉**
