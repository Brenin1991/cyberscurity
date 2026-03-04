#!/usr/bin/env python3
"""
Security Headers Analyzer
Analisa headers de segurança HTTP e gera score de segurança
"""

import requests
from urllib.parse import urlparse
import json

class SecurityHeadersAnalyzer:
    def __init__(self, url, timeout=10):
        self.url = url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Headers importantes para verificar
        self.important_headers = {
            'X-Frame-Options': {
                'description': 'Proteção contra clickjacking',
                'good_values': ['DENY', 'SAMEORIGIN'],
                'required': True
            },
            'Content-Security-Policy': {
                'description': 'Proteção contra XSS e injection',
                'good_values': ['*'],  # Qualquer valor é bom
                'required': True
            },
            'Strict-Transport-Security': {
                'description': 'Força uso de HTTPS',
                'good_values': ['*'],
                'required': True
            },
            'X-Content-Type-Options': {
                'description': 'Previne MIME type sniffing',
                'good_values': ['nosniff'],
                'required': True
            },
            'X-XSS-Protection': {
                'description': 'Proteção XSS (legado)',
                'good_values': ['1; mode=block', '1'],
                'required': False
            },
            'Referrer-Policy': {
                'description': 'Controla informações do referrer',
                'good_values': ['no-referrer', 'strict-origin-when-cross-origin'],
                'required': False
            },
            'Permissions-Policy': {
                'description': 'Controla features do navegador',
                'good_values': ['*'],
                'required': False
            }
        }
        
        self.results = {}
        self.score = 0
        self.max_score = 0
    
    def analyze(self):
        """Analisa os headers de segurança"""
        try:
            response = self.session.get(self.url, timeout=self.timeout, allow_redirects=True)
            headers = dict(response.headers)
            
            issues = []
            warnings = []
            present_headers = []
            
            # Verifica cada header importante
            for header_name, config in self.important_headers.items():
                self.max_score += 1 if config['required'] else 0.5
                
                if header_name in headers:
                    header_value = headers[header_name]
                    present_headers.append({
                        'name': header_name,
                        'value': header_value,
                        'description': config['description']
                    })
                    
                    # Verifica se o valor é adequado
                    if config['good_values'] == ['*']:
                        # Qualquer valor é bom
                        self.score += 1 if config['required'] else 0.5
                    elif header_value.upper() in [v.upper() for v in config['good_values']]:
                        self.score += 1 if config['required'] else 0.5
                    else:
                        warnings.append({
                            'header': header_name,
                            'value': header_value,
                            'issue': f"Valor '{header_value}' pode não ser ideal. Valores recomendados: {', '.join(config['good_values'])}"
                        })
                else:
                    # Header ausente
                    if config['required']:
                        issues.append({
                            'header': header_name,
                            'severity': 'HIGH',
                            'description': f"Header '{header_name}' ausente. {config['description']}"
                        })
                    else:
                        warnings.append({
                            'header': header_name,
                            'issue': f"Header '{header_name}' ausente (recomendado)"
                        })
            
            # Verifica HTTPS
            if not self.url.startswith('https://'):
                warnings.append({
                    'header': 'HTTPS',
                    'issue': 'Site não usa HTTPS'
                })
            else:
                # Verifica se redireciona HTTP para HTTPS
                http_url = self.url.replace('https://', 'http://')
                try:
                    http_response = self.session.get(http_url, timeout=5, allow_redirects=False)
                    if http_response.status_code not in [301, 302, 307, 308]:
                        warnings.append({
                            'header': 'HTTPS',
                            'issue': 'HTTP não redireciona para HTTPS'
                        })
                except:
                    pass
            
            # Calcula score percentual
            score_percent = (self.score / self.max_score * 100) if self.max_score > 0 else 0
            
            self.results = {
                'url': self.url,
                'score': round(score_percent, 1),
                'max_score': self.max_score,
                'current_score': self.score,
                'present_headers': present_headers,
                'missing_headers': [h for h in self.important_headers.keys() 
                                  if h not in [ph['name'] for ph in present_headers]],
                'issues': issues,
                'warnings': warnings,
                'all_headers': headers
            }
            
            return self.results
            
        except Exception as e:
            self.results = {
                'url': self.url,
                'error': str(e),
                'score': 0
            }
            return self.results
    
    def get_report(self):
        """Gera relatório em texto"""
        if 'error' in self.results:
            return f"Erro ao analisar {self.url}: {self.results['error']}"
        
        report = f"""
=== ANALISE DE HEADERS DE SEGURANCA ===
URL: {self.url}
Score de Seguranca: {self.results['score']}% ({self.results['current_score']}/{self.results['max_score']})

HEADERS PRESENTES:
"""
        for header in self.results['present_headers']:
            report += f"  [OK] {header['name']}: {header['value']}\n"
            report += f"    {header['description']}\n\n"
        
        if self.results['missing_headers']:
            report += "\nHEADERS AUSENTES:\n"
            for header_name in self.results['missing_headers']:
                config = self.important_headers[header_name]
                severity = "CRITICO" if config['required'] else "RECOMENDADO"
                report += f"  [X] {header_name} ({severity})\n"
                report += f"    {config['description']}\n\n"
        
        if self.results['issues']:
            report += "\nPROBLEMAS ENCONTRADOS:\n"
            for issue in self.results['issues']:
                report += f"  [{issue['severity']}] {issue['description']}\n"
        
        if self.results['warnings']:
            report += "\nAVISOS:\n"
            for warning in self.results['warnings']:
                report += f"  [!] {warning.get('header', 'N/A')}: {warning['issue']}\n"
        
        return report
    
    def save_results(self, filename='security_headers_report.json'):
        """Salva resultados em JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        return filename

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Analisa headers de segurança HTTP')
    parser.add_argument('url', help='URL para analisar')
    parser.add_argument('-o', '--output', help='Arquivo para salvar resultados JSON')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("SECURITY HEADERS ANALYZER")
    print("=" * 60)
    print(f"\nAnalisando: {args.url}\n")
    
    analyzer = SecurityHeadersAnalyzer(args.url)
    results = analyzer.analyze()
    
    print(analyzer.get_report())
    
    if args.output:
        analyzer.save_results(args.output)
        print(f"\nResultados salvos em: {args.output}")

if __name__ == '__main__':
    main()

