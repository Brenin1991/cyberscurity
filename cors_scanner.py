#!/usr/bin/env python3
"""
CORS Misconfiguration Scanner
Testa configurações CORS perigosas
"""

import requests
from urllib.parse import urlparse

class CORSScanner:
    def __init__(self, url, timeout=10):
        self.url = url
        self.timeout = timeout
        self.vulnerabilities = []
        
        self.session = requests.Session()
    
    def test_cors(self):
        """Testa configuração CORS"""
        parsed = urlparse(self.url)
        origin = f"{parsed.scheme}://evil.com"
        
        headers = {
            'Origin': origin,
            'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'X-Requested-With'
        }
        
        try:
            # Testa preflight request
            response = self.session.options(self.url, headers=headers, timeout=self.timeout)
            
            cors_headers = {
                'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
                'Access-Control-Allow-Credentials': response.headers.get('Access-Control-Allow-Credentials'),
                'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
                'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers')
            }
            
            issues = []
            
            # Verifica se permite qualquer origem
            if cors_headers['Access-Control-Allow-Origin'] == '*':
                issues.append({
                    'severity': 'HIGH',
                    'issue': "CORS permite qualquer origem (*)",
                    'description': "Qualquer site pode fazer requisições para este endpoint"
                })
            
            # Verifica se permite credenciais com origem wildcard
            if cors_headers['Access-Control-Allow-Origin'] == '*' and cors_headers['Access-Control-Allow-Credentials'] == 'true':
                issues.append({
                    'severity': 'CRITICAL',
                    'issue': "CORS permite credenciais com origem wildcard",
                    'description': "Configuração extremamente perigosa! Permite acesso a credenciais de qualquer origem"
                })
            
            # Verifica se reflete a origem
            if cors_headers['Access-Control-Allow-Origin'] == origin:
                issues.append({
                    'severity': 'HIGH',
                    'issue': "CORS reflete a origem da requisição",
                    'description': "Qualquer origem pode ser aceita, permitindo acesso de sites maliciosos"
                })
            
            # Verifica se permite métodos perigosos
            if cors_headers['Access-Control-Allow-Methods']:
                dangerous_methods = ['PUT', 'DELETE', 'PATCH']
                for method in dangerous_methods:
                    if method in cors_headers['Access-Control-Allow-Methods']:
                        issues.append({
                            'severity': 'MEDIUM',
                            'issue': f"CORS permite método perigoso: {method}",
                            'description': f"Permite requisições {method} de outras origens"
                        })
            
            self.vulnerabilities = issues
            return {
                'url': self.url,
                'cors_headers': cors_headers,
                'vulnerable': len(issues) > 0,
                'issues': issues
            }
            
        except Exception as e:
            return {
                'url': self.url,
                'error': str(e),
                'vulnerable': False
            }

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Scanner de CORS')
    parser.add_argument('url', help='URL para testar')
    
    args = parser.parse_args()
    
    scanner = CORSScanner(args.url)
    result = scanner.test_cors()
    
    print(f"CORS Headers encontrados:")
    for key, value in result.get('cors_headers', {}).items():
        print(f"  {key}: {value}")
    
    if result.get('issues'):
        print(f"\nProblemas encontrados: {len(result['issues'])}")
        for issue in result['issues']:
            print(f"  [{issue['severity']}] {issue['issue']}")

if __name__ == '__main__':
    main()

