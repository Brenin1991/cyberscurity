#!/usr/bin/env python3
"""
Testa a função has_role com os parâmetros corretos
A mensagem de erro disse: has_role(_role, _user_id)
"""

import requests
import json

supabase_url = "https://dmvpriuluozoqrrssyfk.supabase.co"
anon_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRtdnByaXVsdW96b3FycnNzeWZrIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAyNzM1MDEsImV4cCI6MjA3NTg0OTUwMX0.InkNy4dpzg-oZ_Xh250xkJZ01DO2GOu0upnkzZNKFdM"

print("="*80)
print("TESTANDO has_role COM PARÂMETROS CORRETOS")
print("="*80)

# A função precisa de _role e _user_id
payloads = [
    {"_role": "admin", "_user_id": None},
    {"_role": "admin", "_user_id": ""},
    {"_role": "admin", "_user_id": "admin"},
    {"_role": "service_role", "_user_id": "admin"},
    {"_role": "authenticated", "_user_id": "admin"},
    {"_role": "admin", "_user_id": "00000000-0000-0000-0000-000000000000"},
]

for i, payload in enumerate(payloads, 1):
    print(f"\n📌 Teste {i}: {payload}")
    try:
        response = requests.post(
            f"{supabase_url}/rest/v1/rpc/has_role",
            headers={
                'apikey': anon_key,
                'Authorization': f'Bearer {anon_key}',
                'Content-Type': 'application/json'
            },
            json=payload,
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"   🔴 RESULTADO: {result}")
                if result == True:
                    print(f"   🔴 RETORNOU TRUE! Pode ter permissão!")
            except:
                pass
    except Exception as e:
        print(f"   ❌ Erro: {e}")

print("\n" + "="*80)
print("TESTE CONCLUÍDO")
print("="*80)

