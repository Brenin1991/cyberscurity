#!/usr/bin/env python3
"""
Testador de Endpoints
Testa endpoints encontrados no scraping para verificar vulnerabilidades
e validar se API keys/tokens estão ativos
"""

import requests
import json
import sys
import argparse
import os
import re
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

class Colors:
    """Cores para output no terminal"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class EndpointTester:
    def __init__(self, results_dir, threads=5, timeout=10):
        self.results_dir = results_dir
        self.threads = threads
        self.timeout = timeout
        self.results = []
        self.api_keys = []
        self.tokens = []
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def load_data(self):
        """Carrega dados do scraping"""
        # Carrega endpoints
        endpoints_path = os.path.join(self.results_dir, 'endpoints.txt')
        if os.path.exists(endpoints_path):
            with open(endpoints_path, 'r', encoding='utf-8') as f:
                self.endpoints = [line.strip() for line in f if line.strip() and line.strip().startswith('http')]
        else:
            self.endpoints = []
        
        # Carrega secrets do relatório de vulnerabilidades
        vuln_report = 'vulnerability_report.txt'
        if os.path.exists(vuln_report):
            with open(vuln_report, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extrai API keys
                api_key_matches = re.findall(r'API_KEY:"([^"]+)"', content)
                self.api_keys = list(set(api_key_matches))
                # Extrai tokens
                token_matches = re.findall(r'TOKEN:"([^"]+)"', content)
                self.tokens = list(set(token_matches))
        
        # Carrega scripts para extrair mais secrets
        scripts_path = os.path.join(self.results_dir, 'scripts.json')
        if os.path.exists(scripts_path):
            with open(scripts_path, 'r', encoding='utf-8') as f:
                scripts = json.load(f)
                for script in scripts:
                    if script.get('inline'):
                        content = script['inline']
                        # Busca mais API keys
                        api_matches = re.findall(r'api[_-]?key["\']?\s*[:=]\s*["\']([^"\']{20,})["\']', content, re.IGNORECASE)
                        self.api_keys.extend(api_matches)
                        # Busca mais tokens
                        token_matches = re.findall(r'token["\']?\s*[:=]\s*["\']([^"\']{32,})["\']', content, re.IGNORECASE)
                        self.tokens.extend(token_matches)
        
        self.api_keys = list(set(self.api_keys))
        self.tokens = list(set(self.tokens))
    
    def test_endpoint(self, endpoint):
        """Testa um endpoint específico"""
        # Limpa endpoint (remove parâmetros de rota)
        clean_endpoint = re.sub(r':\w+', 'test', endpoint)
        clean_endpoint = re.sub(r'\$', '', clean_endpoint)
        clean_endpoint = re.sub(r'\*', '', clean_endpoint)
        
        if not clean_endpoint.startswith('http'):
            return None
        
        result = {
            'endpoint': endpoint,
            'clean_endpoint': clean_endpoint,
            'status': None,
            'response_size': 0,
            'headers': {},
            'vulnerable': False,
            'issues': []
        }
        
        try:
            # Testa GET
            response = self.session.get(clean_endpoint, timeout=self.timeout, allow_redirects=False)
            result['status'] = response.status_code
            result['response_size'] = len(response.content)
            result['headers'] = dict(response.headers)
            
            # Verifica vulnerabilidades
            if response.status_code == 200:
                content = response.text.lower()
                
                # Verifica se retorna dados sensíveis
                if any(keyword in content for keyword in ['password', 'secret', 'key', 'token', 'api_key']):
                    result['vulnerable'] = True
                    result['issues'].append('Possível exposição de dados sensíveis')
                
                # Verifica se é uma API sem autenticação
                if '/api' in clean_endpoint.lower():
                    if response.status_code == 200 and len(response.content) > 100:
                        result['vulnerable'] = True
                        result['issues'].append('API endpoint pode estar exposto sem autenticação')
                
                # Verifica se retorna informações de erro
                if any(error in content for error in ['error', 'exception', 'traceback', 'stack trace']):
                    result['issues'].append('Possível vazamento de informações de erro')
            
            elif response.status_code == 401:
                result['issues'].append('Requer autenticação (bom sinal)')
            elif response.status_code == 403:
                result['issues'].append('Acesso negado (bom sinal)')
            elif response.status_code == 404:
                pass  # Normal
            elif response.status_code >= 500:
                result['issues'].append('Erro do servidor - possível vulnerabilidade')
            
        except requests.exceptions.Timeout:
            result['issues'].append('Timeout')
        except requests.exceptions.ConnectionError:
            result['issues'].append('Erro de conexão')
        except Exception as e:
            result['issues'].append(f'Erro: {str(e)[:50]}')
        
        return result
    
    def test_api_key(self, api_key):
        """Testa se uma API key está ativa"""
        # Endpoints comuns para testar API keys
        test_endpoints = [
            f"https://api.jonbet.bet.br/v1/test?api_key={api_key}",
            f"https://jonbet.bet.br/api/test?api_key={api_key}",
            f"https://jonbet.bet.br/api/v1/test?api_key={api_key}",
        ]
        
        results = []
        for endpoint in test_endpoints:
            try:
                response = self.session.get(endpoint, timeout=self.timeout)
                if response.status_code != 404:
                    results.append({
                        'api_key': api_key[:20] + '...',
                        'endpoint': endpoint,
                        'status': response.status_code,
                        'active': response.status_code == 200
                    })
            except:
                pass
        
        return results
    
    def test_token(self, token):
        """Testa se um token está ativo"""
        test_endpoints = [
            f"https://api.jonbet.bet.br/v1/user?token={token}",
            f"https://jonbet.bet.br/api/user?token={token}",
            f"https://jonbet.bet.br/auth/verify?token={token}",
        ]
        
        results = []
        for endpoint in test_endpoints:
            try:
                headers = {'Authorization': f'Bearer {token}'}
                response = self.session.get(endpoint, headers=headers, timeout=self.timeout)
                if response.status_code != 404:
                    results.append({
                        'token': token[:20] + '...',
                        'endpoint': endpoint,
                        'status': response.status_code,
                        'active': response.status_code == 200
                    })
            except:
                pass
        
        return results
    
    def test_sensitive_endpoints(self):
        """Testa endpoints sensíveis encontrados"""
        sensitive_keywords = ['api', 'auth', 'account', 'admin', 'config', 'settings', 'user']
        sensitive_endpoints = []
        
        for endpoint in self.endpoints:
            # Pula endpoints inválidos
            if not endpoint.startswith('http'):
                continue
            if any(char in endpoint for char in [':', '$', '*', '<', '>', '{', '}']):
                continue
            if endpoint.endswith('.png') or endpoint.endswith('.svg') or endpoint.endswith('.ico'):
                continue
            
            if any(keyword in endpoint.lower() for keyword in sensitive_keywords):
                sensitive_endpoints.append(endpoint)
        
        print(f"{Colors.BLUE}[*]{Colors.RESET} Testando {len(sensitive_endpoints)} endpoints sensíveis...\n")
        
        vulnerable = []
        tested = 0
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = {executor.submit(self.test_endpoint, ep): ep for ep in sensitive_endpoints[:50]}  # Limita a 50
            
            for future in as_completed(futures):
                tested += 1
                result = future.result()
                if result:
                    self.results.append(result)
                    if result['vulnerable'] or result['issues']:
                        vulnerable.append(result)
                    
                    if tested % 10 == 0:
                        print(f"{Colors.BLUE}[*]{Colors.RESET} Testados: {tested}/{len(sensitive_endpoints[:50])}", end='\r')
        
        print(f"\n{Colors.GREEN}[+]{Colors.RESET} Teste de endpoints completo!")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Endpoints vulneráveis encontrados: {len(vulnerable)}\n")
        
        return vulnerable
    
    def test_credentials(self):
        """Testa se API keys e tokens estão ativos"""
        if not self.api_keys and not self.tokens:
            print(f"{Colors.YELLOW}[!]{Colors.RESET} Nenhuma API key ou token encontrado para testar")
            return
        
        print(f"{Colors.BLUE}[*]{Colors.RESET} Testando credenciais encontradas...\n")
        
        active_credentials = []
        
        # Testa API keys
        if self.api_keys:
            print(f"{Colors.CYAN}[*]{Colors.RESET} Testando {len(self.api_keys)} API keys...")
            for api_key in self.api_keys[:5]:  # Limita a 5 para não fazer muitas requisições
                results = self.test_api_key(api_key)
                for result in results:
                    if result['active']:
                        active_credentials.append(result)
                        print(f"{Colors.RED}[!]{Colors.RESET} API Key ATIVA encontrada!")
                        print(f"  Key: {result['api_key']}")
                        print(f"  Endpoint: {result['endpoint']}")
                        print(f"  Status: {result['status']}\n")
        
        # Testa tokens
        if self.tokens:
            print(f"{Colors.CYAN}[*]{Colors.RESET} Testando {len(self.tokens)} tokens...")
            for token in self.tokens[:5]:  # Limita a 5
                results = self.test_token(token)
                for result in results:
                    if result['active']:
                        active_credentials.append(result)
                        print(f"{Colors.RED}[!]{Colors.RESET} Token ATIVO encontrado!")
                        print(f"  Token: {result['token']}")
                        print(f"  Endpoint: {result['endpoint']}")
                        print(f"  Status: {result['status']}\n")
        
        if not active_credentials:
            print(f"{Colors.GREEN}[+]{Colors.RESET} Nenhuma credencial ativa encontrada (ou endpoints de teste não existem)\n")
        
        return active_credentials
    
    def print_report(self, vulnerable_endpoints, active_credentials):
        """Imprime relatório dos testes"""
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}RELATÓRIO DE TESTES DE ENDPOINTS{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}\n")
        
        # Endpoints vulneráveis
        if vulnerable_endpoints:
            print(f"{Colors.BOLD}{Colors.RED}ENDPOINTS VULNERÁVEIS:{Colors.RESET}\n")
            for result in vulnerable_endpoints[:10]:
                print(f"{Colors.RED}[!]{Colors.RESET} {result['clean_endpoint']}")
                print(f"  Status: {result['status']}")
                print(f"  Tamanho resposta: {result['response_size']} bytes")
                if result['issues']:
                    for issue in result['issues']:
                        print(f"  {Colors.YELLOW}-{Colors.RESET} {issue}")
                print()
        
        # Credenciais ativas
        if active_credentials:
            print(f"{Colors.BOLD}{Colors.RED}CREDENCIAIS ATIVAS:{Colors.RESET}\n")
            for cred in active_credentials:
                print(f"{Colors.RED}[CRITICAL]{Colors.RESET} {cred.get('api_key') or cred.get('token')}")
                print(f"  Endpoint: {cred['endpoint']}")
                print(f"  Status: {cred['status']}")
                print()
        
        # Estatísticas
        print(f"{Colors.BOLD}Estatísticas:{Colors.RESET}")
        print(f"  Endpoints testados: {len(self.results)}")
        print(f"  Endpoints vulneráveis: {len(vulnerable_endpoints)}")
        print(f"  Credenciais ativas: {len(active_credentials)}")
        print()
    
    def save_report(self, filename='endpoint_test_report.txt', vulnerable_endpoints=None, active_credentials=None):
        """Salva relatório em arquivo"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("RELATÓRIO DE TESTES DE ENDPOINTS\n")
            f.write("="*80 + "\n\n")
            
            if vulnerable_endpoints:
                f.write("ENDPOINTS VULNERÁVEIS:\n\n")
                for result in vulnerable_endpoints:
                    f.write(f"Endpoint: {result['clean_endpoint']}\n")
                    f.write(f"Status: {result['status']}\n")
                    f.write(f"Tamanho: {result['response_size']} bytes\n")
                    if result['issues']:
                        f.write(f"Issues: {', '.join(result['issues'])}\n")
                    f.write("\n")
            
            if active_credentials:
                f.write("\nCREDENCIAIS ATIVAS:\n\n")
                for cred in active_credentials:
                    f.write(f"Tipo: {cred.get('api_key') and 'API Key' or 'Token'}\n")
                    f.write(f"Valor: {cred.get('api_key') or cred.get('token')}\n")
                    f.write(f"Endpoint: {cred['endpoint']}\n")
                    f.write(f"Status: {cred['status']}\n\n")
        
        print(f"{Colors.GREEN}[+]{Colors.RESET} Relatório salvo em {filename}")

