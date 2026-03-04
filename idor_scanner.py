#!/usr/bin/env python3
"""
IDOR (Insecure Direct Object Reference) Scanner
Testa acesso não autorizado a recursos
"""

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, urljoin
import re

class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'

class IDORScanner:
    def __init__(self, base_url, threads=10, timeout=5):
        """
        Inicializa o scanner de IDOR
        
        Args:
            base_url: URL base
            threads: Número de threads
            timeout: Timeout para requisições
        """
        self.base_url = base_url.rstrip('/')
        self.threads = threads
        self.timeout = timeout
        self.vulnerabilities = []
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def test_idor(self, url, test_id, original_id=None):
        """Testa acesso a um ID específico"""
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=False)
            
            # Analisa resposta
            result = self.analyze_response(response, url, test_id, original_id)
            
            if result:
                return result
                
        except Exception as e:
            pass
        
        return None
    
    def analyze_response(self, response, url, test_id, original_id):
        """Analisa resposta para detectar IDOR"""
        # Se retornou 200 e não é erro, pode ser vulnerável
        if response.status_code == 200:
            # Verifica se a resposta contém dados (não é página de erro)
            if len(response.text) > 100:
                # Verifica se contém indicadores de dados sensíveis
                sensitive_indicators = [
                    'email',
                    'username',
                    'password',
                    'phone',
                    'address',
                    'credit',
                    'card',
                    'ssn',
                    'cpf',
                    'id',
                    'user_id',
                    'account',
                    'balance',
                    'amount',
                ]
                
                response_lower = response.text.lower()
                found_indicators = [ind for ind in sensitive_indicators if ind in response_lower]
                
                if found_indicators:
                    return {
                        'type': 'IDOR',
                        'severity': 'HIGH',
                        'url': url,
                        'test_id': test_id,
                        'original_id': original_id,
                        'status': response.status_code,
                        'response_size': len(response.text),
                        'indicators': found_indicators[:5]
                    }
        
        # Se retornou 403 mas deveria retornar 401 (indica que o recurso existe)
        if response.status_code == 403:
            return {
                'type': 'POSSIBLE_IDOR',
                'severity': 'MEDIUM',
                'url': url,
                'test_id': test_id,
                'original_id': original_id,
                'status': response.status_code,
                'evidence': 'Resource exists but access forbidden (may be IDOR if authorization is weak)'
            }
        
        return None
    
    def enumerate_ids(self, base_url, id_pattern, start=1, end=100):
        """Enumera IDs para testar"""
        ids = []
        
        # Padrões comuns de ID
        if id_pattern == 'numeric':
            ids = list(range(start, end + 1))
        elif id_pattern == 'uuid':
            # Gera alguns UUIDs de exemplo
            import uuid
            ids = [str(uuid.uuid4()) for _ in range(10)]
        elif id_pattern == 'sequential':
            ids = [f"{i:04d}" for i in range(start, end + 1)]
        elif id_pattern == 'hex':
            ids = [f"{i:x}" for i in range(start, min(end + 1, 1000))]
        
        return ids
    
    def scan_endpoint(self, endpoint_template, id_pattern='numeric', start=1, end=100):
        """Escaneia um endpoint para IDOR"""
        print(f"{Colors.BLUE}[*]{Colors.RESET} Escaneando endpoint: {endpoint_template}")
        
        # Gera IDs para testar
        test_ids = self.enumerate_ids(self.base_url, id_pattern, start, end)
        
        # Primeiro, tenta acessar um ID conhecido (se fornecido)
        original_id = test_ids[0] if test_ids else None
        
        vulnerabilities = []
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = []
            
            for test_id in test_ids[:50]:  # Limita a 50 IDs
                # Substitui {id} no template
                url = endpoint_template.replace('{id}', str(test_id))
                url = urljoin(self.base_url, url)
                
                future = executor.submit(self.test_idor, url, test_id, original_id)
                futures.append(future)
            
            for future in as_completed(futures):
                try:
                    result = future.result()
                    if result:
                        vulnerabilities.append(result)
                        print(f"{Colors.RED}[!]{Colors.RESET} Vulnerável: {result['url']}")
                except Exception as e:
                    pass
        
        return vulnerabilities
    
    def scan(self, endpoints=None):
        """Executa scan de IDOR"""
        print(f"{Colors.BLUE}[*]{Colors.RESET} Iniciando IDOR Scan em: {self.base_url}")
        
        if not endpoints:
            # Endpoints comuns para testar IDOR
            endpoints = [
                {'template': '/api/users/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
                {'template': '/api/user/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
                {'template': '/users/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
                {'template': '/api/accounts/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
                {'template': '/api/files/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
                {'template': '/api/documents/{id}', 'pattern': 'numeric', 'start': 1, 'end': 100},
            ]
        
        all_vulnerabilities = []
        
        for endpoint_config in endpoints:
            template = endpoint_config.get('template', '')
            pattern = endpoint_config.get('pattern', 'numeric')
            start = endpoint_config.get('start', 1)
            end = endpoint_config.get('end', 100)
            
            vulns = self.scan_endpoint(template, pattern, start, end)
            all_vulnerabilities.extend(vulns)
        
        self.vulnerabilities = all_vulnerabilities
        
        print(f"{Colors.GREEN}[+]{Colors.RESET} Scan completo! {len(all_vulnerabilities)} vulnerabilidades encontradas")
        
        return all_vulnerabilities

def main():
    """Função principal para uso via CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description='IDOR Scanner')
    parser.add_argument('url', help='URL base')
    parser.add_argument('-e', '--endpoint', help='Endpoint template (ex: /api/users/{id})')
    parser.add_argument('-t', '--threads', type=int, default=10, help='Número de threads')
    parser.add_argument('--timeout', type=int, default=5, help='Timeout em segundos')
    
    args = parser.parse_args()
    
    scanner = IDORScanner(args.url, threads=args.threads, timeout=args.timeout)
    
    endpoints = None
    if args.endpoint:
        endpoints = [{'template': args.endpoint, 'pattern': 'numeric', 'start': 1, 'end': 100}]
    
    vulnerabilities = scanner.scan(endpoints)
    
    if vulnerabilities:
        print(f"\n{Colors.RED}[!]{Colors.RESET} VULNERABILIDADES ENCONTRADAS:")
        for vuln in vulnerabilities:
            print(f"  [{vuln['severity']}] {vuln['type']}")
            print(f"    URL: {vuln['url']}")
            print(f"    Test ID: {vuln['test_id']}")
            if vuln.get('indicators'):
                print(f"    Indicadores: {', '.join(vuln['indicators'])}")
            print()

if __name__ == '__main__':
    main()

