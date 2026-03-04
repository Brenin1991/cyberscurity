#!/usr/bin/env python3
"""
Script de brute force de diretórios similar ao dirb
Carrega wordlist de uma URL e testa rotas em um servidor web
"""

import requests
import sys
import argparse
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import hashlib

class Colors:
    """Cores para output no terminal"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class DirbScanner:
    def __init__(self, base_url, wordlist_source, threads=10, timeout=5):
        self.base_url = base_url.rstrip('/')
        self.wordlist_source = wordlist_source  # Pode ser URL ou caminho de arquivo
        self.threads = threads
        self.timeout = timeout
        self.wordlist = []
        self.results = []
        self.content_hashes = {}  # Para detectar conteúdo duplicado
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def load_wordlist(self):
        """Carrega a wordlist de URL ou arquivo local"""
        import os
        
        print(f"{Colors.BLUE}[*]{Colors.RESET} Carregando wordlist de {self.wordlist_source}...")
        
        # Verifica se é arquivo local
        if os.path.exists(self.wordlist_source):
            try:
                with open(self.wordlist_source, 'r', encoding='utf-8', errors='ignore') as f:
                    self.wordlist = [line.strip() for line in f if line.strip()]
                print(f"{Colors.GREEN}[+]{Colors.RESET} Wordlist carregada: {len(self.wordlist)} palavras")
                return True
            except Exception as e:
                print(f"{Colors.RED}[-]{Colors.RESET} Erro ao carregar wordlist do arquivo: {e}")
                return False
        else:
            # Tenta carregar de URL
            try:
                response = requests.get(self.wordlist_source, timeout=10)
                response.raise_for_status()
                self.wordlist = [line.strip() for line in response.text.split('\n') if line.strip()]
                print(f"{Colors.GREEN}[+]{Colors.RESET} Wordlist carregada: {len(self.wordlist)} palavras")
                return True
            except requests.RequestException as e:
                print(f"{Colors.RED}[-]{Colors.RESET} Erro ao carregar wordlist da URL: {e}")
                return False
    
    def test_route(self, word):
        """Testa uma rota específica"""
        url = urljoin(self.base_url + '/', word)
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=False)
            status_code = response.status_code
            content_length = len(response.content)
            content_hash = hashlib.md5(response.content).hexdigest()[:8]
            
            # Detecta conteúdo duplicado
            duplicate_info = ''
            if content_hash in self.content_hashes:
                duplicate_info = f' [DUPLICATE: {self.content_hashes[content_hash]}]'
            else:
                self.content_hashes[content_hash] = word
            
            # Códigos de status interessantes
            if status_code in [200, 201, 202, 204]:
                info = 'SUCCESS' + duplicate_info
                return (word, status_code, content_length, info, content_hash)
            elif status_code in [301, 302, 303, 307, 308]:
                location = response.headers.get('Location', 'N/A')
                info = f'REDIRECT -> {location}' + duplicate_info
                return (word, status_code, content_length, info, content_hash)
            elif status_code == 403:
                info = 'FORBIDDEN' + duplicate_info
                return (word, status_code, content_length, info, content_hash)
            elif status_code == 401:
                info = 'UNAUTHORIZED' + duplicate_info
                return (word, status_code, content_length, info, content_hash)
            elif status_code == 500:
                info = 'SERVER ERROR' + duplicate_info
                return (word, status_code, content_length, info, content_hash)
            else:
                return None
        except requests.exceptions.Timeout:
            return None
        except requests.exceptions.RequestException:
            return None
    
    def scan(self):
        """Executa o scan de todas as rotas"""
        if not self.wordlist:
            print(f"{Colors.RED}[-]{Colors.RESET} Wordlist vazia!")
            return
        
        print(f"{Colors.BLUE}[*]{Colors.RESET} Iniciando scan em {self.base_url}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Threads: {self.threads}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Total de rotas a testar: {len(self.wordlist)}\n")
        
        start_time = time.time()
        tested = 0
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            # Submete todas as tarefas
            future_to_word = {executor.submit(self.test_route, word): word for word in self.wordlist}
            
            # Processa resultados conforme completam
            for future in as_completed(future_to_word):
                tested += 1
                word = future_to_word[future]
                
                try:
                    result = future.result()
                    if result:
                        word, status, length, info, content_hash = result
                        self.results.append(result)
                        self.print_result(word, status, length, info)
                except Exception as e:
                    pass
                
                # Mostra progresso a cada 100 requisições
                if tested % 100 == 0:
                    elapsed = time.time() - start_time
                    rate = tested / elapsed if elapsed > 0 else 0
                    print(f"{Colors.BLUE}[*]{Colors.RESET} Progresso: {tested}/{len(self.wordlist)} ({rate:.1f} req/s)", end='\r')
        
        elapsed = time.time() - start_time
        print(f"\n{Colors.GREEN}[+]{Colors.RESET} Scan completo!")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Tempo total: {elapsed:.2f}s")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Rotas encontradas: {len(self.results)}")
    
    def print_result(self, word, status, length, info):
        """Imprime resultado formatado"""
        status_color = Colors.GREEN if status == 200 else Colors.YELLOW if status in [301, 302, 403] else Colors.RED
        url = urljoin(self.base_url + '/', word)
        print(f"{status_color}[{status}]{Colors.RESET} {url:<60} ({length} bytes) - {info}")
    
    def save_results(self, filename='results.txt'):
        """Salva resultados em arquivo"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Resultados do scan em {self.base_url}\n")
                f.write("=" * 80 + "\n\n")
                for result in self.results:
                    if result:
                        word, status, length, info, content_hash = result
                        url = urljoin(self.base_url + '/', word)
                        f.write(f"[{status}] {url} ({length} bytes) - {info}\n")
            print(f"{Colors.GREEN}[+]{Colors.RESET} Resultados salvos em {filename}")
        except Exception as e:
            print(f"{Colors.RED}[-]{Colors.RESET} Erro ao salvar resultados: {e}")

