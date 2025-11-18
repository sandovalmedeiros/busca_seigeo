# Busca SEI-GEO

Aplicação para automatização de download de mapas e dados geográficos dos portais IBGE e SEI-GEO (Bahia).

## 📋 Descrição

Este projeto contém ferramentas de automação web desenvolvidas para facilitar o acesso e download de:
- **Mapas Municipais** do Portal SEI-GEO da Bahia
- **Panoramas de Municípios** do Portal IBGE Cidades

O sistema utiliza automação de navegador (Playwright) integrado com interfaces web interativas (Streamlit) para proporcionar uma experiência simplificada de coleta de dados geográficos.

## 🌐 Portais Integrados

### SEI-GEO Bahia
- **URL**: https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo
- **Funcionalidade**: Mapas municipais digitais da Bahia
- **Dados Disponíveis**:
  - Mapas de 2010 (anteriores à Lei nº 12.057/2011)
  - Mapas municipais vigentes
  - Formato: PDF

### IBGE Cidades
- **URL**: https://cidades.ibge.gov.br/panorama-impresso
- **Funcionalidade**: Panoramas estatísticos de municípios brasileiros
- **Formato**: PDF

## 🚀 Estrutura do Projeto

```
busca_seigeo/
├── aplicacao/              # Aplicações Streamlit principais
│   ├── app.py             # Interface para download do IBGE
│   ├── app_seigeo.py      # Interface para consulta SEI-GEO
│   ├── ibge_*.py          # Scripts auxiliares IBGE
│   └── temp_downloads/    # Diretório temporário para downloads
│
├── teste_simples.py       # Script de teste básico SEI-GEO
├── teste_GPT_4_1.py       # Script avançado com download
├── teste2_seigeo.py       # Script com configuração Firefox
└── Endereço Mapas.txt     # Instruções e URLs dos portais
```

## 🛠️ Tecnologias Utilizadas

- **Python 3.12+**
- **Streamlit** - Interface web interativa
- **Playwright** - Automação de navegadores web
  - Suporte para Firefox e Chromium
  - Modo headless e visual
- **pytest-playwright** - Testes de automação

## 📦 Instalação

### Pré-requisitos
- Python 3.12 ou superior
- uv (gerenciador de pacotes Python) ou pip

### Passos de Instalação

1. **Clone o repositório**
   ```bash
   git clone <repository-url>
   cd busca_seigeo
   ```

2. **Instale as dependências**

   Usando uv (recomendado):
   ```bash
   cd aplicacao
   uv sync
   ```

   Ou usando pip:
   ```bash
   pip install -r requirements.txt
   ```

3. **Instale os navegadores do Playwright**
   ```bash
   playwright install
   ```

   Ou apenas Firefox:
   ```bash
   playwright install firefox
   ```

## 💻 Uso

### Aplicação Streamlit - IBGE

Interface web para download de panoramas do IBGE:

```bash
cd aplicacao
streamlit run app.py
```

**Funcionalidades:**
- Seleção de UF (estado)
- Seleção de município
- Download automático do PDF
- Visualização e download direto pela interface

### Aplicação Streamlit - SEI-GEO

Interface web para consulta de mapas da Bahia:

```bash
cd aplicacao
streamlit run app_seigeo.py
```

**Funcionalidades:**
- Busca de municípios da Bahia
- Download de mapas municipais em PDF
- Interface simplificada

### Scripts de Teste

#### Teste Simples (SEI-GEO)
```bash
python teste_simples.py
```
Acessa o portal SEI-GEO e verifica o carregamento do mapa.

#### Teste com Download (SEI-GEO)
```bash
python teste_GPT_4_1.py
```
Acessa o mapa, clica em uma feição e baixa o PDF associado.

#### Teste Firefox Avançado
```bash
python teste2_seigeo.py
```
Configuração completa do Firefox com preferências de download.

## 📖 Documentação dos Módulos

### app.py
Aplicação Streamlit para download de PDFs do IBGE.

**Função principal:** `baixar_pdf(cod_uf, cod_municipio)`
- Navega automaticamente pelo portal IBGE
- Seleciona UF e município
- Clica em "Carregar Dados" e "Iniciar Download"
- Salva o PDF em `temp_downloads/`

### app_seigeo.py
Aplicação Streamlit para o portal SEI-GEO da Bahia.

**Função principal:** `acessar_seigeo(municipio)`
- Acessa o portal SEI-GEO
- Realiza busca por município
- Tenta fazer download do PDF (em desenvolvimento)

### Scripts de Teste

**teste_simples.py**
- Testa acesso ao portal SEI-GEO
- Verifica carregamento do mapa
- Usa retry logic para elementos lentos

**teste_GPT_4_1.py**
- Clica em feições do mapa
- Captura links de PDF do popup
- Faz download automático

**teste2_seigeo.py**
- Configuração completa do Firefox
- Preferências de download
- User agent customizado

## ⚙️ Configuração

### Diretório de Downloads

Por padrão, os PDFs são salvos em:
- Aplicações Streamlit: `aplicacao/temp_downloads/`
- Scripts de teste: `downloads/` (criado automaticamente)

Para alterar o diretório de download, modifique a variável `temp_dir` nos scripts.

### Navegadores Suportados

- **Firefox** (recomendado para SEI-GEO)
- **Chromium** (usado no app IBGE)

## 🐛 Solução de Problemas

### Timeout ao carregar o portal
- Aumente o valor de `timeout` nas chamadas `page.goto()`
- Verifique sua conexão com a internet
- O portal SEI-GEO pode estar lento - execute novamente

### Elementos não encontrados
- Os seletores CSS podem ter mudado no portal
- Verifique os seletores atuais usando as DevTools do navegador
- Aumente os tempos de espera (`wait_for_timeout`)

### Downloads não funcionam
- Verifique se o diretório `temp_downloads/` existe
- Confirme as permissões de escrita
- Para Firefox, verifique as preferências em `firefox_user_prefs`

## 📝 Notas Importantes

### Portal SEI-GEO
- Requer interação com mapa ArcGIS
- Carregamento pode ser lento
- Links de PDF aparecem em popups ao clicar em feições
- Nem todas as feições têm PDF associado

### Portal IBGE
- Mais estável e previsível
- Seletores mais consistentes
- Download direto sem interação com mapa

## 🔄 Atualizações Futuras

- [ ] Adicionar suporte para mais estados no app IBGE
- [ ] Melhorar detecção de links de PDF no SEI-GEO
- [ ] Implementar cache de downloads
- [ ] Adicionar logging detalhado
- [ ] Criar testes automatizados
- [ ] Adicionar suporte para download em lote

## 📄 Licença

Este projeto é de código aberto. Verifique os termos de uso dos portais IBGE e SEI-GEO antes de fazer uso extensivo.

## 👥 Contribuindo

Contribuições são bem-vindas! Por favor:
1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📞 Suporte

Para problemas ou dúvidas:
- Abra uma issue no repositório
- Consulte a documentação dos portais originais
- Verifique os logs de erro do Playwright

## 🔗 Links Úteis

- [Portal SEI-GEO Bahia](https://portal.geo.sei.ba.gov.br/portal/apps/sites/#/seigeo/pages/mapas)
- [IBGE Cidades](https://cidades.ibge.gov.br/)
- [Documentação Playwright](https://playwright.dev/python/)
- [Documentação Streamlit](https://docs.streamlit.io/)