def main():
    parser = argparse.ArgumentParser(
        description='Testador de Endpoints - Testa endpoints encontrados no scraping'
    )
    
    parser.add_argument(
        'results_dir',
        nargs='?',
        default='scrape_results',
        help='Diretório com os resultados do scraping (padrão: scrape_results)'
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
        default='endpoint_test_report.txt',
        help='Arquivo para salvar relatório'
    )
    parser.add_argument(
        '--test-credentials',
        action='store_true',
        help='Testa se API keys e tokens estão ativos'
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.results_dir):
        print(f"{Colors.RED}[-]{Colors.RESET} Diretório não encontrado: {args.results_dir}")
        sys.exit(1)
    
    print(f"{Colors.BOLD}{Colors.RED}AVISO: Use apenas em sistemas autorizados!{Colors.RESET}\n")
    
    tester = EndpointTester(args.results_dir, args.threads, args.timeout)
    tester.load_data()
    
    print(f"{Colors.BLUE}[*]{Colors.RESET} Endpoints carregados: {len(tester.endpoints)}")
    print(f"{Colors.BLUE}[*]{Colors.RESET} API Keys encontradas: {len(tester.api_keys)}")
    print(f"{Colors.BLUE}[*]{Colors.RESET} Tokens encontrados: {len(tester.tokens)}\n")
    
    # Testa endpoints
    vulnerable_endpoints = tester.test_sensitive_endpoints()
    
    # Testa credenciais se solicitado
    active_credentials = []
    if args.test_credentials:
        active_credentials = tester.test_credentials()
    
    # Imprime relatório
    tester.print_report(vulnerable_endpoints, active_credentials)
    
    # Salva relatório
    tester.save_report(args.output, vulnerable_endpoints, active_credentials)

if __name__ == '__main__':
    main()

