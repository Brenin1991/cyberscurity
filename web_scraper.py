#!/usr/bin/env python3
"""
Web Scraper para Análise de Segurança
Extrai scripts, links, formulários, metadados e outros elementos de um site
para análise de vulnerabilidades.

AVISO: Use apenas em sistemas que você tem autorização para analisar.
"""

import requests
import sys
import argparse
from urllib.parse import urljoin, urlparse, urlunparse
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import json
import re
import time
from collections import defaultdict

class Colors:
    """Cores para output no terminal"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class WebScraper:
    def __init__(self, base_url, max_depth=2, max_pages=50, threads=5, timeout=10):
        self.base_url = base_url.rstrip('/')
        self.parsed_base = urlparse(self.base_url)
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.threads = threads
        self.timeout = timeout
        
        self.visited_urls = set()
        self.all_links = set()
        self.scripts = []
        self.stylesheets = []
        self.forms = []
        self.images = []
        self.metadata = {}
        self.technologies = set()
        self.endpoints = set()
        self.secrets = []
        self.comments = []
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def is_same_domain(self, url):
        """Verifica se a URL pertence ao mesmo domínio"""
        try:
            parsed = urlparse(url)
            return parsed.netloc == self.parsed_base.netloc or parsed.netloc == ''
        except:
            return False
    
    def normalize_url(self, url):
        """Normaliza URL"""
        if not url:
            return None
        
        # URL relativa
        if url.startswith('//'):
            url = self.parsed_base.scheme + ':' + url
        elif url.startswith('/'):
            url = urljoin(self.base_url, url)
        elif not url.startswith('http'):
            url = urljoin(self.base_url, url)
        
        # Remove fragmentos
        parsed = urlparse(url)
        normalized = urlunparse((parsed.scheme, parsed.netloc, parsed.path, 
                                parsed.params, parsed.query, ''))
        return normalized
    
    def extract_technologies(self, response):
        """Identifica tecnologias usadas"""
        headers = response.headers
        html = response.text
        
        # Framework/CMS
        if 'wp-content' in html or 'wp-includes' in html:
            self.technologies.add('WordPress')
        if 'joomla' in html.lower():
            self.technologies.add('Joomla')
        if 'drupal' in html.lower():
            self.technologies.add('Drupal')
        if 'laravel_session' in headers.get('Set-Cookie', ''):
            self.technologies.add('Laravel')
        if 'X-Powered-By' in headers:
            self.technologies.add(headers['X-Powered-By'])
        
        # Servidor web
        if 'Server' in headers:
            self.technologies.add(f"Server: {headers['Server']}")
        
        # Frameworks JS
        if 'react' in html.lower() or 'React' in html:
            self.technologies.add('React')
        if 'angular' in html.lower() or 'ng-' in html:
            self.technologies.add('Angular')
        if 'vue' in html.lower():
            self.technologies.add('Vue.js')
        if 'jquery' in html.lower():
            self.technologies.add('jQuery')
    
    def extract_secrets(self, content, url):
        """Procura por possíveis secrets/credenciais no código"""
        patterns = {
            'API Keys': [
                r'api[_-]?key["\']?\s*[:=]\s*["\']([a-zA-Z0-9_-]{20,})["\']',
                r'apikey["\']?\s*[:=]\s*["\']([a-zA-Z0-9_-]{20,})["\']',
            ],
            'Tokens': [
                r'token["\']?\s*[:=]\s*["\']([a-zA-Z0-9_-]{32,})["\']',
                r'access[_-]?token["\']?\s*[:=]\s*["\']([a-zA-Z0-9_-]{32,})["\']',
            ],
            'Passwords': [
                r'password["\']?\s*[:=]\s*["\']([^"\']{6,})["\']',
                r'pwd["\']?\s*[:=]\s*["\']([^"\']{6,})["\']',
            ],
            'AWS Keys': [
                r'AKIA[0-9A-Z]{16}',
                r'aws[_-]?access[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
            ],
            'Private Keys': [
                r'-----BEGIN (RSA |DSA |EC )?PRIVATE KEY-----',
            ],
        }
        
        for secret_type, pattern_list in patterns.items():
            for pattern in pattern_list:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    self.secrets.append({
                        'type': secret_type,
                        'url': url,
                        'match': match.group(0)[:100]  # Limita tamanho
                    })
    
    def extract_comments(self, content, url):
        """Extrai comentários do código"""
        # Comentários HTML
        html_comments = re.findall(r'<!--(.*?)-->', content, re.DOTALL)
        for comment in html_comments:
            if comment.strip():
                self.comments.append({
                    'type': 'HTML',
                    'url': url,
                    'content': comment.strip()[:200]
                })
        
        # Comentários JavaScript
        js_comments = re.findall(r'//(.*?)$|/\*(.*?)\*/', content, re.MULTILINE | re.DOTALL)
        for comment in js_comments:
            cmt = (comment[0] or comment[1]).strip()
            if cmt:
                self.comments.append({
                    'type': 'JavaScript',
                    'url': url,
                    'content': cmt[:200]
                })
    
    def extract_endpoints(self, content, url):
        """Extrai endpoints/APIs do código"""
        # URLs em JavaScript
        url_patterns = [
            r'["\'](https?://[^"\']+)["\']',
            r'["\'](/[^"\']+)["\']',
            r'url\s*[:=]\s*["\']([^"\']+)["\']',
            r'endpoint\s*[:=]\s*["\']([^"\']+)["\']',
            r'api\s*[:=]\s*["\']([^"\']+)["\']',
        ]
        
        for pattern in url_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                endpoint = match.group(1)
                if endpoint.startswith('/') or endpoint.startswith('http'):
                    normalized = self.normalize_url(endpoint)
                    if normalized and self.is_same_domain(normalized):
                        self.endpoints.add(normalized)
    
    def scrape_page(self, url, depth=0):
        """Faz scraping de uma página"""
        if url in self.visited_urls or depth > self.max_depth or len(self.visited_urls) >= self.max_pages:
            return None
        
        if not self.is_same_domain(url):
            return None
        
        self.visited_urls.add(url)
        
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()
            
            # Identifica tecnologias
            self.extract_technologies(response)
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extrai links
            for link in soup.find_all('a', href=True):
                href = link['href']
                normalized = self.normalize_url(href)
                if normalized:
                    self.all_links.add(normalized)
            
            # Extrai scripts
            for script in soup.find_all('script'):
                script_data = {
                    'url': url,
                    'src': None,
                    'inline': None,
                    'type': script.get('type', 'text/javascript')
                }
                
                if script.get('src'):
                    script_src = self.normalize_url(script['src'])
                    script_data['src'] = script_src
                    if script_src:
                        self.all_links.add(script_src)
                else:
                    script_data['inline'] = script.string[:500] if script.string else None
                    if script.string:
                        self.extract_secrets(script.string, url)
                        self.extract_comments(script.string, url)
                        self.extract_endpoints(script.string, url)
                
                self.scripts.append(script_data)
            
            # Extrai stylesheets
            for link in soup.find_all('link', rel='stylesheet'):
                href = link.get('href')
                if href:
                    css_url = self.normalize_url(href)
                    if css_url:
                        self.stylesheets.append({
                            'url': url,
                            'href': css_url
                        })
                        self.all_links.add(css_url)
            
            # Extrai formulários
            for form in soup.find_all('form'):
                form_data = {
                    'url': url,
                    'action': form.get('action', ''),
                    'method': form.get('method', 'GET').upper(),
                    'inputs': []
                }
                
                for input_tag in form.find_all(['input', 'textarea', 'select']):
                    input_data = {
                        'type': input_tag.get('type', 'text'),
                        'name': input_tag.get('name', ''),
                        'id': input_tag.get('id', ''),
                        'placeholder': input_tag.get('placeholder', ''),
                        'required': input_tag.has_attr('required')
                    }
                    form_data['inputs'].append(input_data)
                
                if form.get('action'):
                    action_url = self.normalize_url(form['action'])
                    if action_url:
                        self.endpoints.add(action_url)
                
                self.forms.append(form_data)
            
            # Extrai imagens
            for img in soup.find_all('img', src=True):
                img_src = self.normalize_url(img['src'])
                if img_src:
                    self.images.append({
                        'url': url,
                        'src': img_src,
                        'alt': img.get('alt', '')
                    })
                    self.all_links.add(img_src)
            
            # Extrai metadados
            meta_tags = soup.find_all('meta')
            for meta in meta_tags:
                name = meta.get('name') or meta.get('property') or meta.get('http-equiv')
                content = meta.get('content')
                if name and content:
                    if 'metadata' not in self.metadata:
                        self.metadata['metadata'] = {}
                    self.metadata['metadata'][name] = content
            
            # Extrai secrets e comentários do HTML
            self.extract_secrets(response.text, url)
            self.extract_comments(response.text, url)
            self.extract_endpoints(response.text, url)
            
            return {
                'url': url,
                'status': response.status_code,
                'title': soup.title.string if soup.title else '',
                'links_found': len(soup.find_all('a'))
            }
            
        except Exception as e:
            return {'url': url, 'error': str(e)}
    
    def download_resource(self, url, resource_type):
        """Baixa um recurso (script, CSS, etc)"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            if response.status_code == 200:
                content = response.text
                
                # Extrai informações adicionais
                self.extract_secrets(content, url)
                self.extract_comments(content, url)
                self.extract_endpoints(content, url)
                
                return {
                    'url': url,
                    'type': resource_type,
                    'size': len(content),
                    'content': content[:10000]  # Limita tamanho
                }
        except:
            return None
    
    def crawl(self):
        """Inicia o crawling do site"""
        print(f"{Colors.BLUE}[*]{Colors.RESET} Iniciando scraping de {self.base_url}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Profundidade máxima: {self.max_depth}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Páginas máximas: {self.max_pages}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Threads: {self.threads}\n")
        
        # Começa pela página inicial
        queue = [(self.base_url, 0)]
        results = []
        
        start_time = time.time()
        
        while queue and len(self.visited_urls) < self.max_pages:
            current_batch = []
            for _ in range(min(self.threads, len(queue), self.max_pages - len(self.visited_urls))):
                if queue:
                    current_batch.append(queue.pop(0))
            
            if not current_batch:
                break
            
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = {executor.submit(self.scrape_page, url, depth): (url, depth) 
                          for url, depth in current_batch}
                
                for future in as_completed(futures):
                    result = future.result()
                    if result and 'error' not in result:
                        results.append(result)
                        # Adiciona novos links à fila
                        for link in list(self.all_links)[:10]:  # Limita para não explodir
                            if link not in self.visited_urls:
                                normalized = self.normalize_url(link)
                                if normalized and self.is_same_domain(normalized):
                                    depth = futures[future][1] + 1
                                    if depth <= self.max_depth:
                                        queue.append((normalized, depth))
                    
                    print(f"{Colors.GREEN}[+]{Colors.RESET} Páginas processadas: {len(self.visited_urls)}/{self.max_pages}", end='\r')
        
        elapsed = time.time() - start_time
        print(f"\n{Colors.GREEN}[+]{Colors.RESET} Scraping completo!")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Tempo total: {elapsed:.2f}s")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Páginas visitadas: {len(self.visited_urls)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Links encontrados: {len(self.all_links)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Scripts encontrados: {len(self.scripts)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Formulários encontrados: {len(self.forms)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Endpoints encontrados: {len(self.endpoints)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Secrets encontrados: {len(self.secrets)}")
    
    def save_results(self, output_dir='scrape_results'):
        """Salva todos os resultados em arquivos organizados"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Salva links
        with open(os.path.join(output_dir, 'links.txt'), 'w', encoding='utf-8') as f:
            for link in sorted(self.all_links):
                f.write(f"{link}\n")
        
        # Salva scripts
        with open(os.path.join(output_dir, 'scripts.json'), 'w', encoding='utf-8') as f:
            json.dump(self.scripts, f, indent=2, ensure_ascii=False)
        
        # Salva formulários
        with open(os.path.join(output_dir, 'forms.json'), 'w', encoding='utf-8') as f:
            json.dump(self.forms, f, indent=2, ensure_ascii=False)
        
        # Salva endpoints
        with open(os.path.join(output_dir, 'endpoints.txt'), 'w', encoding='utf-8') as f:
            for endpoint in sorted(self.endpoints):
                f.write(f"{endpoint}\n")
        
        # Salva secrets
        if self.secrets:
            with open(os.path.join(output_dir, 'secrets.json'), 'w', encoding='utf-8') as f:
                json.dump(self.secrets, f, indent=2, ensure_ascii=False)
        
        # Salva comentários
        if self.comments:
            with open(os.path.join(output_dir, 'comments.json'), 'w', encoding='utf-8') as f:
                json.dump(self.comments, f, indent=2, ensure_ascii=False)
        
        # Salva tecnologias
        with open(os.path.join(output_dir, 'technologies.txt'), 'w', encoding='utf-8') as f:
            for tech in sorted(self.technologies):
                f.write(f"{tech}\n")
        
        # Salva metadados
        if self.metadata:
            with open(os.path.join(output_dir, 'metadata.json'), 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, indent=2, ensure_ascii=False)
        
        # Salva resumo
        summary = {
            'base_url': self.base_url,
            'pages_visited': len(self.visited_urls),
            'total_links': len(self.all_links),
            'scripts_found': len(self.scripts),
            'forms_found': len(self.forms),
            'endpoints_found': len(self.endpoints),
            'secrets_found': len(self.secrets),
            'technologies': list(self.technologies)
        }
        
        with open(os.path.join(output_dir, 'summary.json'), 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"\n{Colors.GREEN}[+]{Colors.RESET} Resultados salvos em {output_dir}/")
        print(f"  - links.txt: Todos os links encontrados")
        print(f"  - scripts.json: Scripts JavaScript")
        print(f"  - forms.json: Formulários HTML")
        print(f"  - endpoints.txt: Endpoints/APIs encontrados")
        if self.secrets:
            print(f"  - secrets.json: {Colors.YELLOW}Possíveis secrets encontrados!{Colors.RESET}")
        if self.comments:
            print(f"  - comments.json: Comentários do código")
        print(f"  - technologies.txt: Tecnologias identificadas")
        print(f"  - metadata.json: Metadados HTML")
        print(f"  - summary.json: Resumo do scraping")

def main():
    parser = argparse.ArgumentParser(
        description='Web Scraper para Análise de Segurança',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
AVISO: Use apenas em sistemas que você tem autorização para analisar.

Exemplos:
  python web_scraper.py http://example.com
  python web_scraper.py http://example.com -d 3 -p 100
  python web_scraper.py http://example.com -o meu_scrape
        """
    )
    
    parser.add_argument('url', help='URL do site para fazer scraping')
    parser.add_argument(
        '-d', '--depth',
        type=int,
        default=2,
        help='Profundidade máxima de crawling (padrão: 2)'
    )
    parser.add_argument(
        '-p', '--max-pages',
        type=int,
        default=50,
        help='Número máximo de páginas (padrão: 50)'
    )
    parser.add_argument(
        '-t', '--threads',
        type=int,
        default=5,
        help='Número de threads (padrão: 5)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=10,
        help='Timeout em segundos (padrão: 10)'
    )
    parser.add_argument(
        '-o', '--output',
        default='scrape_results',
        help='Diretório para salvar resultados (padrão: scrape_results)'
    )
    
    args = parser.parse_args()
    
    # Valida URL
    parsed = urlparse(args.url)
    if not parsed.scheme or not parsed.netloc:
        print(f"{Colors.RED}[-]{Colors.RESET} URL inválida. Use formato: http://example.com")
        sys.exit(1)
    
    # Cria scraper
    scraper = WebScraper(args.url, args.depth, args.max_pages, args.threads, args.timeout)
    
    # Executa scraping
    try:
        scraper.crawl()
        scraper.save_results(args.output)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!]{Colors.RESET} Scraping interrompido pelo usuário")
        scraper.save_results(args.output)
        sys.exit(0)

if __name__ == '__main__':
    main()

