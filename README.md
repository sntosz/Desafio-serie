# Desafio Técnico — Geoprocessamento Sanesul

Este projeto é uma aplicação web interativa voltada ao geoprocessamento desenvolvida como solução para o desafio técnico. A aplicação permite a manipulação de dados geoespaciais e possibilita aos usuários visualizar, criar, editar e excluir elementos geográficos, tudo diretamente no mapa.

## 🚀 Funcionalidades

- **Visualização Interativa**: Mapa integrado focado em Campo Grande - MS.
- **Importação e Exportação**: Suporte a leitura e download de arquivos GeoJSON.
- **Operações CRUD**:
  - **Create**: Ferramentas de desenho para adicionar pontos, linhas e polígonos.
  - **Read**: Visualização de popups com propriedades dos elementos, coordenadas, e uma tabela de dados resumo.
  - **Update**: Painel lateral dedicado para edição de propriedades (nome, descrição e endereço).
  - **Delete**: Exclusão de elementos criados pelo usuário.
- **Requisito Sanesul (Campo Grande/MS)**: Exibição hard-coded das duas unidades requeridas da Sanesul com suas coordenadas e popups informativos:
  - **Sede Administrativa**: Rua Dr. Zerbini, 421 - Chácara Cachoeira
  - **Laboratório Central**: Rua Estrela do Sul, 300 - Vilas Boas

## 🛠️ Tecnologias Utilizadas

A stack escolhida visa rapidez de desenvolvimento e excelente integração com dados geográficos e visualização:

- **Linguagem**: Python 3
- **Framework Front-end / UI**: [Streamlit](https://streamlit.io/)
- **Biblioteca de Mapas**: [Folium](https://python-visualization.github.io/folium/) & [Leaflet.js](https://leafletjs.com/)
- **Integração Streamlit-Folium**: `streamlit-folium`
- **Manipulação de Dados**: `pandas`, `json`

Decidi utilizar Streamlit com Folium porque fornecem uma interface rápida e reativa para prototipagem e visualização de dados geográficos no ecossistema Python, sem a necessidade de configurar um backend separado. O estado da aplicação (`st.session_state`) funciona como o "banco de dados" em memória para este desafio.

## 📦 Como Instalar e Executar

### Pré-requisitos
- Ter o **Python 3.9+** instalado no seu sistema.

### Passo a passo

1. **Clone este repositório** ou descompacte o arquivo zip fornecido.
   `git clone <URL_DO_REPOSITORIO>`
   `cd desafio-tecnico-geoprocessamento`

2. **Crie e ative um ambiente virtual** (opcional, mas recomendado).

3. **Instale as dependências** listadas no arquivo `requirements.txt`:
   `pip install -r requirements.txt`

4. **Execute a aplicação Streamlit**:
   `streamlit run src/app.py`

5. O servidor será iniciado e abrirá a aplicação automaticamente no seu navegador no endereço `http://localhost:8501`.

## 💡 Como Usar a Aplicação

1. **Importação**: Use o menu lateral esquerdo para fazer upload do arquivo de exemplo `dados/exemplo.geojson`.
2. **Desenho**: Use os ícones no canto superior esquerdo do mapa para desenhar novos polígonos, linhas ou pontos. Assim que você desenhar, o elemento será adicionado.
3. **Edição**: Selecione um elemento no painel de edição para mudar seu nome e descrição, ou para removê-lo.
4. **Exportação**: Baixe o estado atualizado do mapa usando o botão "Baixar Dados Atuais (GeoJSON)" na barra lateral.

---
Desenvolvido para o Desafio Técnico de Geoprocessamento.
