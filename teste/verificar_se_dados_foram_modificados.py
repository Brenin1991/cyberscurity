#!/usr/bin/env python3
"""
Verifica se os dados foram realmente modificados após as tentativas de edição
"""

import requests
import json

supabase_url = "https://dmvpriuluozoqrrssyfk.supabase.co"
anon_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRtdnByaXVsdW96b3FycnNzeWZrIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAyNzM1MDEsImV4cCI6MjA3NTg0OTUwMX0.InkNy4dpzg-oZ_Xh250xkJZ01DO2GOu0upnkzZNKFdM"

session = requests.Session()
session.headers.update({
    'apikey': anon_key,
    'Authorization': f'Bearer {anon_key}'
})

print("="*80)
print("VERIFICANDO SE DADOS FORAM MODIFICADOS")
print("="*80)

# Caso que tentamos editar
caso_id = "688826f8-fe84-4813-9b65-2b0dca711aa4"

print(f"\n📌 Verificando caso: {caso_id}\n")

try:
    response = session.get(
        f"{supabase_url}/rest/v1/cases?id=eq.{caso_id}",
        timeout=10
    )
    
    if response.status_code == 200:
        caso = response.json()
        if caso:
            caso_atual = caso[0]
            
            print("📊 DADOS ATUAIS DO CASO:")
            print("-"*80)
            print(f"Título: {caso_atual.get('title')}")
            print(f"Cliente: {caso_atual.get('client')}")
            print(f"Descrição: {caso_atual.get('description', '')[:100]}...")
            print(f"Updated At: {caso_atual.get('updated_at')}")
            
            # Verificar se há sinais de modificação
            titulo = caso_atual.get('title', '')
            cliente = caso_atual.get('client', '')
            
            if "EDITADO" in titulo or "EXPLOIT" in titulo or "ATACANTE" in cliente:
                print("\n🔴 DADOS FORAM MODIFICADOS!")
                print("⚠️  A exploração teve sucesso!")
            else:
                print("\n✅ DADOS NÃO FORAM MODIFICADOS")
                print("✅ RLS está protegendo adequadamente")
                print("\n📋 Explicação:")
                print("   - Status 200 com response [] significa que:")
                print("     * A requisição foi aceita pelo Supabase")
                print("     * Mas o RLS (Row Level Security) bloqueou silenciosamente")
                print("     * Nenhum dado foi modificado")
                print("     * Response vazio [] indica 0 registros afetados")
        else:
            print("❌ Caso não encontrado")
    else:
        print(f"❌ Erro: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Erro: {e}")

print("\n" + "="*80)
print("VERIFICAÇÃO CONCLUÍDA")
print("="*80)