def main():
    parser = argparse.ArgumentParser(
        description='Scanner de diretórios similar ao dirb',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python dirb_scanner.py http://example.com
  python dirb_scanner.py http://example.com -t 20
  python dirb_scanner.py http://example.com -w custom_wordlist.txt
  python dirb_scanner.py http://example.com -o results.txt
        """
    )
    
    parser.add_argument('url', help='URL base para scan (ex: http://example.com)')
    parser.add_argument(
        '-w', '--wordlist',
        default='https://raw.githubusercontent.com/v0re/dirb/master/wordlists/common.txt',
        help='URL ou caminho do arquivo wordlist (padrão: dirb common.txt)'
    )
    parser.add_argument(
        '-t', '--threads',
        type=int,
        default=10,
        help='Número de threads (padrão: 10)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=5,
        help='Timeout em segundos (padrão: 5)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Arquivo para salvar resultados'
    )
    
    args = parser.parse_args()
    
    # Valida URL
    parsed = urlparse(args.url)
    if not parsed.scheme or not parsed.netloc:
        print(f"{Colors.RED}[-]{Colors.RESET} URL inválida. Use formato: http://example.com")
        sys.exit(1)
    
    # Cria scanner
    scanner = DirbScanner(args.url, args.wordlist, args.threads, args.timeout)
    
    # Carrega wordlist
    if not scanner.load_wordlist():
        sys.exit(1)
    
    # Executa scan
    try:
        scanner.scan()
        
        # Salva resultados se solicitado
        if args.output:
            scanner.save_results(args.output)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!]{Colors.RESET} Scan interrompido pelo usuário")
        if args.output and scanner.results:
            scanner.save_results(args.output)
        sys.exit(0)

if __name__ == '__main__':
    main()

