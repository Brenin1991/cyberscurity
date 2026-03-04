#!/usr/bin/env python3
"""
Script para analisar resultados do dirb_scanner
Identifica padrões, rotas interessantes e conteúdo duplicado
"""

import re
import sys
from collections import Counter, defaultdict
from urllib.parse import urlparse

class Colors:
    """Cores para output no terminal"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def parse_results(filename):
    """Parse do arquivo de resultados"""
    results = []
    url_pattern = re.compile(r'\[(\d+)\] (https?://[^\s]+) \((\d+) bytes\) - (.+)')
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        base_url = None
        for line in lines:
            line = line.strip()
            if not line or line.startswith('='):
                continue
            
            # Extrai URL base do cabeçalho
            if 'Resultados do scan em' in line:
                base_url = line.split('Resultados do scan em ')[1].strip()
                continue
            
            # Parse da linha de resultado
            match = url_pattern.match(line)
            if match:
                status, url, length, info = match.groups()
                results.append({
                    'status': int(status),
                    'url': url,
                    'length': int(length),
                    'info': info,
                    'path': urlparse(url).path
                })
        
        return results, base_url
    except FileNotFoundError:
        print(f"{Colors.RED}[-]{Colors.RESET} Arquivo não encontrado: {filename}")
        sys.exit(1)
    except Exception as e:
        print(f"{Colors.RED}[-]{Colors.RESET} Erro ao ler arquivo: {e}")
        sys.exit(1)

def analyze_results(results, base_url):
    """Analisa os resultados e gera estatísticas"""
    if not results:
        print(f"{Colors.RED}[-]{Colors.RESET} Nenhum resultado encontrado!")
        return
    
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}ANÁLISE DE RESULTADOS{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}\n")
    
    print(f"{Colors.BLUE}[*]{Colors.RESET} URL base: {base_url}")
    print(f"{Colors.BLUE}[*]{Colors.RESET} Total de rotas encontradas: {len(results)}\n")
    
    # Estatísticas por status code
    status_counts = Counter(r['status'] for r in results)
    print(f"{Colors.BOLD}{Colors.YELLOW}Status Codes:{Colors.RESET}")
    for status, count in sorted(status_counts.items()):
        color = Colors.GREEN if status == 200 else Colors.YELLOW if status in [301, 302, 403] else Colors.RED
        print(f"  {color}[{status}]{Colors.RESET}: {count} rotas")
    print()
    
    # Tamanhos de conteúdo
    lengths = [r['length'] for r in results]
    length_counts = Counter(lengths)
    print(f"{Colors.BOLD}{Colors.YELLOW}Tamanhos de Conteúdo:{Colors.RESET}")
    print(f"  Menor: {min(lengths)} bytes")
    print(f"  Maior: {max(lengths)} bytes")
    print(f"  Média: {sum(lengths) // len(lengths)} bytes")
    print()
    
    # Conteúdo duplicado (mesmo tamanho)
    duplicate_sizes = {size: count for size, count in length_counts.items() if count > 1}
    if duplicate_sizes:
        print(f"{Colors.BOLD}{Colors.YELLOW}[!] Conteudo Duplicado (mesmo tamanho):{Colors.RESET}")
        for size, count in sorted(duplicate_sizes.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {size} bytes: {count} rotas")
            # Mostra exemplos
            examples = [r['path'] for r in results if r['length'] == size][:3]
            print(f"    Exemplos: {', '.join(examples)}")
        print()
    
    # Rotas interessantes
    print(f"{Colors.BOLD}{Colors.GREEN}Rotas Interessantes:{Colors.RESET}")
    
    # Arquivos de sistema/configuração
    system_files = ['robots.txt', 'sitemap.xml', '.htaccess', 'web.config', 'config.php']
    system_routes = [r for r in results if any(f in r['path'].lower() for f in system_files)]
    if system_routes:
        print(f"\n  {Colors.CYAN}Arquivos de Sistema/Config:{Colors.RESET}")
        for r in system_routes:
            print(f"    {Colors.GREEN}[{r['status']}]{Colors.RESET} {r['path']} ({r['length']} bytes)")
    
    # Rotas administrativas
    admin_keywords = ['admin', 'administrator', 'login', 'register', 'dashboard', 'panel']
    admin_routes = [r for r in results if any(kw in r['path'].lower() for kw in admin_keywords)]
    if admin_routes:
        print(f"\n  {Colors.CYAN}Rotas Administrativas/Autenticação:{Colors.RESET}")
        for r in admin_routes:
            print(f"    {Colors.GREEN}[{r['status']}]{Colors.RESET} {r['path']} ({r['length']} bytes)")
    
    # Rotas de API
    api_keywords = ['api', 'rest', 'graphql', 'v1', 'v2', 'endpoint']
    api_routes = [r for r in results if any(kw in r['path'].lower() for kw in api_keywords)]
    if api_routes:
        print(f"\n  {Colors.CYAN}Possíveis APIs:{Colors.RESET}")
        for r in api_routes:
            print(f"    {Colors.GREEN}[{r['status']}]{Colors.RESET} {r['path']} ({r['length']} bytes)")
    
    # Rotas com tamanhos únicos (potencialmente conteúdo único)
    unique_sizes = [r for r in results if length_counts[r['length']] == 1]
    if unique_sizes:
        print(f"\n  {Colors.CYAN}Rotas com Conteúdo Único (tamanho único):{Colors.RESET}")
        # Ordena por tamanho (maiores primeiro)
        unique_sizes_sorted = sorted(unique_sizes, key=lambda x: x['length'], reverse=True)
        for r in unique_sizes_sorted[:10]:  # Top 10
            print(f"    {Colors.GREEN}[{r['status']}]{Colors.RESET} {r['path']} ({r['length']} bytes)")
    
    # Rotas por extensão
    extensions = defaultdict(list)
    for r in results:
        path = r['path']
        if '.' in path:
            ext = path.split('.')[-1].lower()
            if ext and len(ext) <= 5:  # Filtra extensões válidas
                extensions[ext].append(r)
    
    if extensions:
        print(f"\n  {Colors.CYAN}Rotas por Extensão:{Colors.RESET}")
        for ext, routes in sorted(extensions.items(), key=lambda x: len(x[1]), reverse=True)[:5]:
            print(f"    .{ext}: {len(routes)} rotas")
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}")

def main():
    if len(sys.argv) < 2:
        print(f"{Colors.RED}[-]{Colors.RESET} Uso: python analyze_results.py <arquivo_resultados.txt>")
        print(f"Exemplo: python analyze_results.py resultados.txt")
        sys.exit(1)
    
    filename = sys.argv[1]
    results, base_url = parse_results(filename)
    analyze_results(results, base_url)

if __name__ == '__main__':
    main()

