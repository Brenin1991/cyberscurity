#!/usr/bin/env python3
"""
Script para analisar resposta do endpoint /users/bank-accounts
Cole a resposta JSON do Insomnia aqui para análise
"""

import json
import sys
import re
from collections import defaultdict

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def analyze_response(response_text):
    """Analisa a resposta do endpoint"""
    print(f"{Colors.BOLD}{Colors.RED}ANÁLISE DA RESPOSTA DO ENDPOINT{Colors.RESET}\n")
    
    # Tenta parsear como JSON
    try:
        data = json.loads(response_text)
        print(f"{Colors.GREEN}[+]{Colors.RESET} Resposta é JSON válido\n")
        analyze_json(data)
    except:
        print(f"{Colors.YELLOW}[!]{Colors.RESET} Resposta não é JSON válido, analisando como texto...\n")
        analyze_text(response_text)

def analyze_json(data):
    """Analisa dados JSON"""
    sensitive_fields = [
        'account', 'agency', 'cpf', 'cnpj', 'bank', 'holder', 'titular',
        'conta', 'agencia', 'banco', 'password', 'secret', 'key', 'token'
    ]
    
    found_sensitive = []
    
    def search_dict(obj, path=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                current_path = f"{path}.{key}" if path else key
                key_lower = key.lower()
                
                # Verifica se a chave é sensível
                if any(sensitive in key_lower for sensitive in sensitive_fields):
                    found_sensitive.append({
                        'path': current_path,
                        'key': key,
                        'value': str(value)[:100] if value else None,
                        'type': 'sensitive_key'
                    })
                
                # Recursivamente busca em valores
                if isinstance(value, (dict, list)):
                    search_dict(value, current_path)
                elif isinstance(value, str):
                    # Verifica se o valor contém dados sensíveis
                    if re.search(r'\d{4,}', value):  # Números longos (contas, CPF)
                        found_sensitive.append({
                            'path': current_path,
                            'key': key,
                            'value': value[:100],
                            'type': 'possible_sensitive_data'
                        })
        
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                search_dict(item, f"{path}[{i}]")
    
    search_dict(data)
    
    # Mostra estrutura
    print(f"{Colors.BOLD}Estrutura da Resposta:{Colors.RESET}")
    print(json.dumps(data, indent=2, ensure_ascii=False)[:1000])
    print("\n")
    
    # Mostra dados sensíveis encontrados
    if found_sensitive:
        print(f"{Colors.RED}[!]{Colors.RESET} {Colors.BOLD}DADOS SENSÍVEIS ENCONTRADOS:{Colors.RESET}\n")
        for item in found_sensitive:
            print(f"  {Colors.YELLOW}Campo:{Colors.RESET} {item['path']}")
            print(f"  {Colors.YELLOW}Valor:{Colors.RESET} {item['value']}")
            print(f"  {Colors.YELLOW}Tipo:{Colors.RESET} {item['type']}")
            print()
    else:
        print(f"{Colors.GREEN}[+]{Colors.RESET} Nenhum dado sensível óbvio encontrado na estrutura")
        print(f"{Colors.YELLOW}[!]{Colors.RESET} Mas o endpoint retornou 200 - ainda é vulnerável!\n")
    
    # Estatísticas
    print(f"{Colors.BOLD}Estatísticas:{Colors.RESET}")
    print(f"  Tamanho da resposta: {len(json.dumps(data))} caracteres")
    print(f"  Campos sensíveis encontrados: {len(found_sensitive)}")
    print()

def analyze_text(text):
    """Analisa resposta como texto"""
    print(f"{Colors.BOLD}Conteúdo da Resposta:{Colors.RESET}\n")
    print(text[:2000])
    print("\n")
    
    # Busca padrões sensíveis
    patterns = {
        'CPF': r'\d{3}\.?\d{3}\.?\d{3}-?\d{2}',
        'CNPJ': r'\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}',
        'Conta Bancária': r'\d{4,}',
        'Agência': r'agencia["\']?\s*[:=]\s*["\']?(\d{4,})',
    }
    
    found = defaultdict(list)
    for pattern_name, pattern in patterns.items():
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            found[pattern_name].append(match.group(0))
    
    if found:
        print(f"{Colors.RED}[!]{Colors.RESET} {Colors.BOLD}PADRÕES SENSÍVEIS ENCONTRADOS:{Colors.RESET}\n")
        for pattern_name, matches in found.items():
            print(f"  {Colors.YELLOW}{pattern_name}:{Colors.RESET}")
            for match in set(matches)[:5]:
                print(f"    - {match}")
            print()

def main():
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}ANALISADOR DE RESPOSTA - /users/bank-accounts{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.RESET}\n")
    
    print(f"{Colors.BLUE}[*]{Colors.RESET} Cole a resposta JSON do Insomnia abaixo")
    print(f"{Colors.BLUE}[*]{Colors.RESET} Pressione Ctrl+D (Linux/Mac) ou Ctrl+Z (Windows) quando terminar\n")
    
    try:
        response_text = sys.stdin.read()
        if not response_text.strip():
            print(f"{Colors.RED}[-]{Colors.RESET} Nenhuma resposta fornecida!")
            print(f"\n{Colors.YELLOW}Uso:{Colors.RESET}")
            print(f"  python analisar_resposta.py < resposta.json")
            print(f"  OU cole a resposta quando solicitado")
            sys.exit(1)
        
        analyze_response(response_text)
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!]{Colors.RESET} Análise cancelada")
    except Exception as e:
        print(f"{Colors.RED}[-]{Colors.RESET} Erro: {e}")

if __name__ == '__main__':
    main()

