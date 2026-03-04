#!/usr/bin/env python3
"""
Broken Authentication Scanner
Testa vulnerabilidades de autenticação
"""

import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, urljoin
import re

class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'

class BrokenAuthScanner:
    def __init__(self, base_url, threads=10, timeout=5):
        """
        Inicializa o scanner de autenticação quebrada
        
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
        
        # Credenciais comuns para teste
        self.setup_credentials()
    
    def setup_credentials(self):
        """Configura credenciais comuns para teste"""
        # Usernames comuns
        self.common_usernames = [
            'admin', 'administrator', 'root', 'user', 'test', 'guest',
            'demo', 'admin1', 'admin123', 'user1', 'test1', 'manager'
        ]
        
        # Passwords comuns
        self.common_passwords = [
            'admin', 'password', '123456', 'password123', 'admin123',
            'root', 'test', '12345', '12345678', 'qwerty', 'letmein',
            'welcome', 'monkey', '1234567890', '1234567', 'password1'
        ]
        
        # Combinações username:password
        self.credentials = []
        for user in self.common_usernames[:5]:  # Limita para não ser muito agressivo
            for pwd in self.common_passwords[:5]:
                self.credentials.append((user, pwd))
    
    def test_brute_force(self, login_url, username, password):
        """Testa força bruta em login"""
        try:
            # Tenta diferentes formatos de login
            login_data = {
                'username': username,
                'password': password,
                'user': username,
                'pass': password,
                'email': username,
                'login': username,
            }
            
            response = self.session.post(
                login_url,
                data=login_data,
                timeout=self.timeout,
                allow_redirects=False
            )
            
            # Analisa resposta
            result = self.analyze_login_response(response, username, password)
            
            if result:
                return result
                
        except Exception as e:
            pass
        
        return None
    
    def analyze_login_response(self, response, username, password):
        """Analisa resposta de login"""
        response_text = response.text.lower()
        response_headers = str(response.headers).lower()
        
        # Indicadores de login bem-sucedido
        success_indicators = [
            'welcome',
            'dashboard',
            'logout',
            'profile',
            'account',
            'settings',
            'success',
            'redirect',
            'location: /dashboard',
            'location: /home',
            'location: /profile',
        ]
        
        # Indicadores de login falho
        failure_indicators = [
            'invalid',
            'incorrect',
            'wrong',
            'failed',
            'error',
            'try again',
            'login failed',
        ]
        
        # Verifica se login foi bem-sucedido
        if response.status_code in [200, 302, 301]:
            # Verifica indicadores de sucesso
            for indicator in success_indicators:
                if indicator in response_text or indicator in response_headers:
                    return {
                        'type': 'BRUTE_FORCE_SUCCESS',
                        'severity': 'CRITICAL',
                        'username': username,
                        'password': password,
                        'status': response.status_code,
                        'evidence': f'Login successful with weak credentials'
                    }
            
            # Se não tem indicadores de falha, pode ser sucesso
            has_failure = any(ind in response_text for ind in failure_indicators)
            if not has_failure and len(response.text) > 500:
                return {
                    'type': 'POSSIBLE_BRUTE_FORCE_SUCCESS',
                    'severity': 'HIGH',
                    'username': username,
                    'password': password,
                    'status': response.status_code,
                    'evidence': 'No failure indicators, possible successful login'
                }
        
        return None
    
    def test_account_enumeration(self, endpoint, username):
        """Testa enumeração de contas"""
        try:
            # Testa diferentes endpoints comuns
            test_urls = [
                f"{endpoint}?username={username}",
                f"{endpoint}?email={username}",
                f"{endpoint}?user={username}",
            ]
            
            for test_url in test_urls:
                response = self.session.get(test_url, timeout=self.timeout, allow_redirects=False)
                
                # Analisa resposta
                result = self.analyze_enumeration_response(response, username, test_url)
                
                if result:
                    return result
                    
        except Exception as e:
            pass
        
        return None
    
    def analyze_enumeration_response(self, response, username, url):
        """Analisa resposta para enumeração de contas"""
        response_text = response.text.lower()
        
        # Indicadores de conta existente
        exists_indicators = [
            'user exists',
            'email exists',
            'account exists',
            'already registered',
            'already taken',
            'user found',
        ]
        
        # Indicadores de conta não existente
        not_exists_indicators = [
            'user not found',
            'email not found',
            'account not found',
            'user does not exist',
        ]
        
        # Verifica se há diferença nas respostas
        for indicator in exists_indicators:
            if indicator in response_text:
                return {
                    'type': 'ACCOUNT_ENUMERATION',
                    'severity': 'MEDIUM',
                    'username': username,
                    'url': url,
                    'status': response.status_code,
                    'evidence': f'Account enumeration: {indicator}'
                }
        
        for indicator in not_exists_indicators:
            if indicator in response_text:
                return {
                    'type': 'ACCOUNT_ENUMERATION',
                    'severity': 'MEDIUM',
                    'username': username,
                    'url': url,
                    'status': response.status_code,
                    'evidence': f'Account enumeration: {indicator}'
                }
        
        # Verifica diferença no tempo de resposta (timing attack)
        if response.elapsed.total_seconds() > 1:
            return {
                'type': 'POSSIBLE_ACCOUNT_ENUMERATION',
                'severity': 'LOW',
                'username': username,
                'url': url,
                'status': response.status_code,
                'evidence': f'Different response time: {response.elapsed.total_seconds():.2f}s'
            }
        
        return None
    
    def test_password_policy(self, endpoint):
        """Testa política de senha"""
        try:
            # Testa senhas fracas
            weak_passwords = ['123', 'abc', 'password', 'qwerty']
            
            for weak_pwd in weak_passwords:
                test_data = {
                    'password': weak_pwd,
                    'password_confirm': weak_pwd,
                }
                
                response = self.session.post(endpoint, data=test_data, timeout=self.timeout, allow_redirects=False)
                
                # Verifica se aceitou senha fraca
                if response.status_code in [200, 302, 301]:
                    response_text = response.text.lower()
                    
                    # Se não menciona política de senha, pode ser vulnerável
                    policy_indicators = [
                        'password must',
                        'password should',
                        'password too short',
                        'password too weak',
                        'password requirements',
                    ]
                    
                    has_policy = any(ind in response_text for ind in policy_indicators)
                    
                    if not has_policy:
                        return {
                            'type': 'WEAK_PASSWORD_POLICY',
                            'severity': 'MEDIUM',
                            'endpoint': endpoint,
                            'test_password': weak_pwd,
                            'status': response.status_code,
                            'evidence': 'Weak password accepted without policy enforcement'
                        }
        except:
            pass
        
        return None
    
    def scan(self, login_endpoint=None, register_endpoint=None, reset_endpoint=None):
        """Executa scan de autenticação quebrada"""
        print(f"{Colors.BLUE}[*]{Colors.RESET} Iniciando Broken Authentication Scan em: {self.base_url}")
        
        vulnerabilities = []
        
        # Testa força bruta
        if login_endpoint:
            login_url = urljoin(self.base_url, login_endpoint)
            print(f"{Colors.BLUE}[*]{Colors.RESET} Testando força bruta em: {login_url}")
            
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = []
                
                for username, password in self.credentials:
                    future = executor.submit(self.test_brute_force, login_url, username, password)
                    futures.append(future)
                
                for future in as_completed(futures):
                    try:
                        result = future.result()
                        if result:
                            vulnerabilities.append(result)
                            print(f"{Colors.RED}[!]{Colors.RESET} Vulnerável: {result['type']}")
                    except Exception as e:
                        pass
        
        # Testa enumeração de contas
        if register_endpoint or reset_endpoint:
            endpoint = register_endpoint or reset_endpoint
            enum_url = urljoin(self.base_url, endpoint)
            print(f"{Colors.BLUE}[*]{Colors.RESET} Testando enumeração de contas em: {enum_url}")
            
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = []
                
                for username in self.common_usernames:
                    future = executor.submit(self.test_account_enumeration, enum_url, username)
                    futures.append(future)
                
                for future in as_completed(futures):
                    try:
                        result = future.result()
                        if result:
                            vulnerabilities.append(result)
                            print(f"{Colors.RED}[!]{Colors.RESET} Vulnerável: {result['type']}")
                    except Exception as e:
                        pass
        
        # Testa política de senha
        if register_endpoint:
            register_url = urljoin(self.base_url, register_endpoint)
            print(f"{Colors.BLUE}[*]{Colors.RESET} Testando política de senha em: {register_url}")
            
            result = self.test_password_policy(register_url)
            if result:
                vulnerabilities.append(result)
        
        self.vulnerabilities = vulnerabilities
        
        print(f"{Colors.GREEN}[+]{Colors.RESET} Scan completo! {len(vulnerabilities)} vulnerabilidades encontradas")
        
        return vulnerabilities

def main():
    """Função principal para uso via CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Broken Authentication Scanner')
    parser.add_argument('url', help='URL base')
    parser.add_argument('--login', help='Endpoint de login (ex: /login)')
    parser.add_argument('--register', help='Endpoint de registro (ex: /register)')
    parser.add_argument('--reset', help='Endpoint de reset de senha (ex: /reset)')
    parser.add_argument('-t', '--threads', type=int, default=10, help='Número de threads')
    parser.add_argument('--timeout', type=int, default=5, help='Timeout em segundos')
    
    args = parser.parse_args()
    
    scanner = BrokenAuthScanner(args.url, threads=args.threads, timeout=args.timeout)
    vulnerabilities = scanner.scan(
        login_endpoint=args.login,
        register_endpoint=args.register,
        reset_endpoint=args.reset
    )
    
    if vulnerabilities:
        print(f"\n{Colors.RED}[!]{Colors.RESET} VULNERABILIDADES ENCONTRADAS:")
        for vuln in vulnerabilities:
            print(f"  [{vuln['severity']}] {vuln['type']}")
            if 'username' in vuln:
                print(f"    Username: {vuln['username']}")
            if 'password' in vuln:
                print(f"    Password: {vuln['password']}")
            print(f"    Evidence: {vuln['evidence']}")
            print()

if __name__ == '__main__':
    main()

