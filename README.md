# Dirb Scanner

Script em Python que realiza brute force de diretórios/rotas em servidores web, similar ao dirb.

## Características

- ✅ Carrega wordlist automaticamente de uma URL
- ✅ Suporte a múltiplas threads para performance
- ✅ Exibe resultados coloridos no terminal
- ✅ Filtra e mostra apenas rotas interessantes (200, 301, 302, 403, 401, 500)
- ✅ Detecta conteúdo duplicado automaticamente
- ✅ Opção de salvar resultados em arquivo
- ✅ Barra de progresso em tempo real
- ✅ Script de análise de resultados incluído

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

### Uso Básico
```bash
python dirb_scanner.py http://example.com
```

### Com mais threads (mais rápido)
```bash
python dirb_scanner.py http://example.com -t 20
```

### Com wordlist customizada
```bash
python dirb_scanner.py http://example.com -w https://outra-wordlist.com/wordlist.txt
```

### Salvando resultados
```bash
python dirb_scanner.py http://example.com -o resultados.txt
```

### Opções completas
```bash
python dirb_scanner.py http://example.com -t 15 --timeout 10 -o results.txt
```

## Parâmetros

- `url` - URL base para scan (obrigatório)
- `-w, --wordlist` - URL ou caminho do arquivo wordlist (padrão: dirb common.txt)
- `-t, --threads` - Número de threads (padrão: 10)
- `--timeout` - Timeout em segundos (padrão: 5)
- `-o, --output` - Arquivo para salvar resultados

## Exemplos de Saída

```
[*] Carregando wordlist de https://raw.githubusercontent.com/v0re/dirb/master/wordlists/common.txt...
[+] Wordlist carregada: 4612 palavras
[*] Iniciando scan em http://example.com
[*] Threads: 10
[*] Total de rotas a testar: 4612

[200] http://example.com/admin                    (1234 bytes) - SUCCESS
[301] http://example.com/login                    (0 bytes) - REDIRECT -> /login.php
[403] http://example.com/private                  (256 bytes) - FORBIDDEN
[+] Scan completo!
[*] Tempo total: 45.23s
[*] Rotas encontradas: 15
```

## Análise de Resultados

Após executar o scan, você pode analisar os resultados com o script `analyze_results.py`:

```bash
python analyze_results.py resultados.txt
```

O script de análise fornece:
- Estatísticas por status code
- Análise de tamanhos de conteúdo
- Detecção de conteúdo duplicado
- Identificação de rotas interessantes (admin, API, arquivos de sistema)
- Rotas com conteúdo único
- Agrupamento por extensão de arquivo

### Exemplo de Análise

```
================================================================================
ANÁLISE DE RESULTADOS
================================================================================

[*] URL base: https://example.com
[*] Total de rotas encontradas: 17

Status Codes:
  [200]: 17 rotas

Tamanhos de Conteúdo:
  Menor: 957 bytes
  Maior: 136608 bytes
  Média: 15618 bytes

[!] Conteudo Duplicado (mesmo tamanho):
  8531 bytes: 14 rotas
    Exemplos: /ar, /de, /en

Rotas Interessantes:
  Arquivos de Sistema/Config:
    [200] /robots.txt (957 bytes)
    [200] /sitemap.xml (136608 bytes)
  
  Rotas Administrativas/Autenticação:
    [200] /register (8531 bytes)
```

## Scanner de SQL Injection

O projeto inclui um scanner de SQL Injection educacional (`sql_injection_scanner.py`).

### ⚠️ AVISO IMPORTANTE

**Este é uma ferramenta EDUCACIONAL. Use APENAS em sistemas que você tem AUTORIZAÇÃO EXPLÍCITA para testar.**

Testar sistemas sem autorização é **ILEGAL** e pode resultar em:
- Ações criminais
- Processos judiciais
- Multas pesadas
- Prisão

### Uso do Scanner SQL Injection

