#!/usr/bin/env python3
"""
API Discovery Module
Descobre APIs e endpoints através de análise de scripts JavaScript
"""

import re
import json
import os
from urllib.parse import urlparse, urljoin
from collections import defaultdict

class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'

class APIDiscovery:
    def __init__(self, base_url, scripts_dir=None):
        """
        Inicializa o descobridor de APIs
        
        Args:
            base_url: URL base do site
            scripts_dir: Diretório com scripts coletados (opcional)
        """
        self.base_url = base_url
        self.scripts_dir = scripts_dir
        self.discovered_apis = []
        self.api_patterns = []
        self.websocket_urls = []
        self.graphql_endpoints = []
        
        # Padrões para encontrar APIs
        self.setup_patterns()
    
    def setup_patterns(self):
        """Configura padrões regex para encontrar APIs"""
        # Fetch API
        self.patterns = {
            'fetch': [
                r"fetch\(['\"]([^'\"]+)['\"]",
                r"fetch\(['\"]([^'\"]+)['\"].*?\)",
                r"fetch\(`([^`]+)`",
            ],
            'axios': [
                r"axios\.(get|post|put|delete|patch)\(['\"]([^'\"]+)['\"]",
                r"axios\(['\"]([^'\"]+)['\"]",
            ],
            'xhr': [
                r"\.open\(['\"](GET|POST|PUT|DELETE|PATCH)['\"],\s*['\"]([^'\"]+)['\"]",
                r"xhr\.open\(['\"](GET|POST|PUT|DELETE|PATCH)['\"],\s*['\"]([^'\"]+)['\"]",
            ],
            'jquery_ajax': [
                r"\$\.ajax\([^)]*url:\s*['\"]([^'\"]+)['\"]",
                r"\$\.(get|post|put|delete)\(['\"]([^'\"]+)['\"]",
            ],
            'websocket': [
                r"new\s+WebSocket\(['\"]([^'\"]+)['\"]",
                r"WebSocket\(['\"]([^'\"]+)['\"]",
            ],
            'graphql': [
                r"['\"]/graphql['\"]",
                r"['\"]/api/graphql['\"]",
                r"graphqlEndpoint:\s*['\"]([^'\"]+)['\"]",
            ],
            'api_paths': [
                r"['\"]/api/([^'\"]+)['\"]",
                r"['\"]/v\d+/([^'\"]+)['\"]",
                r"baseURL:\s*['\"]([^'\"]+)['\"]",
                r"apiUrl:\s*['\"]([^'\"]+)['\"]",
            ],
            'rest_endpoints': [
                r"['\"](/api/[^'\"]+)['\"]",
                r"['\"](/v\d+/[^'\"]+)['\"]",
                r"['\"](/rest/[^'\"]+)['\"]",
            ]
        }
    
    def analyze_script_content(self, content, script_url=None):
        """Analisa conteúdo de um script JavaScript"""
        found_apis = []
        
        # Fetch API
        for pattern in self.patterns['fetch']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                url = match.group(1) if match.lastindex >= 1 else match.group(0)
                if url and not url.startswith('javascript:'):
                    found_apis.append({
                        'type': 'fetch',
                        'url': self.normalize_url(url),
                        'method': 'GET',  # Default, pode ser POST também
                        'source': script_url or 'inline'
                    })
        
        # Axios
        for pattern in self.patterns['axios']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                if len(match.groups()) >= 2:
                    method = match.group(1).upper()
                    url = match.group(2)
                else:
                    method = 'GET'
                    url = match.group(1) if match.lastindex >= 1 else match.group(0)
                
                if url and not url.startswith('javascript:'):
                    found_apis.append({
                        'type': 'axios',
                        'url': self.normalize_url(url),
                        'method': method,
                        'source': script_url or 'inline'
                    })
        
        # XMLHttpRequest
        for pattern in self.patterns['xhr']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                method = match.group(1).upper() if match.lastindex >= 1 else 'GET'
                url = match.group(2) if match.lastindex >= 2 else match.group(1)
                
                if url and not url.startswith('javascript:'):
                    found_apis.append({
                        'type': 'xhr',
                        'url': self.normalize_url(url),
                        'method': method,
                        'source': script_url or 'inline'
                    })
        
        # jQuery AJAX
        for pattern in self.patterns['jquery_ajax']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                url = match.group(1) if match.lastindex >= 1 else match.group(0)
                if url and not url.startswith('javascript:'):
                    found_apis.append({
                        'type': 'jquery',
                        'url': self.normalize_url(url),
                        'method': 'GET',
                        'source': script_url or 'inline'
                    })
        
        # WebSocket
        for pattern in self.patterns['websocket']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                url = match.group(1) if match.lastindex >= 1 else match.group(0)
                if url:
                    self.websocket_urls.append({
                        'url': self.normalize_url(url),
                        'source': script_url or 'inline'
                    })
        
        # GraphQL
        for pattern in self.patterns['graphql']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                if match.lastindex >= 1:
                    url = match.group(1)
                else:
                    url = '/graphql'  # Default
                
                self.graphql_endpoints.append({
                    'url': self.normalize_url(url),
                    'source': script_url or 'inline'
                })
        
        # REST Endpoints genéricos
        for pattern in self.patterns['rest_endpoints']:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                url = match.group(1) if match.lastindex >= 1 else match.group(0)
                if url and not url.startswith('javascript:'):
                    found_apis.append({
                        'type': 'rest',
                        'url': self.normalize_url(url),
                        'method': 'GET',
                        'source': script_url or 'inline'
                    })
        
        return found_apis
    
    def normalize_url(self, url):
        """Normaliza URL relativa para absoluta"""
        if url.startswith('http://') or url.startswith('https://'):
            return url
        elif url.startswith('//'):
            return f"https:{url}"
        elif url.startswith('/'):
            return urljoin(self.base_url, url)
        else:
            return urljoin(self.base_url, '/' + url)
    
    def analyze_scripts_directory(self, scripts_dir):
        """Analisa todos os scripts em um diretório"""
        if not os.path.exists(scripts_dir):
            return []
        
        all_apis = []
        
        # Procura arquivos JavaScript
        for root, dirs, files in os.walk(scripts_dir):
            for file in files:
                if file.endswith(('.js', '.jsx', '.mjs')):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            script_url = filepath.replace(scripts_dir, '').lstrip('/')
                            apis = self.analyze_script_content(content, script_url)
                            all_apis.extend(apis)
                    except Exception as e:
                        pass
        
        return all_apis
    
    def analyze_scripts_list(self, scripts):
        """Analisa lista de scripts (URLs ou conteúdo)"""
        all_apis = []
        
        import requests
        
        for script in scripts:
            if isinstance(script, dict):
                script_url = script.get('url', '')
                script_content = script.get('content', '')
            else:
                script_url = script if isinstance(script, str) else ''
                script_content = ''
            
            # Se tem conteúdo, analisa diretamente
            if script_content:
                apis = self.analyze_script_content(script_content, script_url)
                all_apis.extend(apis)
            # Se é URL, tenta baixar
            elif script_url and script_url.startswith('http'):
                try:
                    response = requests.get(script_url, timeout=5)
                    if response.status_code == 200:
                        apis = self.analyze_script_content(response.text, script_url)
                        all_apis.extend(apis)
                except:
                    pass
        
        return all_apis
    
    def discover(self, scripts=None, scripts_dir=None):
        """Executa descoberta de APIs"""
        print(f"{Colors.BLUE}[*]{Colors.RESET} Iniciando descoberta de APIs...")
        
        all_apis = []
        
        # Analisa diretório de scripts se fornecido
        if scripts_dir:
            print(f"{Colors.BLUE}[*]{Colors.RESET} Analisando scripts em: {scripts_dir}")
            apis = self.analyze_scripts_directory(scripts_dir)
            all_apis.extend(apis)
        
        # Analisa lista de scripts se fornecida
        if scripts:
            print(f"{Colors.BLUE}[*]{Colors.RESET} Analisando {len(scripts)} scripts...")
            apis = self.analyze_scripts_list(scripts)
            all_apis.extend(apis)
        
        # Remove duplicatas
        seen = set()
        unique_apis = []
        for api in all_apis:
            key = (api['url'], api.get('method', 'GET'))
            if key not in seen:
                seen.add(key)
                unique_apis.append(api)
        
        self.discovered_apis = unique_apis
        
        # Agrupa por tipo
        by_type = defaultdict(list)
        for api in unique_apis:
            by_type[api['type']].append(api)
        
        print(f"{Colors.GREEN}[+]{Colors.RESET} APIs descobertas: {len(unique_apis)}")
        print(f"{Colors.CYAN}[*]{Colors.RESET} Por tipo:")
        for api_type, apis in by_type.items():
            print(f"  {api_type}: {len(apis)}")
        
        if self.websocket_urls:
            print(f"{Colors.CYAN}[*]{Colors.RESET} WebSockets: {len(self.websocket_urls)}")
        
        if self.graphql_endpoints:
            print(f"{Colors.CYAN}[*]{Colors.RESET} GraphQL endpoints: {len(self.graphql_endpoints)}")
        
        return {
            'apis': unique_apis,
            'websockets': self.websocket_urls,
            'graphql': self.graphql_endpoints,
            'total': len(unique_apis),
            'by_type': dict(by_type)
        }
    
    def get_report(self):
        """Gera relatório em texto"""
        report = "API DISCOVERY REPORT\n"
        report += "=" * 60 + "\n\n"
        
        report += f"Total de APIs descobertas: {len(self.discovered_apis)}\n\n"
        
        # Agrupa por tipo
        by_type = defaultdict(list)
        for api in self.discovered_apis:
            by_type[api['type']].append(api)
        
        for api_type, apis in by_type.items():
            report += f"\n{api_type.upper()} APIs ({len(apis)}):\n"
            report += "-" * 60 + "\n"
            for api in apis[:20]:  # Limita a 20 por tipo
                report += f"  {api.get('method', 'GET')} {api['url']}\n"
                if api.get('source'):
                    report += f"    Fonte: {api['source']}\n"
        
        if self.websocket_urls:
            report += f"\nWEBSOCKETS ({len(self.websocket_urls)}):\n"
            report += "-" * 60 + "\n"
            for ws in self.websocket_urls[:10]:
                report += f"  {ws['url']}\n"
                if ws.get('source'):
                    report += f"    Fonte: {ws['source']}\n"
        
        if self.graphql_endpoints:
            report += f"\nGRAPHQL ENDPOINTS ({len(self.graphql_endpoints)}):\n"
            report += "-" * 60 + "\n"
            for gql in self.graphql_endpoints[:10]:
                report += f"  {gql['url']}\n"
                if gql.get('source'):
                    report += f"    Fonte: {gql['source']}\n"
        
        return report

def main():
    """Função principal para uso via CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description='API Discovery')
    parser.add_argument('url', help='URL base do site')
    parser.add_argument('-d', '--dir', help='Diretório com scripts', default=None)
    parser.add_argument('-o', '--output', help='Arquivo de saída', default=None)
    
    args = parser.parse_args()
    
    discovery = APIDiscovery(args.url, args.dir)
    results = discovery.discover(scripts_dir=args.dir)
    
    report = discovery.get_report()
    print("\n" + report)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n{Colors.GREEN}[+]{Colors.RESET} Relatório salvo em: {args.output}")

if __name__ == '__main__':
    main()

