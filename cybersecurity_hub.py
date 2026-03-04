#!/usr/bin/env python3
"""
Cybersecurity Hub - Interface Web
Hub centralizado para análise de vulnerabilidades e segurança web
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
import threading
import time
from datetime import datetime
import subprocess
import sys

# Importa os módulos existentes
from web_scraper import WebScraper
from vulnerability_analyzer import VulnerabilityAnalyzer
from sql_injection_scanner import SQLInjectionScanner
from endpoint_tester import EndpointTester

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cybersecurity-hub-secret-key'
app.config['UPLOAD_FOLDER'] = 'scrape_results'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Armazena status das tarefas em execução
running_tasks = {}

class TaskManager:
    def __init__(self):
        self.tasks = {}
        self.results = {}
    
    def add_task(self, task_id, task_type, url):
        self.tasks[task_id] = {
            'id': task_id,
            'type': task_type,
            'url': url,
            'status': 'running',
            'progress': 0,
            'message': 'Iniciando...',
            'started_at': datetime.now().isoformat(),
            'results': None
        }
    
    def update_task(self, task_id, **kwargs):
        if task_id in self.tasks:
            self.tasks[task_id].update(kwargs)
    
    def get_task(self, task_id):
        return self.tasks.get(task_id, None)
    
    def get_all_tasks(self):
        return list(self.tasks.values())

task_manager = TaskManager()

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def start_scan():
    """Inicia um scan completo"""
    data = request.json
    url = data.get('url', '').strip()
    scan_type = data.get('type', 'full')  # full, scraper, sql, endpoints
    
    if not url:
        return jsonify({'error': 'URL é obrigatória'}), 400
    
    # Valida URL
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    task_id = f"task_{int(time.time() * 1000)}"
    
    # Inicia thread para executar o scan
    thread = threading.Thread(
        target=run_scan,
        args=(task_id, url, scan_type),
        daemon=True
    )
    thread.start()
    
    task_manager.add_task(task_id, scan_type, url)
    
    return jsonify({
        'task_id': task_id,
        'status': 'started',
        'message': 'Scan iniciado com sucesso'
    })

def run_scan(task_id, url, scan_type):
    """Executa o scan em background"""
    try:
        task_manager.update_task(task_id, message='Iniciando análise...', progress=10)
        
        results = {
            'scraper': None,
            'vulnerabilities': None,
            'sql_injection': None,
            'endpoints': None
        }
        
        # 1. Web Scraping
        if scan_type in ['full', 'scraper']:
            task_manager.update_task(task_id, message='Executando web scraping...', progress=20)
            try:
                scraper = WebScraper(url, max_depth=2, max_pages=30, threads=5)
                scraper.crawl()
                
                output_dir = f'scrape_results_{task_id}'
                scraper.save_results(output_dir)
                results['scraper'] = {
                    'status': 'completed',
                    'output_dir': output_dir,
                    'summary': {
                        'pages_visited': len(scraper.visited_urls),
                        'links_found': len(scraper.all_links),
                        'scripts_found': len(scraper.scripts),
                        'forms_found': len(scraper.forms),
                        'endpoints_found': len(scraper.endpoints),
                        'secrets_found': len(scraper.secrets)
                    }
                }
                task_manager.update_task(task_id, progress=50)
            except Exception as e:
                results['scraper'] = {'status': 'error', 'error': str(e)}
        
        # 2. Análise de Vulnerabilidades
        if scan_type in ['full', 'scraper'] and results['scraper']:
            task_manager.update_task(task_id, message='Analisando vulnerabilidades...', progress=60)
            try:
                output_dir = results['scraper']['output_dir']
                analyzer = VulnerabilityAnalyzer(output_dir)
                analyzer.analyze()
                
                # Coleta resultados
                vuln_data = {
                    'vulnerabilities': analyzer.vulnerabilities,
                    'warnings': analyzer.warnings,
                    'total': len(analyzer.vulnerabilities),
                    'warnings_count': len(analyzer.warnings)
                }
                
                results['vulnerabilities'] = vuln_data
                task_manager.update_task(task_id, progress=70)
            except Exception as e:
                results['vulnerabilities'] = {'status': 'error', 'error': str(e)}
        
        # 3. SQL Injection Scanner
        if scan_type in ['full', 'sql']:
            task_manager.update_task(task_id, message='Testando SQL Injection...', progress=75)
            try:
                # Extrai parâmetros da URL
                from urllib.parse import urlparse, parse_qs
                parsed = urlparse(url)
                if parsed.query:
                    sql_scanner = SQLInjectionScanner(url, threads=3, timeout=5)
                    # Não executa automaticamente (precisa de confirmação)
                    results['sql_injection'] = {
                        'status': 'ready',
                        'url': url,
                        'message': 'SQL Injection scanner pronto (requer confirmação manual)'
                    }
                else:
                    results['sql_injection'] = {
                        'status': 'skipped',
                        'message': 'URL não contém parâmetros para testar SQL Injection'
                    }
                task_manager.update_task(task_id, progress=85)
            except Exception as e:
                results['sql_injection'] = {'status': 'error', 'error': str(e)}
        
        # 4. Endpoint Tester
        if scan_type in ['full', 'endpoints'] and results.get('scraper'):
            task_manager.update_task(task_id, message='Testando endpoints...', progress=90)
            try:
                output_dir = results['scraper']['output_dir']
                tester = EndpointTester(output_dir, threads=3, timeout=5)
                tester.load_data()
                
                # Testa alguns endpoints críticos
                vulnerable = tester.test_sensitive_endpoints()
                
                results['endpoints'] = {
                    'status': 'completed',
                    'vulnerable_count': len(vulnerable),
                    'vulnerable_endpoints': [
                        {
                            'endpoint': r.get('clean_endpoint', r.get('endpoint', '')),
                            'status': r.get('status'),
                            'issues': r.get('issues', [])
                        }
                        for r in vulnerable[:10]
                    ]
                }
                task_manager.update_task(task_id, progress=95)
            except Exception as e:
                results['endpoints'] = {'status': 'error', 'error': str(e)}
        
        # Finaliza
        task_manager.update_task(
            task_id,
            status='completed',
            progress=100,
            message='Scan completo!',
            results=results,
            completed_at=datetime.now().isoformat()
        )
        
    except Exception as e:
        task_manager.update_task(
            task_id,
            status='error',
            message=f'Erro: {str(e)}',
            error=str(e)
        )

@app.route('/api/task/<task_id>')
def get_task_status(task_id):
    """Retorna status de uma tarefa"""
    task = task_manager.get_task(task_id)
    if task:
        return jsonify(task)
    return jsonify({'error': 'Tarefa não encontrada'}), 404

@app.route('/api/tasks')
def get_all_tasks():
    """Retorna todas as tarefas"""
    return jsonify(task_manager.get_all_tasks())

@app.route('/api/results/<task_id>')
def get_results(task_id):
    """Retorna resultados detalhados de uma tarefa"""
    task = task_manager.get_task(task_id)
    if not task:
        return jsonify({'error': 'Tarefa não encontrada'}), 404
    
    if task['status'] != 'completed':
        return jsonify({'error': 'Tarefa ainda não concluída'}), 400
    
    return jsonify(task.get('results', {}))

@app.route('/api/download/<task_id>/<file_type>')
def download_file(task_id, file_type):
    """Download de arquivos de resultados"""
    task = task_manager.get_task(task_id)
    if not task or task['status'] != 'completed':
        return jsonify({'error': 'Tarefa não encontrada ou não concluída'}), 404
    
    results = task.get('results', {})
    scraper_result = results.get('scraper', {})
    output_dir = scraper_result.get('output_dir')
    
    if not output_dir or not os.path.exists(output_dir):
        return jsonify({'error': 'Diretório de resultados não encontrado'}), 404
    
    file_map = {
        'summary': 'summary.json',
        'endpoints': 'endpoints.txt',
        'scripts': 'scripts.json',
        'forms': 'forms.json',
        'links': 'links.txt',
        'vulnerabilities': 'vulnerability_report.txt'
    }
    
    filename = file_map.get(file_type)
    if not filename:
        return jsonify({'error': 'Tipo de arquivo inválido'}), 400
    
    filepath = os.path.join(output_dir, filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'Arquivo não encontrado'}), 404
    
    return send_file(filepath, as_attachment=True)

if __name__ == '__main__':
    # Cria diretório de resultados se não existir
    os.makedirs('scrape_results', exist_ok=True)
    
    print("\n" + "="*60)
    print("🔒 CYBERSECURITY HUB")
    print("="*60)
    print("\n🌐 Interface web disponível em: http://localhost:5000")
    print("📊 Acesse no navegador para começar a análise")
    print("\n⚠️  Use apenas em sistemas autorizados!\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