```bash
# Testa uma URL com parâmetros
python sql_injection_scanner.py "http://example.com/page.php?id=1"

# Com mais threads
python sql_injection_scanner.py "http://example.com/search?q=test" -t 10

# Salvando resultados
python sql_injection_scanner.py "http://example.com/login?id=1" -o sql_results.txt
```

### Características do Scanner SQL Injection

- ✅ Testa múltiplos payloads de SQL Injection
- ✅ Detecta erros SQL na resposta
- ✅ Detecta time-based blind SQL injection
- ✅ Suporte a parâmetros GET
- ✅ Múltiplas threads para performance
- ✅ Detecção de diferentes tipos de bancos (MySQL, PostgreSQL, SQL Server, Oracle, etc.)

### Tipos de SQL Injection Detectados

- **Error-based**: Detecta erros SQL na resposta
- **Time-based blind**: Detecta delays na resposta
- **Boolean-based**: Detecta diferenças nas respostas
- **Union-based**: Testa payloads UNION SELECT

## Web Scraper

O projeto inclui um web scraper completo (`web_scraper.py`) para extrair informações de sites para análise de segurança.

### Características do Web Scraper

- ✅ Crawling automático do site
- ✅ Extração de todos os links
- ✅ Extração de scripts JavaScript (inline e externos)
- ✅ Extração de formulários HTML
- ✅ Extração de endpoints/APIs
- ✅ Detecção de tecnologias (WordPress, Laravel, React, etc.)
- ✅ Busca por secrets/credenciais no código
- ✅ Extração de comentários do código
- ✅ Extração de metadados
- ✅ Suporte a múltiplas threads
- ✅ Salva resultados organizados em arquivos

### Uso do Web Scraper

```bash
# Scraping básico
python web_scraper.py http://example.com

# Com mais profundidade e páginas
python web_scraper.py http://example.com -d 3 -p 100

# Com mais threads
python web_scraper.py http://example.com -t 10

# Salvando em diretório customizado
python web_scraper.py http://example.com -o meu_scrape
```

### Parâmetros

- `url` - URL do site (obrigatório)
- `-d, --depth` - Profundidade máxima de crawling (padrão: 2)
- `-p, --max-pages` - Número máximo de páginas (padrão: 50)
- `-t, --threads` - Número de threads (padrão: 5)
- `--timeout` - Timeout em segundos (padrão: 10)
- `-o, --output` - Diretório para salvar resultados (padrão: scrape_results)

### Arquivos Gerados

O scraper cria os seguintes arquivos no diretório de saída:

- `links.txt` - Todos os links encontrados
- `scripts.json` - Scripts JavaScript (com código inline)
- `forms.json` - Formulários HTML (com campos e métodos)
- `endpoints.txt` - Endpoints/APIs encontrados
- `secrets.json` - Possíveis secrets/credenciais encontrados
- `comments.json` - Comentários do código
- `technologies.txt` - Tecnologias identificadas
- `metadata.json` - Metadados HTML
- `summary.json` - Resumo do scraping

### Exemplo de Uso

```bash
python web_scraper.py https://example.com -d 2 -p 50 -o results

# Resultado:
# [*] Iniciando scraping de https://example.com
# [*] Profundidade máxima: 2
# [*] Páginas máximas: 50
# [+] Scraping completo!
# [*] Páginas visitadas: 45
# [*] Links encontrados: 234
# [*] Scripts encontrados: 67
# [*] Formulários encontrados: 12
# [*] Endpoints encontrados: 89
# [+] Resultados salvos em results/
```

## Notas

- O script usa a wordlist padrão do dirb (common.txt)
- Apenas rotas com status codes interessantes são exibidas
- O scanner detecta automaticamente conteúdo duplicado durante o scan
- **Use com responsabilidade e apenas em sistemas que você tem permissão para testar**
- O scanner de SQL Injection é uma ferramenta educacional - use apenas em ambientes autorizados
- O web scraper extrai informações públicas do site - use apenas em sites que você tem permissão para analisar

