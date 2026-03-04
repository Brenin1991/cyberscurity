# Teste do Endpoint: /users/bank-accounts

Este endpoint é **CRÍTICO** pois pode expor informações bancárias dos usuários.

## 🔴 Endpoint
```
GET https://jonbet.bet.br/users/bank-accounts
```

## 📋 Como Testar no Insomnia

### Teste 1: Sem Autenticação (Verificar se está protegido)

1. **Criar Nova Requisição:**
   - Nome: "Bank Accounts - Sem Auth"
   - Método: **GET**
   - URL: `https://jonbet.bet.br/users/bank-accounts`

2. **Headers:**
   ```
   User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
   ```

3. **Enviar:**
   - Se retornar **200** = ⚠️ **VULNERABILIDADE CRÍTICA** (endpoint exposto)
   - Se retornar **401** = ✅ Protegido (requer autenticação)
   - Se retornar **403** = ✅ Protegido (acesso negado)

### Teste 2: Com Token 1 (Token ATIVO)

1. **Criar Nova Requisição:**
   - Nome: "Bank Accounts - Token 1"
   - Método: **GET**
   - URL: `https://jonbet.bet.br/users/bank-accounts`

2. **Headers:**
   ```
   Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
   User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
   ```

3. **Enviar e verificar:**
   - Se retornar **200** com dados bancários = 🔴 **VULNERABILIDADE CRÍTICA**
   - Pode expor: números de conta, agência, CPF, etc.

### Teste 3: Com Token 2 (Token ATIVO)

1. **Criar Nova Requisição:**
   - Nome: "Bank Accounts - Token 2"
   - Método: **GET**
   - URL: `https://jonbet.bet.br/users/bank-accounts`

2. **Headers:**
   ```
   Authorization: Bearer 277fae81-c12a-4d80-9ff1-2b091774f582
   User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
   ```

## 🔍 O que Procurar na Resposta

### Dados Sensíveis que podem ser expostos:
- Números de conta bancária
- Agência
- CPF/CNPJ
- Nome do banco
- Tipo de conta (poupança/corrente)
- Dados do titular
- Status da conta

### Exemplo de Resposta Vulnerável:
```json
{
  "bank_accounts": [
    {
      "id": 123,
      "bank_name": "Banco do Brasil",
      "agency": "1234",
      "account": "12345-6",
      "cpf": "123.456.789-00",
      "account_holder": "João Silva"
    }
  ]
}
```

## ⚠️ Níveis de Severidade

### 🔴 CRÍTICO - Se retornar dados sem autenticação:
- Endpoint completamente exposto
- Qualquer pessoa pode ver contas bancárias
- Violação grave de privacidade e LGPD

### 🟠 ALTO - Se retornar dados com token expirado/inválido:
- Tokens podem ser reutilizados
- Falta de validação adequada

### 🟡 MÉDIO - Se retornar erro mas expor informações:
- Mensagens de erro podem revelar estrutura
- Stack traces podem expor código

## 📝 Requisição Completa (Insomnia)

### Método: GET
### URL: `https://jonbet.bet.br/users/bank-accounts`

### Headers:
```
Authorization: Bearer 33363295-f3f3-49aa-8d76-4308c16fd492
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
Accept: application/json
```

### Query Parameters (opcional):
Alguns endpoints aceitam parâmetros como:
- `?sorted=true`
- `?userData=true`
- `?page=1`

Teste também:
```
https://jonbet.bet.br/users/bank-accounts?sorted=true&userData=true
```

## 🎯 Testes Adicionais

### Teste com Métodos HTTP Diferentes:
- **POST** - Tentar criar nova conta bancária
- **PUT** - Tentar atualizar conta existente
- **DELETE** - Tentar deletar conta
- **PATCH** - Tentar modificar parcialmente

### Teste de IDOR (Insecure Direct Object Reference):
Tente acessar contas de outros usuários:
```
GET https://jonbet.bet.br/users/bank-accounts/1
GET https://jonbet.bet.br/users/bank-accounts/2
GET https://jonbet.bet.br/users/bank-accounts/999
```

## 📊 Resultado Esperado (Baseado nos Testes)

Com base nos testes anteriores, este endpoint provavelmente:
- ✅ Retorna status **200** (acessível)
- ⚠️ Pode estar retornando dados sem validação adequada
- 🔴 **CRÍTICO** se retornar dados bancários reais

## 🛡️ Recomendações de Segurança

Se este endpoint estiver vulnerável:
1. **Implementar autenticação obrigatória**
2. **Validar se o token pertence ao usuário**
3. **Implementar rate limiting**
4. **Logar todos os acessos**
5. **Criptografar dados sensíveis**
6. **Implementar auditoria**

