# 🧪 Testes de API para /users/bank-accounts

O endpoint retornou HTML, mas os dados reais provavelmente vêm de uma API. Teste estes endpoints:

## 📋 Endpoints para Testar no Insomnia

### Teste 1: API Direta
```
GET https://jonbet.bet.br/api/users/bank-accounts
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
Accept: application/json
Content-Type: application/json
```

### Teste 2: API v1
```
GET https://jonbet.bet.br/api/v1/users/bank-accounts
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
Accept: application/json
```

### Teste 3: Com Query Parameters
```
GET https://jonbet.bet.br/users/bank-accounts?sorted=true&userData=true
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
Accept: application/json
```

### Teste 4: Subdomínio API
```
GET https://api.jonbet.bet.br/users/bank-accounts
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
Accept: application/json
```

### Teste 5: Sem Token (Verificar Proteção)
```
GET https://jonbet.bet.br/api/users/bank-accounts
Accept: application/json
(sem Authorization header)
```

## 🔍 O que Procurar

### ✅ **Se retornar JSON com dados bancários:**
- 🔴 **VULNERABILIDADE CRÍTICA CONFIRMADA**
- Dados sensíveis expostos
- Documente tudo!

### ✅ **Se retornar 401/403:**
- Endpoint protegido (bom)
- Mas HTML ainda acessível (vulnerabilidade)

### ✅ **Se retornar 404:**
- Endpoint não existe
- Tente outras variações

### ✅ **Se retornar HTML novamente:**
- Pode ser que a API não exista nesse formato
- Procure nos scripts JavaScript por endpoints reais

## 📝 Headers Importantes

Sempre use:
```
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
Accept: application/json
Content-Type: application/json
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
```

## 🎯 Próximo Passo

**Teste TODOS esses endpoints e me diga o que retornou!**

