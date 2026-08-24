# 🧭 PiScout

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Status](https://img.shields.io/badge/status-em_desenvolvimento-orange.svg)
![Crawl4AI](https://img.shields.io/badge/Crawl4AI-Scraping-lightgrey.svg)
![OpenAI SDK](https://img.shields.io/badge/OpenAI_SDK-DeepSeek-blueviolet.svg)

O PiScout é uma ferramenta de linha de comando (CLI) focada em inteligência de mercado B2B. Ele automatiza a extração de conteúdo de sites alvo (Target) convertendo-os em Markdown limpo e, em seguida, utiliza a API do DeepSeek para cruzar esses dados com o perfil interno de uma empresa base (Source, neste caso, a PiJunior), gerando relatórios estratégicos estruturados de sinergia e oportunidades de vendas.

O projeto foi construído com a finalidade de otimizar a prospecção comercial e automatizar pesquisas de mercado iniciais. A arquitetura atual é monolítica baseada em um único script assíncrono (`piscout.py`). Por ser uma prova de conceito focada em entrega de valor rápido de análise, o código atual não possui testes automatizados, abstração complexa de dados ou persistência em banco de dados, atuando exclusivamente através de I/O em arquivos de texto locais.

## Funcionalidades e Módulos

| Item | Descrição |
|---|---|
| **Motor de Scraping (`Crawl4AI`)** | Extração assíncrona de páginas web, gerenciando execução de JS e convertendo o DOM em Markdown estruturado livre de ruídos. |
| **Integração LLM (`openai`)** | Conexão adaptada com a API do DeepSeek, processando os Markdowns brutos para extrair insumos analíticos e insights de negócio. |
| **Pipeline CLI (`argparse`)** | Interface de linha de comando que orquestra todo o fluxo, permitindo customizar a URL alvo, o prompt de sistema e os arquivos de I/O de forma modular. |
| **Prompt Estratégico** | Engenharia de prompt focada em simular uma consultoria sênior, resultando em propostas de valor (pitch de vendas), gaps de tecnologia e integrações B2B diretas. |

## Como Executar

### Pré-requisitos
* Python 3.9 ou superior instalado no sistema.
* Uma chave de API válida do DeepSeek.
* Navegador Chromium (que será instalado via framework Playwright durante o setup).

### Passos gerais

```bash
# 1. Clone o repositório (ou crie a pasta do projeto se estiver configurando manualmente)
git clone [https://github.com/sua-org/piscout.git](https://github.com/sua-org/piscout.git)
cd piscout

# 2. Crie e ative um ambiente virtual (recomendado)
python -m venv venv
source venv/bin/activate  # No Windows use: venv\Scripts\activate

# 3. Instale as bibliotecas base Python necessárias
pip install -r requirements.txt

# 4. Configure obrigatoriamente os recursos internos do motor de Scraping (Playwright)
crawl4ai-setup
python -m playwright install --with-deps chromium # Execute caso não tenha instalado o Playwright corretamente no setup

# 5. Valide se a instalação do Crawler foi bem-sucedida (opcional, mas recomendado)
crawl4ai-doctor

# 6. Configure suas credenciais de ambiente
echo "DEEPSEEK_API_KEY=sua_chave_sk_aqui" > .env

# 7. Capture o .md da empresa source usando a CLI nativa do Crawl4AI
crwl https://minha-empresa.com --deep-crawl bfs --max-pages 10 > sua-empresa.md

# 8. Rode o projeto passando a URL da empresa alvo (Target) e os arquivos base:
python piscout.py https://empresa-alvo.com --prompt prompt.txt --source sua-empresa.md --output relatorio_benchmark.md

# Dica 1: Alternativamente, você pode deixar o PiScout raspar a Source de forma automática usando a flag:
# python piscout.py [https://empresa-alvo.com](https://empresa-alvo.com) --source-url [https://minha-empresa.com](https://minha-empresa.com)

# Dica 2: Para visualizar todos os parâmetros opcionais, utilize:
python piscout.py --help