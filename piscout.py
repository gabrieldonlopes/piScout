import argparse
import asyncio
import os
import sys
from dotenv import load_dotenv
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import PruningContentFilter
from openai import AsyncOpenAI

# Carrega as variáveis do arquivo .env
load_dotenv()

# Configura o cliente DeepSeek
client = AsyncOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1"
)

async def extrair_e_limpar_site(url: str, max_depth: int = 1, max_pages: int = 3) -> str:
    """Navega no site, limpa ruídos (CSS, JS, Menus) e retorna o texto útil."""
    print(f"[*] Iniciando rastreio e limpeza na URL: {url} ...")
    
    strategy = BFSDeepCrawlStrategy(max_depth=max_depth, max_pages=max_pages, include_external=False)
    
    filtro_conteudo = PruningContentFilter(threshold=0.45, threshold_type="dynamic", min_word_threshold=15)

    md_generator = DefaultMarkdownGenerator(
        content_filter=filtro_conteudo,
        options={"ignore_links": True, "ignore_images": True}
    )
    
    config = CrawlerRunConfig(
        deep_crawl_strategy=strategy,
        markdown_generator=md_generator,
        excluded_tags=['nav', 'footer', 'aside', 'form', 'header', 'iframe'],
        remove_overlay_elements=True,
    )

    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun(url=url, config=config)
        texto_completo = ""
        
        if not isinstance(results, list):
            results = [results]
            
        for res in results:
            if res.success:
                texto_completo += f"\n\n--- Página: {res.url} ---\n\n"
                if hasattr(res.markdown, 'fit_markdown') and res.markdown.fit_markdown:
                    texto_completo += res.markdown.fit_markdown
                else:
                    texto_completo += res.markdown.raw_markdown if hasattr(res.markdown, 'raw_markdown') else ""
                    
        print(f"[*] Extração concluída! Tamanho do texto limpo: {len(texto_completo)} caracteres.")
        return texto_completo

async def gerar_benchmark_deepseek(prompt_sistema, source_md, target_md):
    """Fase 3: Pós-processamento - Envia para a IA analisar"""
    print("[*] Iniciando análise estratégica com IA (DeepSeek)...")
    
    prompt_usuario = f"""
    --- DADOS DA SOURCE ---
    {source_md}
    
    --- DADOS DA EMPRESA TARGET ---
    {target_md}
    
    Por favor, gere o relatório de Benchmark e Sinergia agora.
    """

    response = await client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": prompt_usuario}
        ],
        temperature=0.7 
    )
    
    return response.choices[0].message.content

async def main():
    # ---------------------------------------------------------
    # CONFIGURAÇÃO DO CLI (ARGPARSE)
    # ---------------------------------------------------------
    parser = argparse.ArgumentParser(description="PiScout - Analisador B2B e Gerador de Benchmark")
    
    parser.add_argument("target_url", help="URL do site da empresa alvo (Target)")
    parser.add_argument("--source-url", help="URL da sua empresa (Source). Se passado, irá extrair os dados e salvar no arquivo .md", default=None)
    parser.add_argument("--source", default="pijunior.md", help="Arquivo .md da sua empresa (Padrão: pijunior.md)")
    parser.add_argument("--prompt", default="prompt.txt", help="Arquivo .txt com o prompt do sistema (Padrão: prompt.txt)")
    parser.add_argument("--output", default="relatorio_benchmark.md", help="Nome do arquivo de saída (Padrão: relatorio_benchmark.md)")
    
    args = parser.parse_args()

    # ---------------------------------------------------------
    # LEITURA DO PROMPT
    # ---------------------------------------------------------
    if not os.path.exists(args.prompt):
        print(f"[!] Erro: Arquivo de prompt '{args.prompt}' não foi encontrado.")
        sys.exit(1)

    with open(args.prompt, "r", encoding="utf-8") as f:
        prompt_sistema = f.read()

    # ---------------------------------------------------------
    # FASE 1: OBTENÇÃO DA SOURCE (Por URL ou por Arquivo local)
    # ---------------------------------------------------------
    if args.source_url:
        print(f"[*] Opção --source-url ativada. Extraindo dados da Source: {args.source_url}")
        # Recomenda-se um max_pages maior para mapear bem a sua própria empresa
        source_md = await extrair_e_limpar_site(args.source_url, max_depth=2, max_pages=5)
        
        # Salva o arquivo localmente para reuso futuro
        with open(args.source, "w", encoding="utf-8") as f:
            f.write(source_md)
        print(f"[*] Dados da Source salvos em '{args.source}' para reuso futuro.")
    else:
        print(f"[*] Lendo dados locais da Source do arquivo: {args.source}")
        if not os.path.exists(args.source):
            print(f"[!] Erro: Arquivo source '{args.source}' não encontrado. Use --source-url para extraí-lo da web.")
            sys.exit(1)
            
        with open(args.source, "r", encoding="utf-8") as f:
            source_md = f.read()

    # ---------------------------------------------------------
    # FASE 2: OBTENÇÃO DA TARGET
    # ---------------------------------------------------------
    target_md = await extrair_e_limpar_site(args.target_url)

    # ---------------------------------------------------------
    # FASE 3: ANÁLISE LLM E SALVAMENTO
    # ---------------------------------------------------------
    resultado_benchmark = await gerar_benchmark_deepseek(prompt_sistema, source_md, target_md)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(resultado_benchmark)
        
    print(f"[✓] Sucesso! Relatório gerado e salvo em: {args.output}")

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())