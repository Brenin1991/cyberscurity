# 🔒 Cybersecurity Hub

Interface web centralizada para análise de vulnerabilidades e segurança web.

## 🚀 Como Usar

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Iniciar o Hub

```bash
python cybersecurity_hub.py
```

### 3. Acessar Interface Web

Abra seu navegador e acesse:
```
http://localhost:5000
```

## 📋 Funcionalidades

### ✅ Análise Completa
- Web Scraping automático
- Análise de vulnerabilidades
- Teste de SQL Injection
- Teste de endpoints

### ✅ Web Scraping
- Extração de links, scripts, formulários
- Detecção de secrets/credenciais
- Identificação de tecnologias
- Extração de endpoints

### ✅ Análise de Vulnerabilidades
- Detecção de endpoints expostos
- Identificação de secrets no código
- Análise de formulários inseguros
- Detecção de tecnologias vulneráveis

### ✅ Teste de Endpoints
- Teste de endpoints sensíveis
- Validação de autenticação
- Detecção de vulnerabilidades

## 🎯 Interface

A interface web oferece:

1. **Painel de Início**
   - Campo para inserir URL
   - Seleção de tipo de análise
   - Botão para iniciar scan

2. **Painel de Resultados**
   - Barra de progresso em tempo real
   - Status da análise
   - Resumo dos resultados
   - Lista de vulnerabilidades encontradas
   - Detalhes completos em JSON

3. **Abas de Navegação**
   - Resumo: Estatísticas gerais
   - Vulnerabilidades: Lista de problemas encontrados
   - Detalhes: Dados completos da análise

## ⚠️ Avisos Importantes

- **Use apenas em sistemas autorizados!**
- Testar sistemas sem permissão é ilegal
- O hub é uma ferramenta educacional
- Sempre obtenha autorização antes de testar

## 🔧 Requisitos

- Python 3.7+
- Flask
- Requests
- BeautifulSoup4
- Todas as dependências em `requirements.txt`

## 📊 Exemplo de Uso

1. Inicie o hub: `python cybersecurity_hub.py`
2. Acesse `http://localhost:5000`
3. Cole a URL do site
4. Selecione o tipo de análise
5. Clique em "Iniciar Análise"
6. Aguarde os resultados aparecerem

## 🎨 Características da Interface

- ✅ Design moderno e responsivo
- ✅ Atualização em tempo real
- ✅ Barra de progresso visual
- ✅ Cards informativos
- ✅ Código de cores por severidade
- ✅ Interface intuitiva

## 🐛 Solução de Problemas

### Porta já em uso
Se a porta 5000 estiver ocupada, edite `cybersecurity_hub.py` e altere:
```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Erro ao importar módulos
Certifique-se de que todos os scripts estão no mesmo diretório:
- `web_scraper.py`
- `vulnerability_analyzer.py`
- `sql_injection_scanner.py`
- `endpoint_tester.py`

### Erro de permissão
Alguns sistemas podem precisar de permissões especiais para criar diretórios.

## 📝 Notas

- Os resultados são salvos automaticamente
- Cada análise gera um diretório único
- Os dados podem ser baixados via interface
- A análise roda em background (não trava a interface)

## 🔐 Segurança

- O hub roda localmente por padrão
- Não exponha para a internet sem proteção
- Use apenas em ambientes controlados
- Mantenha as credenciais seguras

