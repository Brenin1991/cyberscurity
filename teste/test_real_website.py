#!/usr/bin/env python3
"""
Script de Teste Real de Vulnerabilidades
Testa vulnerabilidades reais em um website
"""

import requests
import json
import urllib.parse
from urllib.parse import urlparse, urljoin
import time
from datetime import datetime
from typing import Dict, List, Optional
import re

class RealWebsiteTester:
    """Classe para testar vulnerabilidades reais em websites"""
    
    def __init__(self, target_url: str):
        self.target_url = target_url.rstrip('/')
        self.results = {
            "target": target_url,
            "timestamp": datetime.now().isoformat(),
            "vulnerabilities": []
        }
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def log_vulnerability(self, name: str, severity: str, description: str, 
                         evidence: str, payload: str = None):
        """Registra vulnerabilidade encontrada"""
        vuln = {
            "name": name,
            "severity": severity,
            "description": description,
            "evidence": evidence,
            "payload": payload,
            "status": "VULNERABLE" if severity in ["CRITICAL", "HIGH"] else "POTENTIALLY VULNERABLE"
        }
        self.results["vulnerabilities"].append(vuln)
        print(f"\n{'='*70}")
        print(f"🔴 VULNERABILIDADE ENCONTRADA: {name}")
        print(f"{'='*70}")
        print(f"Severidade: {severity}")
        print(f"Descrição: {description}")
        print(f"Evidência: {evidence}")
        if payload:
            print(f"Payload usado: {payload}")
        print(f"{'='*70}\n")
    
    def test_open_redirect(self) -> bool:
        """Testa vulnerabilidade de Open Redirect"""
        print("\n🔍 Testando Open Redirect...")
        
        test_paths = [
            "/redirect",
            "/redirect?url=",
            "/login?redirect=",
            "/auth?return=",
            "/callback?url=",
            "/?redirect=",
            "/?return=",
            "/?url="
        ]
        
        malicious_url = "https://evil-attacker.com/test"
        
        for path in test_paths:
            try:
                # Teste 1: URL completa maliciosa
                test_url = f"{self.target_url}{path}{urllib.parse.quote(malicious_url)}"
                response = self.session.get(test_url, allow_redirects=False, timeout=10)
                
                if response.status_code in [301, 302, 307, 308]:
                    location = response.headers.get("Location", "")
                    if "evil-attacker.com" in location or malicious_url in location:
                        self.log_vulnerability(
                            "Open Redirect",
                            "MEDIUM",
                            f"O endpoint {path} permite redirecionamento para URLs externas",
                            f"Redireciona para: {location}",
                            test_url
                        )
                        return True
                
                # Teste 2: Protocolo relativo
                test_url2 = f"{self.target_url}{path}//evil-attacker.com"
                response2 = self.session.get(test_url2, allow_redirects=False, timeout=10)
                
                if response2.status_code in [301, 302, 307, 308]:
                    location2 = response2.headers.get("Location", "")
                    if "evil-attacker.com" in location2:
                        self.log_vulnerability(
                            "Open Redirect (Protocol Relative)",
                            "MEDIUM",
                            f"O endpoint {path} aceita protocolo relativo",
                            f"Redireciona para: {location2}",
                            test_url2
                        )
                        return True
                        
            except Exception as e:
                print(f"  ⚠️  Erro ao testar {path}: {e}")
        
        print("  ✅ Nenhum Open Redirect óbvio encontrado")
        return False
    
    def test_xss_reflected(self) -> bool:
        """Testa XSS Refletido"""
        print("\n🔍 Testando XSS Refletido...")
        
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src=javascript:alert('XSS')>",
            "'\"><script>alert('XSS')</script>"
        ]
        
        test_params = ["q", "search", "query", "input", "name", "email", "message", "comment"]
        
        for param in test_params:
            for payload in xss_payloads[:3]:  # Testar apenas 3 payloads por parâmetro
                try:
                    test_url = f"{self.target_url}?{param}={urllib.parse.quote(payload)}"
                    response = self.session.get(test_url, timeout=10)
                    
                    # Verificar se o payload foi refletido sem sanitização
                    if payload in response.text or payload.replace("'", "&#39;") in response.text:
                        # Verificar se não foi sanitizado adequadamente
                        if "<script>" in response.text or "onerror" in response.text:
                            self.log_vulnerability(
                                "XSS Refletido",
                                "HIGH",
                                f"O parâmetro '{param}' reflete entrada sem sanitização adequada",
                                f"Payload refletido na resposta: {payload[:50]}...",
                                test_url
                            )
                            return True
                except Exception as e:
                    continue
        
        print("  ✅ Nenhum XSS refletido óbvio encontrado")
        return False
    
    def test_sql_injection_basic(self) -> bool:
        """Testa SQL Injection básico"""
        print("\n🔍 Testando SQL Injection...")
        
        sql_payloads = [
            "' OR '1'='1",
            "' OR 1=1--",
            "admin'--",
            "' UNION SELECT NULL--",
            "1' AND 1=1--",
            "1' AND 1=2--"
        ]
        
        test_params = ["id", "user", "username", "email", "search", "q"]
        
        for param in test_params:
            for payload in sql_payloads[:2]:  # Testar apenas 2 payloads
                try:
                    test_url = f"{self.target_url}?{param}={urllib.parse.quote(payload)}"
                    response = self.session.get(test_url, timeout=10)
                    
                    # Verificar indicadores de SQL Injection
                    error_indicators = [
                        "sql syntax",
                        "mysql_fetch",
                        "postgresql",
                        "ora-",
                        "sqlite",
                        "sql error",
                        "database error"
                    ]
                    
                    response_lower = response.text.lower()
                    for indicator in error_indicators:
                        if indicator in response_lower:
                            self.log_vulnerability(
                                "SQL Injection (Possível)",
                                "CRITICAL",
                                f"Possível SQL Injection no parâmetro '{param}'",
                                f"Erro de banco de dados detectado: {indicator}",
                                test_url
                            )
                            return True
                except Exception as e:
                    continue
        
        print("  ✅ Nenhum SQL Injection óbvio encontrado")
        return False
    
    def test_ssrf(self) -> bool:
        """Testa Server-Side Request Forgery"""
        print("\n🔍 Testando SSRF...")
        
        ssrf_payloads = [
            "http://127.0.0.1:8080",
            "http://localhost/admin",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd"
        ]
        
        test_params = ["url", "link", "image", "src", "fetch", "proxy", "api"]
        
        for param in test_params:
            for payload in ssrf_payloads[:2]:
                try:
                    test_url = f"{self.target_url}?{param}={urllib.parse.quote(payload)}"
                    response = self.session.get(test_url, timeout=5)
                    
                    # Verificar se conseguiu acessar recursos internos
                    if response.status_code == 200:
                        content = response.text.lower()
                        if "localhost" in content or "127.0.0.1" in content:
                            self.log_vulnerability(
                                "SSRF (Possível)",
                                "HIGH",
                                f"Possível SSRF no parâmetro '{param}'",
                                f"Resposta contém referências a localhost",
                                test_url
                            )
                            return True
                except Exception as e:
                    continue
        
        print("  ✅ Nenhum SSRF óbvio encontrado")
        return False
    
    def test_information_disclosure(self) -> bool:
        """Testa vazamento de informações"""
        print("\n🔍 Testando vazamento de informações...")
        
        sensitive_paths = [
            "/.env",
            "/.git/config",
            "/.git/HEAD",
            "/.DS_Store",
            "/package.json",
            "/composer.json",
            "/web.config",
            "/.htaccess",
            "/robots.txt",
            "/sitemap.xml",
            "/.well-known/security.txt",
            "/api",
            "/admin",
            "/backup",
            "/config",
            "/.git",
            "/.svn",
            "/.env.local",
            "/.env.production"
        ]
        
        found_sensitive = []
        
        for path in sensitive_paths:
            try:
                test_url = f"{self.target_url}{path}"
                response = self.session.get(test_url, timeout=5)
                
                if response.status_code == 200:
                    content_type = response.headers.get("Content-Type", "").lower()
                    content = response.text[:500]  # Primeiros 500 caracteres
                    
                    # Verificar se é arquivo sensível
                    if path == "/.env" and ("=" in content or "API_KEY" in content or "SECRET" in content):
                        self.log_vulnerability(
                            "Information Disclosure - .env exposto",
                            "CRITICAL",
                            "Arquivo .env está acessível publicamente",
                            f"Conteúdo exposto: {content[:200]}...",
                            test_url
                        )
                        found_sensitive.append(path)
                    
                    elif path == "/.git/config" and "[core]" in content:
                        self.log_vulnerability(
                            "Information Disclosure - .git exposto",
                            "HIGH",
                            "Diretório .git está acessível publicamente",
                            "Repositório Git exposto",
                            test_url
                        )
                        found_sensitive.append(path)
                    
                    elif path in ["/package.json", "/composer.json"] and "{" in content:
                        self.log_vulnerability(
                            f"Information Disclosure - {path} exposto",
                            "MEDIUM",
                            f"Arquivo de configuração {path} está acessível",
                            f"Pode expor dependências e versões",
                            test_url
                        )
                        found_sensitive.append(path)
                        
            except Exception as e:
                continue
        
        if found_sensitive:
            print(f"  ⚠️  {len(found_sensitive)} arquivo(s) sensível(is) encontrado(s)")
            return True
        else:
            print("  ✅ Nenhum vazamento óbvio de informações encontrado")
            return False
    
    def test_cors_misconfiguration(self) -> bool:
        """Testa configuração incorreta de CORS"""
        print("\n🔍 Testando configuração de CORS...")
        
        try:
            # Fazer requisição com Origin malicioso
            headers = {
                'Origin': 'https://evil-attacker.com',
                'Access-Control-Request-Method': 'GET'
            }
            response = self.session.options(self.target_url, headers=headers, timeout=10)
            
            acao = response.headers.get("Access-Control-Allow-Origin", "")
            acac = response.headers.get("Access-Control-Allow-Credentials", "")
            
            if acao == "*" and acac.lower() == "true":
                self.log_vulnerability(
                    "CORS Misconfiguration - Wildcard com Credentials",
                    "HIGH",
                    "CORS permite qualquer origem com credenciais",
                    f"Access-Control-Allow-Origin: {acao}, Access-Control-Allow-Credentials: {acac}",
                    "OPTIONS request com Origin: https://evil-attacker.com"
                )
                return True
            
            elif acao == "https://evil-attacker.com":
                self.log_vulnerability(
                    "CORS Misconfiguration - Origin refletido",
                    "MEDIUM",
                    "CORS reflete o Origin da requisição",
                    f"Access-Control-Allow-Origin: {acao}",
                    "OPTIONS request com Origin: https://evil-attacker.com"
                )
                return True
                
        except Exception as e:
            print(f"  ⚠️  Erro ao testar CORS: {e}")
        
        print("  ✅ CORS parece estar configurado corretamente")
        return False
    
    def test_security_headers(self) -> bool:
        """Testa presença de headers de segurança"""
        print("\n🔍 Verificando headers de segurança...")
        
        try:
            response = self.session.get(self.target_url, timeout=10)
            headers = response.headers
            
            missing_headers = []
            security_headers = {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY ou SAMEORIGIN",
                "X-XSS-Protection": "1; mode=block",
                "Strict-Transport-Security": "max-age",
                "Content-Security-Policy": "CSP configurado",
                "Referrer-Policy": "no-referrer"
            }
            
            for header, expected in security_headers.items():
                if header not in headers:
                    missing_headers.append(header)
            
            if missing_headers:
                self.log_vulnerability(
                    "Missing Security Headers",
                    "LOW",
                    "Faltam headers de segurança importantes",
                    f"Headers ausentes: {', '.join(missing_headers)}",
                    "Response headers analysis"
                )
                return True
            else:
                print("  ✅ Headers de segurança presentes")
                return False
                
        except Exception as e:
            print(f"  ⚠️  Erro ao verificar headers: {e}")
            return False
    
    def test_http_methods(self) -> bool:
        """Testa métodos HTTP permitidos"""
        print("\n🔍 Testando métodos HTTP...")
        
        dangerous_methods = ["PUT", "DELETE", "PATCH", "TRACE", "CONNECT"]
        
        try:
            response = self.session.options(self.target_url, timeout=10)
            allow_header = response.headers.get("Allow", "")
            
            found_dangerous = []
            for method in dangerous_methods:
                if method in allow_header:
                    found_dangerous.append(method)
            
            if found_dangerous:
                self.log_vulnerability(
                    "Dangerous HTTP Methods Enabled",
                    "MEDIUM",
                    "Métodos HTTP perigosos estão habilitados",
                    f"Métodos encontrados: {', '.join(found_dangerous)}",
                    f"Allow: {allow_header}"
                )
                return True
            else:
                print("  ✅ Métodos HTTP perigosos não encontrados")
                return False
                
        except Exception as e:
            print(f"  ⚠️  Erro ao testar métodos HTTP: {e}")
            return False
    
    def run_all_tests(self):
        """Executa todos os testes"""
        print("\n" + "="*70)
        print(f"🔴 INICIANDO TESTE DE VULNERABILIDADES")
        print(f"🎯 Alvo: {self.target_url}")
        print("="*70)
        print("\n⚠️  AVISO: Testes sendo executados...")
        print("⚠️  Use apenas em sites que você tem permissão para testar!\n")
        
        tests = [
            ("Information Disclosure", self.test_information_disclosure),
            ("Open Redirect", self.test_open_redirect),
            ("XSS Refletido", self.test_xss_reflected),
            ("SQL Injection", self.test_sql_injection_basic),
            ("SSRF", self.test_ssrf),
            ("CORS Misconfiguration", self.test_cors_misconfiguration),
            ("Security Headers", self.test_security_headers),
            ("HTTP Methods", self.test_http_methods)
        ]
        
        for test_name, test_func in tests:
            print(f"\n{'─'*70}")
            print(f"Testando: {test_name}")
            print(f"{'─'*70}")
            try:
                test_func()
                time.sleep(1)  # Pausa entre testes
            except Exception as e:
                print(f"  ❌ Erro ao executar teste: {e}")
        
        self.generate_report()
    
    def generate_report(self):
        """Gera relatório final"""
        print("\n" + "="*70)
        print("📊 RELATÓRIO FINAL")
        print("="*70)
        
        total = len(self.results["vulnerabilities"])
        critical = len([v for v in self.results["vulnerabilities"] if v["severity"] == "CRITICAL"])
        high = len([v for v in self.results["vulnerabilities"] if v["severity"] == "HIGH"])
        medium = len([v for v in self.results["vulnerabilities"] if v["severity"] == "MEDIUM"])
        low = len([v for v in self.results["vulnerabilities"] if v["severity"] == "LOW"])
        
        print(f"\n🎯 Alvo: {self.target_url}")
        print(f"📅 Data: {self.results['timestamp']}")
        print(f"\n📈 Estatísticas:")
        print(f"   Total de vulnerabilidades: {total}")
        print(f"   🔴 Críticas: {critical}")
        print(f"   🟠 Altas: {high}")
        print(f"   🟡 Médias: {medium}")
        print(f"   🟢 Baixas: {low}")
        
        if total > 0:
            print(f"\n📋 Vulnerabilidades encontradas:")
            for i, vuln in enumerate(self.results["vulnerabilities"], 1):
                severity_icon = {
                    "CRITICAL": "🔴",
                    "HIGH": "🟠",
                    "MEDIUM": "🟡",
                    "LOW": "🟢"
                }.get(vuln["severity"], "⚪")
                
                print(f"\n{i}. {severity_icon} {vuln['name']} ({vuln['severity']})")
                print(f"   {vuln['description']}")
        else:
            print("\n✅ Nenhuma vulnerabilidade óbvia encontrada!")
            print("   (Isso não significa que o site está 100% seguro)")
        
        # Salvar relatório
        filename = f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        # Gerar relatório em texto
        txt_filename = filename.replace('.json', '.txt')
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("RELATÓRIO DE SEGURANÇA\n")
            f.write("="*70 + "\n\n")
            f.write(f"Alvo: {self.target_url}\n")
            f.write(f"Data: {self.results['timestamp']}\n\n")
            f.write(f"Total de vulnerabilidades: {total}\n")
            f.write(f"Críticas: {critical}\n")
            f.write(f"Altas: {high}\n")
            f.write(f"Médias: {medium}\n")
            f.write(f"Baixas: {low}\n\n")
            
            if total > 0:
                f.write("VULNERABILIDADES ENCONTRADAS:\n")
                f.write("-"*70 + "\n")
                for i, vuln in enumerate(self.results["vulnerabilities"], 1):
                    f.write(f"\n{i}. {vuln['name']} ({vuln['severity']})\n")
                    f.write(f"   Descrição: {vuln['description']}\n")
                    f.write(f"   Evidência: {vuln['evidence']}\n")
                    if vuln['payload']:
                        f.write(f"   Payload: {vuln['payload']}\n")
        
        print(f"\n✅ Relatório salvo em:")
        print(f"   📄 {filename}")
        print(f"   📄 {txt_filename}")
        print("\n" + "="*70)


def main():
    """Função principal"""
    import sys
    
    if len(sys.argv) > 1:
        target_url = sys.argv[1]
    else:
        target_url = input("Digite a URL do site para testar: ").strip()
        if not target_url:
            print("❌ URL não fornecida!")
            return
    
    # Garantir que a URL tem protocolo
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'https://' + target_url
    
    tester = RealWebsiteTester(target_url)
    tester.run_all_tests()


if __name__ == "__main__":
    main()

