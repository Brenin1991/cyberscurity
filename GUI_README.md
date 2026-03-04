# 🔒 Cybersecurity Hub - Interface Gráfica Nativa

Interface gráfica desktop nativa para análise de vulnerabilidades e segurança web.

## 🚀 Como Usar

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

**Nota:** Tkinter geralmente já vem instalado com Python. Se não estiver, instale:
- **Windows:** Já vem com Python
- **Linux:** `sudo apt-get install python3-tk`
- **Mac:** Já vem com Python

### 2. Executar a Interface

```bash
python cybersecurity_hub_gui.py
```

A interface gráfica será aberta automaticamente!

## 📋 Funcionalidades da Interface

### ✅ Painel de Entrada
- **Campo de URL:** Digite ou cole a URL do site
- **Tipo de Análise:** Selecione o tipo:
  - Análise Completa (todos os testes)
  - Web Scraping (apenas scraping)
  - SQL Injection (apenas teste SQL)
  - Teste de Endpoints (apenas endpoints)
- **Botão Iniciar:** Inicia a análise
- **Barra de Progresso:** Mostra progresso em tempo real
- **Status:** Mostra status atual da análise

### ✅ Abas de Resultados

#### 📊 Resumo
- Estatísticas gerais da análise
- Número de páginas visitadas
- Links, scripts, formulários encontrados
- Quantidade de vulnerabilidades

#### 🔴 Vulnerabilidades
- Lista completa de vulnerabilidades encontradas
- Classificadas por severidade (CRÍTICA, ALTA, MÉDIA)
- Avisos e recomendações

#### 📋 Detalhes
- Dados completos em formato JSON
- Todas as informações coletadas
- Estrutura completa dos resultados

#### 📝 Log
- Log em tempo real da execução
- Mensagens de status
- Erros e avisos
- Cores diferentes por tipo de mensagem

### ✅ Botões de Ação
- **💾 Salvar Resultados:** Salva todos os resultados em arquivo JSON
- **🗑️ Limpar:** Limpa todos os resultados e logs

## 🎨 Características da Interface

- ✅ **Interface Nativa:** Aplicação desktop nativa (não precisa de navegador)
- ✅ **Tema Escuro:** Interface moderna com tema escuro
- ✅ **Tempo Real:** Atualização em tempo real do progresso
- ✅ **Threading:** Execução em background (não trava a interface)
- ✅ **Múltiplas Abas:** Organização clara dos resultados
- ✅ **Log Colorido:** Diferentes cores para diferentes tipos de mensagem
- ✅ **Salvamento:** Exporta resultados em JSON

## 📊 Exemplo de Uso

1. **Execute:** `python cybersecurity_hub_gui.py`
2. **Cole a URL:** Ex: `https://example.com`
3. **Selecione o tipo:** "Análise Completa"
4. **Clique em:** "🚀 Iniciar Análise"
5. **Acompanhe:** Veja o progresso na barra e no log
6. **Analise:** Veja os resultados nas abas
7. **Salve:** Clique em "💾 Salvar Resultados" para exportar

## 🎯 Fluxo de Trabalho

```
1. Inserir URL
   ↓
2. Selecionar tipo de análise
   ↓
3. Clicar em "Iniciar Análise"
   ↓
4. Acompanhar progresso (barra + log)
   ↓
5. Ver resultados nas abas
   ↓
6. Salvar resultados (opcional)
```

## ⚠️ Avisos Importantes

- **Use apenas em sistemas autorizados!**
- A interface roda localmente (não precisa de servidor)
- Todos os resultados são salvos localmente
- A análise pode demorar alguns minutos

## 🔧 Requisitos

- Python 3.7+
- Tkinter (geralmente já vem com Python)
- Todas as dependências em `requirements.txt`
- Todos os scripts de análise no mesmo diretório

## 🐛 Solução de Problemas

### Tkinter não encontrado
**Linux:**
```bash
sudo apt-get install python3-tk
```

**Mac:**
```bash
brew install python-tk
```

### Erro ao importar módulos
Certifique-se de que todos os scripts estão no mesmo diretório:
- `web_scraper.py`
- `vulnerability_analyzer.py`
- `sql_injection_scanner.py`
- `endpoint_tester.py`

### Interface não abre
- Verifique se Python está instalado corretamente
- Execute: `python --version`
- Tente: `python3 cybersecurity_hub_gui.py`

## 📝 Notas

- A interface é totalmente nativa (não precisa de internet para funcionar)
- Todos os processos rodam localmente
- Os resultados são salvos no diretório do projeto
- A interface não trava durante a análise (usa threads)

## 🎨 Personalização

Você pode personalizar as cores editando `cybersecurity_hub_gui.py`:
- Cores de fundo
- Cores de texto
- Cores dos botões
- Tamanho da janela

## 🔐 Segurança

- A interface roda apenas localmente
- Nenhum dado é enviado para servidores externos
- Todos os resultados ficam no seu computador
- Use com responsabilidade!

