#!/usr/bin/env python3
"""
Script de Teste de Vulnerabilidades
Testa se um endpoint/serviço é vulnerável às vulnerabilidades identificadas
"""

import requests
import json
import urllib.parse
from typing import Dict, List, Optional

class VulnerabilityTester:
    """Classe para testar vulnerabilidades em endpoints"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url
        self.results = []
    
    def test_prototype_pollution(self, endpoint: str, method: str = "POST") -> Dict:
        """
        Testa se o endpoint é vulnerável a Prototype Pollution
        """
        print(f"\n🔍 Testando Prototype Pollution em {endpoint}")
        
        payloads = [
            {"__proto__": {"isAdmin": True}},
            {"constructor": {"prototype": {"polluted": True}}},
            {"__proto__": {"toString": "malicious"}}
        ]
        
        results = []
        for payload in payloads:
            try:
                if method.upper() == "POST":
                    response = requests.post(
                        f"{self.base_url}{endpoint}",
                        json=payload,
                        timeout=5
                    )
                else:
                    response = requests.get(
                        f"{self.base_url}{endpoint}",
                        params=payload,
                        timeout=5
                    )
                
                # Verificar se a resposta indica poluição
                if response.status_code == 200:
                    try:
                        data = response.json()
                        # Verificar se propriedades foram poluídas
                        if "isAdmin" in str(data) or "polluted" in str(data):
                            results.append({
                                "payload": payload,
                                "vulnerable": True,
                                "response": data
                            })
                            print(f"  ⚠️  POSSÍVEL VULNERABILIDADE DETECTADA!")
                    except:
                        pass
            except Exception as e:
                print(f"  ❌ Erro ao testar: {e}")
        
        return {"endpoint": endpoint, "results": results}
    
    def test_open_redirect(self, endpoint: str, param: str = "url") -> Dict:
        """
        Testa se o endpoint é vulnerável a Open Redirect
        """
        print(f"\n🔍 Testando Open Redirect em {endpoint}")
        
        redirect_payloads = [
            "https://evil.com",
            "//evil.com",
            "http://evil.com",
            "javascript:alert(1)"
        ]
        
        results = []
        for payload in redirect_payloads:
            try:
                url = f"{self.base_url}{endpoint}?{param}={urllib.parse.quote(payload)}"
                response = requests.get(url, allow_redirects=False, timeout=5)
                
                if response.status_code in [301, 302, 307, 308]:
                    location = response.headers.get("Location", "")
                    if "evil.com" in location or payload in location:
                        results.append({
                            "payload": payload,
                            "vulnerable": True,
                            "redirect_to": location
                        })
                        print(f"  ⚠️  REDIRECIONAMENTO MALICIOSO: {location}")
            except Exception as e:
                print(f"  ❌ Erro ao testar: {e}")
        
        return {"endpoint": endpoint, "results": results}
    
    def test_ssrf(self, endpoint: str, param: str = "url") -> Dict:
        """
        Testa se o endpoint é vulnerável a SSRF
        """
        print(f"\n🔍 Testando SSRF em {endpoint}")
        
        # Usar um servidor de teste (ex: httpbin.org)
        ssrf_payloads = [
            "http://127.0.0.1:8080",
            "http://localhost/admin",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd"
        ]
        
        results = []
        for payload in ssrf_payloads:
            try:
                url = f"{self.base_url}{endpoint}?{param}={urllib.parse.quote(payload)}"
                response = requests.get(url, timeout=5)
                
                # Verificar se conseguiu acessar recursos internos
                if response.status_code == 200:
                    # Verificar conteúdo que indica acesso interno
                    content = response.text.lower()
                    if "localhost" in content or "127.0.0.1" in content:
                        results.append({
                            "payload": payload,
                            "vulnerable": True,
                            "response_length": len(response.text)
                        })
                        print(f"  ⚠️  POSSÍVEL SSRF: Resposta de {len(response.text)} bytes")
            except Exception as e:
                print(f"  ❌ Erro ao testar: {e}")
        
        return {"endpoint": endpoint, "results": results}
    
    def test_header_injection(self, endpoint: str) -> Dict:
        """
        Testa se o endpoint é vulnerável a Header Injection
        """
        print(f"\n🔍 Testando Header Injection em {endpoint}")
        
        malicious_tokens = [
            "token\nSet-Cookie: admin=true",
            "token\r\nX-Forwarded-For: 127.0.0.1"
        ]
        
        results = []
        for token in malicious_tokens:
            try:
                headers = {
                    "Authorization": f"Bearer {token}"
                }
                response = requests.get(
                    f"{self.base_url}{endpoint}",
                    headers=headers,
                    timeout=5
                )
                
                # Verificar se headers foram injetados
                if "\n" in token or "\r" in token:
                    # Se a requisição foi bem-sucedida, pode ser vulnerável
                    if response.status_code < 500:
                        results.append({
                            "payload": token,
                            "vulnerable": "possible",
                            "status_code": response.status_code
                        })
                        print(f"  ⚠️  POSSÍVEL VULNERABILIDADE: Status {response.status_code}")
            except Exception as e:
                print(f"  ❌ Erro ao testar: {e}")
        
        return {"endpoint": endpoint, "results": results}
    
    def generate_test_report(self):
        """Gera relatório de testes"""
        print("\n" + "="*80)
        print("📊 RELATÓRIO DE TESTES")
        print("="*80)
        
        for result in self.results:
            print(f"\n{result}")
        
        with open('test_results.json', 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print("\n✅ Resultados salvos em 'test_results.json'")


def main():
    """Função principal para testes"""
    print("="*80)
    print("🧪 TESTE DE VULNERABILIDADES")
    print("="*80)
    print("\n⚠️  AVISO: Use apenas em ambientes de teste autorizados!")
    print("⚠️  Não teste em sistemas de produção sem autorização!\n")
    
    # Exemplo de uso (descomente e ajuste conforme necessário)
    # tester = VulnerabilityTester(base_url="http://localhost:3000")
    # 
    # # Testar endpoints
    # tester.test_prototype_pollution("/api/user")
    # tester.test_open_redirect("/redirect")
    # tester.test_ssrf("/fetch")
    # tester.test_header_injection("/api/data")
    # 
    # tester.generate_test_report()
    
    print("\n📝 Para usar este script:")
    print("1. Descomente e ajuste o código acima")
    print("2. Defina a URL base do seu ambiente de teste")
    print("3. Execute: python test_vulnerabilities.py")
    print("\n⚠️  Lembre-se: Sempre obtenha autorização antes de testar!")


if __name__ == "__main__":
    main()

