#!/usr/bin/env python3
"""
Cybersecurity Hub - Interface Gráfica Nativa
Hub centralizado para análise de vulnerabilidades e segurança web
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import queue
import os
import sys
import json
import importlib
from datetime import datetime
from urllib.parse import urlparse, urljoin

# Matplotlib para exibir gráficos na GUI
try:
    import matplotlib
    matplotlib.use('TkAgg')
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# Importa os módulos existentes
try:
    from web_scraper import WebScraper
    from vulnerability_analyzer import VulnerabilityAnalyzer
    from sql_injection_scanner import SQLInjectionScanner
    from endpoint_tester import EndpointTester
    from dirb_scanner import DirbScanner
    from security_headers_analyzer import SecurityHeadersAnalyzer
    from xss_scanner import XSSScanner
    from cors_scanner import CORSScanner
    from server_info_scanner import ServerInfoScanner
    from auth_manager import AuthManager
    from subdomain_scanner import SubdomainScanner
    from screenshot_capture import ScreenshotCapture
    from notifications import Notifications
    from visualizations import SecurityVisualizations
    from port_scanner import PortScanner
    from api_discovery import APIDiscovery
    from api_fuzzer import APIFuzzer
    from path_traversal_scanner import PathTraversalScanner
    from command_injection_scanner import CommandInjectionScanner
    from ssrf_scanner import SSRFScanner
    from idor_scanner import IDORScanner
    from auth_scanner import BrokenAuthScanner
except ImportError as e:
    print(f"Erro ao importar módulos: {e}")
    print("Certifique-se de que todos os scripts estão no mesmo diretório")

class CybersecurityHubGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Cybersecurity Hub - Análise de Vulnerabilidades")
        self.root.geometry("1400x900")
        
        # Variáveis
        self.current_task = None
        self.results = {}
        self.message_queue = queue.Queue()
        self.auth_manager = AuthManager()
        self.filtered_results = {}
        self.wordlists_config_file = 'wordlists_config.json'
        self.wordlists = self.load_wordlists_config()
        self.notifications = Notifications()
        self.visualizations = SecurityVisualizations()
        self.config_file = 'scanner_config.json'
        self.scanner_config = self.load_scanner_config()
        
        # Interface
        self.create_widgets()
        
        # Verifica mensagens da queue
        self.root.after(100, self.process_queue)
    
    def create_widgets(self):
        """Cria os widgets da interface"""
        # Header com título
        header_frame = tk.Frame(self.root, bg='#f0f0f0', relief=tk.FLAT)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_frame = tk.Frame(header_frame, bg='#f0f0f0')
        title_frame.pack(fill=tk.X, padx=15, pady=10)
        
        title_label = tk.Label(title_frame, 
                               text="Cybersecurity Hub",
                               font=('Arial', 20, 'bold'),
                               bg='#f0f0f0')
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(title_frame,
                                 text="Análise de Vulnerabilidades e Segurança Web",
                                 font=('Arial', 10),
                                 bg='#f0f0f0',
                                 fg='#666666')
        subtitle_label.pack(side=tk.LEFT, padx=(15, 0))
        
        # Toolbar
        toolbar_frame = tk.Frame(self.root, bg='#e0e0e0', relief=tk.FLAT, bd=1)
        toolbar_frame.pack(fill=tk.X, padx=0, pady=0)
        
        # Botões principais na toolbar
        toolbar_buttons = tk.Frame(toolbar_frame, bg='#e0e0e0')
        toolbar_buttons.pack(side=tk.LEFT, padx=10, pady=8)
        
        self.start_btn = tk.Button(toolbar_buttons,
                                  text="▶ Iniciar Análise",
                                  command=self.start_scan,
                                  font=('Arial', 10, 'bold'),
                                  bg='#4CAF50',
                                  fg='white',
                                  relief=tk.FLAT,
                                  padx=15,
                                  pady=5,
                                  cursor='hand2')
        self.start_btn.pack(side=tk.LEFT, padx=2)
        
        save_btn = tk.Button(toolbar_buttons,
                           text="💾 Salvar",
                           command=self.save_results,
                           font=('Arial', 9),
                           bg='#2196F3',
                           fg='white',
                           relief=tk.FLAT,
                           padx=12,
                           pady=5,
                           cursor='hand2')
        save_btn.pack(side=tk.LEFT, padx=2)
        
        clear_btn = tk.Button(toolbar_buttons,
                             text="🗑 Limpar",
                             command=self.clear_results,
                             font=('Arial', 9),
                             bg='#f44336',
                             fg='white',
                             relief=tk.FLAT,
                             padx=12,
                             pady=5,
                             cursor='hand2')
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        # Separador
        separator1 = tk.Frame(toolbar_frame, bg='#b0b0b0', width=1)
        separator1.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        # Botões de configuração na toolbar
        config_buttons = tk.Frame(toolbar_frame, bg='#e0e0e0')
        config_buttons.pack(side=tk.LEFT, padx=5, pady=8)
        
        config_auth_btn = tk.Button(config_buttons,
                                   text="🔐 Autenticação",
                                   command=self.config_auth,
                                   font=('Arial', 9),
                                   relief=tk.FLAT,
                                   padx=10,
                                   pady=5,
                                   cursor='hand2')
        config_auth_btn.pack(side=tk.LEFT, padx=2)
        
        wordlists_btn = tk.Button(config_buttons,
                                 text="📋 Wordlists",
                                 command=self.config_wordlists,
                                 font=('Arial', 9),
                                 relief=tk.FLAT,
                                 padx=10,
                                 pady=5,
                                 cursor='hand2')
        wordlists_btn.pack(side=tk.LEFT, padx=2)
        
        notifications_btn = tk.Button(config_buttons,
                                     text="🔔 Notificações",
                                     command=self.config_notifications,
                                     font=('Arial', 9),
                                     relief=tk.FLAT,
                                     padx=10,
                                     pady=5,
                                     cursor='hand2')
        notifications_btn.pack(side=tk.LEFT, padx=2)
        
        advanced_config_btn = tk.Button(config_buttons,
                                       text="⚙ Configurações",
                                       command=self.config_advanced,
                                       font=('Arial', 9),
                                       relief=tk.FLAT,
                                       padx=10,
                                       pady=5,
                                       cursor='hand2')
        advanced_config_btn.pack(side=tk.LEFT, padx=2)
        
        # Barra de progresso na toolbar (direita)
        progress_frame = tk.Frame(toolbar_frame, bg='#e0e0e0')
        progress_frame.pack(side=tk.RIGHT, padx=10, pady=8)
        
        self.progress_var = tk.StringVar(value="Aguardando...")
        self.progress_label = tk.Label(progress_frame, 
                                      textvariable=self.progress_var,
                                      font=('Arial', 9),
                                      bg='#e0e0e0')
        self.progress_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate', length=200)
        self.progress_bar.pack(side=tk.RIGHT, padx=5)
        
        # Warning
        warning_frame = tk.Frame(self.root, bg='#fff3cd', relief=tk.FLAT, bd=1)
        warning_frame.pack(fill=tk.X, padx=0, pady=0)
        
        warning_label = tk.Label(warning_frame,
                                 text="⚠ AVISO: Use apenas em sistemas que você tem AUTORIZAÇÃO para testar!",
                                 bg='#fff3cd',
                                 fg='#856404',
                                 font=('Arial', 9, 'bold'))
        warning_label.pack(pady=8)
        
        # Main container
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Input (mais compacto)
        left_panel = tk.LabelFrame(main_container, text="Configurações de Análise", width=320)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Right panel - Results
        right_panel = tk.Frame(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_input_panel(left_panel)
        self.create_results_panel(right_panel)
    
    def create_input_panel(self, parent):
        """Cria painel de entrada"""
        # Container com scroll para tipos de análise
        canvas = tk.Canvas(parent, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # URL Input
        url_frame = tk.LabelFrame(scrollable_frame, text="URL do Alvo", font=('Arial', 9, 'bold'))
        url_frame.pack(fill=tk.X, padx=10, pady=(10, 10))
        
        self.url_entry = tk.Entry(url_frame, width=35, font=('Arial', 10))
        self.url_entry.pack(fill=tk.X, padx=8, pady=8)
        self.url_entry.insert(0, "https://example.com")
        
        # Scan Type
        type_frame = tk.LabelFrame(scrollable_frame, text="Tipo de Análise (Selecione múltiplos)", font=('Arial', 9, 'bold'))
        type_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Variáveis para cada tipo de scan (checkboxes)
        self.scan_types = {}
        
        types = [
            ("🔍 Análise Completa", "full"),
            ("🕷 Web Scraping", "scraper"),
            ("💉 SQL Injection", "sql"),
            ("⚠ XSS Scanner", "xss"),
            ("🛡 Security Headers", "headers"),
            ("🌐 CORS Scanner", "cors"),
            ("ℹ Informações do Servidor", "server_info"),
            ("🔎 Subdomain Enumeration", "subdomain"),
            ("📡 Teste de Endpoints", "endpoints"),
            ("📁 Directory Brute Force (Dirb)", "dirb"),
            ("🔌 Port Scanner", "port"),
            ("🔗 API Discovery", "api_discovery"),
            ("🎯 API Fuzzing", "api_fuzzing"),
            ("📂 Path Traversal", "path_traversal"),
            ("⚡ Command Injection", "command_injection"),
            ("🌍 SSRF Scanner", "ssrf"),
            ("🔓 IDOR Scanner", "idor"),
            ("🔐 Broken Authentication", "broken_auth")
        ]
        
        type_inner = tk.Frame(type_frame)
        type_inner.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Botões de seleção rápida
        quick_select_frame = tk.Frame(type_inner)
        quick_select_frame.pack(fill=tk.X, padx=3, pady=5)
        
        def select_all():
            for var in self.scan_types.values():
                var.set(True)
        
        def deselect_all():
            for var in self.scan_types.values():
                var.set(False)
        
        def select_full():
            deselect_all()
            if "full" in self.scan_types:
                self.scan_types["full"].set(True)
        
        # Flag para evitar loops infinitos
        self._updating_scan_types = False
        
        # Callback para quando "full" é selecionado - desmarca todos os outros
        def on_full_select(*args):
            if self._updating_scan_types:
                return
            if self.scan_types["full"].get():
                self._updating_scan_types = True
                # Se "full" foi selecionado, desmarca todos os outros
                for scan_type, var in self.scan_types.items():
                    if scan_type != "full":
                        var.set(False)
                self._updating_scan_types = False
        
        # Callback para quando qualquer outro é selecionado - desmarca "full"
        def on_other_select(scan_type):
            def callback(*args):
                if self._updating_scan_types:
                    return
                if self.scan_types[scan_type].get() and self.scan_types["full"].get():
                    self._updating_scan_types = True
                    # Se outro foi selecionado e "full" está selecionado, desmarca "full"
                    self.scan_types["full"].set(False)
                    self._updating_scan_types = False
            return callback
        
        tk.Button(quick_select_frame, text="Selecionar Todos", command=select_all, font=('Arial', 8)).pack(side=tk.LEFT, padx=2)
        tk.Button(quick_select_frame, text="Deselecionar Todos", command=deselect_all, font=('Arial', 8)).pack(side=tk.LEFT, padx=2)
        tk.Button(quick_select_frame, text="Apenas Completa", command=select_full, font=('Arial', 8)).pack(side=tk.LEFT, padx=2)
        
        # Separador
        separator = tk.Frame(type_inner, height=1, bg='#ccc')
        separator.pack(fill=tk.X, padx=3, pady=3)
        
        # Checkboxes para cada tipo
        for text, value in types:
            var = tk.BooleanVar()
            self.scan_types[value] = var
            
            # Por padrão, "Análise Completa" está selecionada
            if value == "full":
                var.set(True)
                # Adiciona callback para quando "full" é selecionado
                var.trace_add('write', lambda *args, v=value: on_full_select())
            else:
                # Adiciona callback para quando outros são selecionados
                var.trace_add('write', lambda *args, v=value: on_other_select(v)())
            
            cb = tk.Checkbutton(type_inner,
                               text=text,
                               variable=var,
                               anchor='w',
                               font=('Arial', 9))
            cb.pack(fill=tk.X, padx=3, pady=2)
        
        # Authentication Section
        auth_frame = tk.LabelFrame(scrollable_frame, text="Autenticação (Opcional)", font=('Arial', 9, 'bold'))
        auth_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.auth_type = tk.StringVar(value="none")
        auth_inner = tk.Frame(auth_frame)
        auth_inner.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Radiobutton(auth_inner, text="Nenhuma", variable=self.auth_type, value="none", font=('Arial', 9)).pack(anchor=tk.W, padx=3, pady=2)
        tk.Radiobutton(auth_inner, text="Basic Auth", variable=self.auth_type, value="basic", font=('Arial', 9)).pack(anchor=tk.W, padx=3, pady=2)
        tk.Radiobutton(auth_inner, text="Bearer Token", variable=self.auth_type, value="bearer", font=('Arial', 9)).pack(anchor=tk.W, padx=3, pady=2)
        tk.Radiobutton(auth_inner, text="Session Cookie", variable=self.auth_type, value="cookie", font=('Arial', 9)).pack(anchor=tk.W, padx=3, pady=2)
        
        # Status
        status_frame = tk.LabelFrame(scrollable_frame, text="Status", font=('Arial', 9, 'bold'))
        status_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.status_var = tk.StringVar(value="Pronto")
        self.status_label = tk.Label(status_frame, 
                                     textvariable=self.status_var,
                                     font=('Arial', 10),
                                     fg='#4CAF50')
        self.status_label.pack(padx=8, pady=8)
        
        # Pack canvas e scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_results_panel(self, parent):
        """Cria painel de resultados"""
        # Notebook (tabs) - estilo padrão
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Tab 1: Debug (PRIMEIRO - Log detalhado) - ESTILO TERMINAL
        debug_frame = tk.Frame(self.notebook)
        self.notebook.add(debug_frame, text="Debug")
        
        # Frame para controles de debug
        debug_controls = tk.Frame(debug_frame)
        debug_controls.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(debug_controls, text="Debug em Tempo Real:").pack(side=tk.LEFT, padx=5)
        
        self.debug_enabled = tk.BooleanVar(value=True)
        debug_check = tk.Checkbutton(debug_controls, text="Ativar", variable=self.debug_enabled)
        debug_check.pack(side=tk.LEFT, padx=5)
        
        clear_debug_btn = tk.Button(debug_controls, text="Limpar Debug", command=self.clear_debug)
        clear_debug_btn.pack(side=tk.LEFT, padx=5)
        
        # Área de texto com estilo TERMINAL
        self.debug_text = scrolledtext.ScrolledText(debug_frame,
                                                    font=('Courier', 8),
                                                    wrap=tk.WORD,
                                                    bg='#1e1e1e',
                                                    fg='#00ff00',
                                                    insertbackground='#00ff00')
        self.debug_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 2: Summary - ESTILO TERMINAL
        summary_frame = tk.Frame(self.notebook)
        self.notebook.add(summary_frame, text="Resumo")
        
        # Busca e filtros
        search_frame = tk.Frame(summary_frame)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.filter_results())
        
        tk.Label(search_frame, text="Filtrar por:").pack(side=tk.LEFT, padx=5)
        self.filter_var = tk.StringVar(value="all")
        filter_menu = tk.OptionMenu(search_frame, self.filter_var, "all", "vulnerabilities", "endpoints", "sql", "xss", "headers", "cors", command=lambda x: self.filter_results())
        filter_menu.pack(side=tk.LEFT, padx=5)
        
        # Botão para visualizar gráficos
        view_charts_btn = tk.Button(search_frame, text="Ver Gráficos", command=self.view_charts)
        view_charts_btn.pack(side=tk.LEFT, padx=5)
        
        self.summary_text = scrolledtext.ScrolledText(summary_frame,
                                                      font=('Courier', 10),
                                                      wrap=tk.WORD,
                                                      bg='#1e1e1e',
                                                      fg='#00ff00',
                                                      insertbackground='#00ff00')
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 3: Vulnerabilities - ESTILO TERMINAL
        vuln_frame = tk.Frame(self.notebook)
        self.notebook.add(vuln_frame, text="Vulnerabilidades")
        
        self.vuln_text = scrolledtext.ScrolledText(vuln_frame,
                                                   font=('Courier', 10),
                                                   wrap=tk.WORD,
                                                   bg='#1e1e1e',
                                                   fg='#ffaa00',
                                                   insertbackground='#ffaa00')
        self.vuln_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 4: Details - ESTILO TERMINAL
        details_frame = tk.Frame(self.notebook)
        self.notebook.add(details_frame, text="Detalhes")
        
        self.details_text = scrolledtext.ScrolledText(details_frame,
                                                     font=('Courier', 9),
                                                     wrap=tk.WORD,
                                                     bg='#1e1e1e',
                                                     fg='#00ff00',
                                                     insertbackground='#00ff00')
        self.details_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 5: Log - ESTILO TERMINAL
        log_frame = tk.Frame(self.notebook)
        self.notebook.add(log_frame, text="Log")
        
        self.log_text = scrolledtext.ScrolledText(log_frame,
                                                  font=('Courier', 9),
                                                  wrap=tk.WORD,
                                                  bg='#1e1e1e',
                                                  fg='#00ff00',
                                                  insertbackground='#00ff00')
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 6: Gráficos - Visualização embutida
        charts_frame = tk.Frame(self.notebook)
        self.notebook.add(charts_frame, text="Gráficos")
        
        # Frame para controles
        charts_controls = tk.Frame(charts_frame)
        charts_controls.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(charts_controls, text="Gráficos Gerados:").pack(side=tk.LEFT, padx=5)
        
        self.chart_type_var = tk.StringVar(value="vulnerabilities")
        chart_types = ["vulnerabilities", "security_score", "endpoints", "timeline"]
        chart_menu = tk.OptionMenu(charts_controls, self.chart_type_var, *chart_types, command=lambda x: self.update_chart_display())
        chart_menu.pack(side=tk.LEFT, padx=5)
        
        refresh_chart_btn = tk.Button(charts_controls, text="Atualizar", command=self.update_chart_display)
        refresh_chart_btn.pack(side=tk.LEFT, padx=5)
        
        # Frame para o gráfico
        self.chart_container = tk.Frame(charts_frame)
        self.chart_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Placeholder inicial
        self.chart_placeholder = tk.Label(self.chart_container, 
                                         text="Execute uma análise completa para gerar gráficos",
                                         font=('Arial', 12))
        self.chart_placeholder.pack(expand=True)
        
        # Botões removidos daqui - agora estão na toolbar
    
    def log(self, message, level="INFO"):
        """Adiciona mensagem ao log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] [{level}] {message}\n")
        self.log_text.see(tk.END)
    
    def debug(self, module, message, level="INFO"):
        """Adiciona mensagem de debug detalhada"""
        if not self.debug_enabled.get():
            return
        
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        # Cores por nível
        color_tags = {
            "INFO": "debug_info",
            "SUCCESS": "debug_success",
            "WARNING": "debug_warning",
            "ERROR": "debug_error"
        }
        
        tag = color_tags.get(level, "debug_info")
        formatted_msg = f"[{timestamp}] [{module}] {message}\n"
        
        self.debug_text.insert(tk.END, formatted_msg, tag)
        self.debug_text.see(tk.END)
        
        # Configura tags de cor (estilo terminal)
        self.debug_text.tag_config("debug_info", foreground="#00ff00")
        self.debug_text.tag_config("debug_success", foreground="#00ff00")
        self.debug_text.tag_config("debug_warning", foreground="#ffaa00")
        self.debug_text.tag_config("debug_error", foreground="#ff0000")
    
    def clear_debug(self):
        """Limpa o debug"""
        self.debug_text.delete(1.0, tk.END)
    
    def config_auth(self):
        """Abre diálogo de configuração de autenticação"""
        auth_window = tk.Toplevel(self.root)
        auth_window.title("Configurar Autenticação")
        auth_window.geometry("400x300")
        
        auth_type = self.auth_type.get()
        
        if auth_type == "basic":
            tk.Label(auth_window, text="Username:").pack(pady=5)
            username_entry = tk.Entry(auth_window, width=40)
            username_entry.pack(pady=5)
            
            tk.Label(auth_window, text="Password:").pack(pady=5)
            password_entry = tk.Entry(auth_window, width=40, show="*")
            password_entry.pack(pady=5)
            
            def save_basic():
                self.auth_manager.set_basic_auth(username_entry.get(), password_entry.get())
                messagebox.showinfo("Sucesso", "Autenticação Basic configurada!")
                auth_window.destroy()
            
            tk.Button(auth_window, text="Salvar", command=save_basic).pack(pady=10)
        
        elif auth_type == "bearer":
            tk.Label(auth_window, text="Bearer Token:").pack(pady=5)
            token_entry = tk.Entry(auth_window, width=40)
            token_entry.pack(pady=5)
            
            def save_bearer():
                self.auth_manager.set_bearer_token(token_entry.get())
                messagebox.showinfo("Sucesso", "Bearer Token configurado!")
                auth_window.destroy()
            
            tk.Button(auth_window, text="Salvar", command=save_bearer).pack(pady=10)
        
        elif auth_type == "cookie":
            tk.Label(auth_window, text="Cookie (ex: sessionid=abc123):").pack(pady=5)
            cookie_entry = tk.Entry(auth_window, width=40)
            cookie_entry.pack(pady=5)
            
            def save_cookie():
                cookie_str = cookie_entry.get()
                if '=' in cookie_str:
                    name, value = cookie_str.split('=', 1)
                    self.auth_manager.set_session_cookie(name.strip(), value.strip())
                    messagebox.showinfo("Sucesso", "Session Cookie configurado!")
                    auth_window.destroy()
                else:
                    messagebox.showerror("Erro", "Formato inválido! Use: nome=valor")
            
            tk.Button(auth_window, text="Salvar", command=save_cookie).pack(pady=10)
        
        else:
            messagebox.showinfo("Info", "Selecione um tipo de autenticação primeiro!")
            auth_window.destroy()
    
    def load_wordlists_config(self):
        """Carrega configuração de wordlists"""
        if os.path.exists(self.wordlists_config_file):
            try:
                with open(self.wordlists_config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {
                    'dirb': {'type': 'url', 'value': 'https://raw.githubusercontent.com/v0re/dirb/master/wordlists/common.txt'},
                    'subdomain': {'type': 'builtin', 'value': 'builtin'}
                }
        return {
            'dirb': {'type': 'url', 'value': 'https://raw.githubusercontent.com/v0re/dirb/master/wordlists/common.txt'},
            'subdomain': {'type': 'builtin', 'value': 'builtin'}
        }
    
    def save_wordlists_config(self):
        """Salva configuração de wordlists"""
        with open(self.wordlists_config_file, 'w', encoding='utf-8') as f:
            json.dump(self.wordlists, f, indent=2, ensure_ascii=False)
    
    def config_wordlists(self):
        """Abre janela de configuração de wordlists"""
        wordlists_window = tk.Toplevel(self.root)
        wordlists_window.title("Gerenciar Wordlists")
        wordlists_window.geometry("700x600")
        
        # Frame principal
        main_frame = tk.Frame(wordlists_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título
        title_label = tk.Label(main_frame, text="Gerenciar Wordlists", font=('Arial', 14, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # Notebook para diferentes tipos de wordlists
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Directory Brute Force (Dirb)
        dirb_frame = tk.Frame(notebook)
        notebook.add(dirb_frame, text="Dirb Scanner")
        self.create_wordlist_tab(dirb_frame, 'dirb', 'Directory Brute Force')
        
        # Tab 2: Subdomain Enumeration
        subdomain_frame = tk.Frame(notebook)
        notebook.add(subdomain_frame, text="Subdomain Scanner")
        self.create_wordlist_tab(subdomain_frame, 'subdomain', 'Subdomain Enumeration')
        
        # Botão fechar
        close_btn = tk.Button(main_frame, text="Fechar", command=wordlists_window.destroy)
        close_btn.pack(pady=10)
    
    def create_wordlist_tab(self, parent, wordlist_type, title):
        """Cria aba de configuração de wordlist"""
        # Título
        tk.Label(parent, text=f"Wordlist para {title}", font=('Arial', 11, 'bold')).pack(pady=10)
        
        # Frame de seleção
        selection_frame = tk.LabelFrame(parent, text="Tipo de Wordlist")
        selection_frame.pack(fill=tk.X, padx=10, pady=10)
        
        wordlist_type_var = tk.StringVar()
        current_config = self.wordlists.get(wordlist_type, {'type': 'url', 'value': ''})
        wordlist_type_var.set(current_config.get('type', 'url'))
        
        tk.Radiobutton(selection_frame, text="URL da Internet", variable=wordlist_type_var, value="url").pack(anchor=tk.W, padx=10, pady=5)
        tk.Radiobutton(selection_frame, text="Arquivo Local", variable=wordlist_type_var, value="file").pack(anchor=tk.W, padx=10, pady=5)
        if wordlist_type == 'subdomain':
            tk.Radiobutton(selection_frame, text="Wordlist Integrada (Padrão)", variable=wordlist_type_var, value="builtin").pack(anchor=tk.W, padx=10, pady=5)
        
        # Frame de URL
        url_frame = tk.LabelFrame(parent, text="URL da Wordlist")
        url_frame.pack(fill=tk.X, padx=10, pady=10)
        
        url_entry = tk.Entry(url_frame, width=60)
        url_entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
        if current_config.get('type') == 'url':
            url_entry.insert(0, current_config.get('value', ''))
        
        def test_url():
            url = url_entry.get().strip()
            if not url:
                messagebox.showerror("Erro", "Digite uma URL!")
                return
            try:
                import requests
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    lines = len(response.text.splitlines())
                    messagebox.showinfo("Sucesso", f"URL válida! Wordlist contém {lines} linhas.")
                else:
                    messagebox.showerror("Erro", f"Erro ao acessar URL: Status {response.status_code}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao testar URL: {str(e)}")
        
        test_url_btn = tk.Button(url_frame, text="Testar URL", command=test_url)
        test_url_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Frame de Arquivo
        file_frame = tk.LabelFrame(parent, text="Arquivo Local")
        file_frame.pack(fill=tk.X, padx=10, pady=10)
        
        file_path_var = tk.StringVar()
        if current_config.get('type') == 'file':
            file_path_var.set(current_config.get('value', ''))
        
        file_entry = tk.Entry(file_frame, textvariable=file_path_var, width=50)
        file_entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
        
        def browse_file():
            filename = filedialog.askopenfilename(
                title="Selecionar Wordlist",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if filename:
                file_path_var.set(filename)
                # Conta linhas do arquivo
                try:
                    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = len(f.readlines())
                    messagebox.showinfo("Sucesso", f"Arquivo selecionado! Contém {lines} linhas.")
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao ler arquivo: {str(e)}")
        
        browse_btn = tk.Button(file_frame, text="Procurar...", command=browse_file)
        browse_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Função para salvar
        def save_wordlist():
            wl_type = wordlist_type_var.get()
            
            if wl_type == 'url':
                url = url_entry.get().strip()
                if not url:
                    messagebox.showerror("Erro", "Digite uma URL!")
                    return
                self.wordlists[wordlist_type] = {'type': 'url', 'value': url}
            
            elif wl_type == 'file':
                file_path = file_path_var.get().strip()
                if not file_path:
                    messagebox.showerror("Erro", "Selecione um arquivo!")
                    return
                if not os.path.exists(file_path):
                    messagebox.showerror("Erro", "Arquivo não encontrado!")
                    return
                self.wordlists[wordlist_type] = {'type': 'file', 'value': file_path}
            
            elif wl_type == 'builtin':
                self.wordlists[wordlist_type] = {'type': 'builtin', 'value': 'builtin'}
            
            self.save_wordlists_config()
            messagebox.showinfo("Sucesso", f"Wordlist para {title} configurada com sucesso!")
        
        # Botão salvar
        save_btn = tk.Button(parent, text="Salvar Configuração", command=save_wordlist, bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'))
        save_btn.pack(pady=20)
        
        # Mostra configuração atual
        current_frame = tk.LabelFrame(parent, text="Configuração Atual")
        current_frame.pack(fill=tk.X, padx=10, pady=10)
        
        current_type = current_config.get('type', 'N/A')
        current_value = current_config.get('value', 'N/A')
        
        if current_type == 'url':
            current_text = f"Tipo: URL\nURL: {current_value}"
        elif current_type == 'file':
            current_text = f"Tipo: Arquivo Local\nCaminho: {current_value}"
        elif current_type == 'builtin':
            current_text = f"Tipo: Wordlist Integrada (Padrão)"
        else:
            current_text = "Nenhuma configuração"
        
        tk.Label(current_frame, text=current_text, justify=tk.LEFT, anchor=tk.W).pack(padx=10, pady=10, fill=tk.X)
    
    def get_wordlist(self, wordlist_type):
        """Retorna a wordlist configurada para o tipo especificado"""
        config = self.wordlists.get(wordlist_type, {})
        wl_type = config.get('type', 'url')
        value = config.get('value', '')
        
        if wl_type == 'url':
            return value
        elif wl_type == 'file':
            if os.path.exists(value):
                return value
            else:
                return None
        elif wl_type == 'builtin':
            return 'builtin'
        return None
    
    def start_scan(self):
        """Inicia o scan"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showerror("Erro", "Por favor, insira uma URL!")
            return
        
        # Obtém tipos de scan selecionados
        selected_scans = [scan_type for scan_type, var in self.scan_types.items() if var.get()]
        
        if not selected_scans:
            messagebox.showerror("Erro", "Selecione pelo menos um tipo de análise!")
            return
        
        # Valida URL
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        try:
            parsed = urlparse(url)
            if not parsed.netloc:
                messagebox.showerror("Erro", "URL inválida!")
                return
        except:
            messagebox.showerror("Erro", "URL inválida!")
            return
        
        # Se "full" está selecionado, usa apenas ele
        if "full" in selected_scans:
            scan_type = "full"
        else:
            # Usa lista de scans selecionados
            scan_type = selected_scans
        
        # Desabilita botão
        self.start_btn.config(state=tk.DISABLED, text="⏸ Analisando...")
        self.progress_bar['value'] = 0
        self.progress_var.set("Iniciando análise...")
        self.status_var.set("Executando...")
        
        # Limpa resultados anteriores
        self.summary_text.delete(1.0, tk.END)
        self.vuln_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        self.log_text.delete(1.0, tk.END)
        
        # Inicia thread
        thread = threading.Thread(target=self.run_scan, args=(url, scan_type, selected_scans), daemon=True)
        thread.start()
    
    def run_scan(self, url, scan_type, selected_scans=None):
        """Executa o scan em background"""
        try:
            self.queue_message("INFO", f"Iniciando análise de: {url}")
            if isinstance(scan_type, list):
                self.queue_message("INFO", f"Tipos de análise selecionados: {', '.join(scan_type)}")
                self.debug("SCAN_SELECTION", f"Scans selecionados: {scan_type}")
            else:
                self.queue_message("INFO", f"Tipo de análise: {scan_type}")
                self.debug("SCAN_SELECTION", f"Scan type: {scan_type} (full scan)")
            
            # Função auxiliar para verificar se scan deve ser executado
            def should_run(scan_name):
                if scan_type == 'full':
                    return True
                elif isinstance(scan_type, list):
                    result = scan_name in scan_type
                    self.debug("SCAN_CHECK", f"Verificando '{scan_name}': {'SIM' if result else 'NÃO'} (lista: {scan_type})")
                    return result
                else:
                    result = scan_type == scan_name
                    self.debug("SCAN_CHECK", f"Verificando '{scan_name}': {'SIM' if result else 'NÃO'} (scan_type: {scan_type})")
                    return result
            
            results = {
                'scraper': None,
                'vulnerabilities': None,
                'sql_injection': None,
                'xss': None,
                'security_headers': None,
                'cors': None,
                'server_info': None,
                'subdomain': None,
                'endpoints': None,
                'dirb': None,
                'port_scan': None,
                'api_discovery': None,
                'api_fuzzing': None,
                'path_traversal': None,
                'command_injection': None,
                'ssrf': None,
                'idor': None,
                'broken_auth': None
            }
            
            # 1. Web Scraping
            if should_run('scraper'):
                self.update_progress(10, "Executando web scraping...")
                self.queue_message("INFO", "Iniciando web scraping...")
                self.debug("SCRAPER", f"Iniciando web scraping em: {url}")
                
                try:
                    scraper_config = self.scanner_config.get('scraper', {})
                    max_depth = scraper_config.get('max_depth', 2)
                    max_pages = scraper_config.get('max_pages', 30)
                    threads = scraper_config.get('threads', 5)
                    
                    scraper = WebScraper(url, max_depth=max_depth, max_pages=max_pages, threads=threads)
                    self.debug("SCRAPER", f"Configuração: max_depth={max_depth}, max_pages={max_pages}, threads={threads}")
                    scraper.crawl()
                    self.debug("SCRAPER", f"Crawling completo: {len(scraper.visited_urls)} páginas visitadas")
                    
                    output_dir = f'scrape_results_{int(datetime.now().timestamp())}'
                    scraper.save_results(output_dir)
                    
                    summary = {
                        'pages_visited': len(scraper.visited_urls),
                        'links_found': len(scraper.all_links),
                        'scripts_found': len(scraper.scripts),
                        'forms_found': len(scraper.forms),
                        'endpoints_found': len(scraper.endpoints),
                        'secrets_found': len(scraper.secrets)
                    }
                    
                    results['scraper'] = {
                        'status': 'completed',
                        'output_dir': output_dir,
                        'summary': summary
                    }
                    
                    self.queue_message("SUCCESS", f"Web scraping completo! {summary['pages_visited']} páginas visitadas")
                    self.update_progress(50, "Web scraping completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no web scraping: {str(e)}")
                    results['scraper'] = {'status': 'error', 'error': str(e)}
            
            # 2. Análise de Vulnerabilidades
            if should_run('scraper') and results.get('scraper'):
                self.update_progress(50, "Analisando vulnerabilidades...")
                self.queue_message("INFO", "Analisando vulnerabilidades...")
                self.debug("VULN_ANALYZER", "Iniciando análise de vulnerabilidades...")
                
                try:
                    output_dir = results['scraper']['output_dir']
                    self.debug("VULN_ANALYZER", f"Diretório de resultados: {output_dir}")
                    analyzer = VulnerabilityAnalyzer(output_dir)
                    analyzer.analyze()
                    self.debug("VULN_ANALYZER", f"Análise completa: {len(analyzer.vulnerabilities)} vulnerabilidades, {len(analyzer.warnings)} avisos")
                    
                    vuln_data = {
                        'vulnerabilities': analyzer.vulnerabilities,
                        'warnings': analyzer.warnings,
                        'total': len(analyzer.vulnerabilities),
                        'warnings_count': len(analyzer.warnings)
                    }
                    
                    results['vulnerabilities'] = vuln_data
                    self.queue_message("SUCCESS", f"Análise completa! {vuln_data['total']} vulnerabilidades encontradas")
                    self.update_progress(60, "Análise de vulnerabilidades completa")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro na análise: {str(e)}")
                    results['vulnerabilities'] = {'status': 'error', 'error': str(e)}
            
            # 3. SQL Injection
            if should_run('sql'):
                self.update_progress(65, "Testando SQL Injection...")
                self.queue_message("INFO", "Iniciando teste de SQL Injection...")
                self.debug("SQL_INJECTION", f"Iniciando teste de SQL Injection em: {url}")
                
                try:
                    # Extrai parâmetros da URL
                    from urllib.parse import urlparse, parse_qs
                    parsed = urlparse(url)
                    params = parse_qs(parsed.query)
                    
                    self.debug("SQL_INJECTION", f"Parâmetros encontrados na URL: {len(params)}")
                    
                    sql_vulnerabilities = []
                    
                    # Testa URL se tiver parâmetros
                    if params:
                        self.queue_message("INFO", f"Testando SQL Injection na URL com {len(params)} parâmetros...")
                        self.debug("SQL_INJECTION", f"Testando {len(params)} parâmetros: {list(params.keys())}")
                        sql_config = self.scanner_config.get('sql_injection', {})
                        threads = sql_config.get('threads', 3)
                        timeout = sql_config.get('timeout', 5)
                        scanner = SQLInjectionScanner(url, threads=threads, timeout=timeout)
                        self.debug("SQL_INJECTION", f"Configuração: threads={threads}, timeout={timeout}")
                        scanner.scan()
                        self.debug("SQL_INJECTION", f"Vulnerabilidades encontradas na URL: {len(scanner.vulnerabilities)}")
                        sql_vulnerabilities.extend(scanner.vulnerabilities)
                    
                    # Testa formulários encontrados no scraping
                    if results.get('scraper'):
                        output_dir = results['scraper']['output_dir']
                        forms_path = os.path.join(output_dir, 'forms.json')
                        if os.path.exists(forms_path):
                            import json
                            with open(forms_path, 'r', encoding='utf-8') as f:
                                forms = json.load(f)
                            
                            self.queue_message("INFO", f"Testando SQL Injection em {len(forms)} formulários encontrados...")
                            self.debug("SQL_INJECTION", f"Formulários encontrados: {len(forms)}")
                            
                            for idx, form in enumerate(forms[:10], 1):  # Limita a 10 formulários
                                form_url = form.get('action', url)
                                if not form_url.startswith('http'):
                                    form_url = urljoin(url, form_url)
                                
                                self.debug("SQL_INJECTION", f"Testando formulário {idx}/10: {form_url}")
                                
                                # Cria URL com parâmetros do formulário
                                form_params = form.get('inputs', [])
                                if form_params:
                                    test_url = form_url + '?' + '&'.join([f"{inp.get('name', 'test')}=TEST" for inp in form_params[:3]])
                                    try:
                                        sql_config = self.scanner_config.get('sql_injection', {})
                                        threads = sql_config.get('threads', 2)
                                        timeout = sql_config.get('timeout', 3)
                                        scanner = SQLInjectionScanner(test_url, threads=threads, timeout=timeout)
                                        scanner.scan()
                                        if scanner.vulnerabilities:
                                            self.debug("SQL_INJECTION", f"VULNERÁVEL! Formulário {idx} tem {len(scanner.vulnerabilities)} vulnerabilidades", "ERROR")
                                        sql_vulnerabilities.extend(scanner.vulnerabilities)
                                    except Exception as e:
                                        self.debug("SQL_INJECTION", f"Erro ao testar formulário {idx}: {str(e)}", "WARNING")
                    
                    if sql_vulnerabilities:
                        results['sql_injection'] = {
                            'status': 'completed',
                            'vulnerabilities': len(sql_vulnerabilities),
                            'vulnerable_params': [
                                {
                                    'param': v.get('parameter', ''),
                                    'payload': v.get('payload', ''),
                                    'type': v.get('type', '')
                                }
                                for v in sql_vulnerabilities[:20]
                            ]
                        }
                        self.queue_message("SUCCESS", f"SQL Injection: {len(sql_vulnerabilities)} vulnerabilidades encontradas")
                    else:
                        self.queue_message("INFO", "Nenhuma vulnerabilidade de SQL Injection encontrada")
                        results['sql_injection'] = {'status': 'completed', 'vulnerabilities': 0}
                    
                    self.update_progress(70, "SQL Injection completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no SQL Injection: {str(e)}")
                    import traceback
                    self.queue_message("ERROR", traceback.format_exc())
                    results['sql_injection'] = {'status': 'error', 'error': str(e)}
            
            # 4. XSS Scanner
            if should_run('xss'):
                self.update_progress(70, "Testando XSS...")
                self.queue_message("INFO", "Iniciando teste de XSS...")
                self.debug("XSS", f"Iniciando scan XSS em: {url}")
                
                try:
                    from urllib.parse import urlparse, parse_qs
                    parsed = urlparse(url)
                    params = parse_qs(parsed.query)
                    
                    if params:
                        self.debug("XSS", f"Testando {len(params)} parâmetros...")
                        xss_config = self.scanner_config.get('xss', {})
                        threads = xss_config.get('threads', 5)
                        timeout = xss_config.get('timeout', 5)
                        scanner = XSSScanner(url, threads=threads, timeout=timeout)
                        self.debug("XSS", f"Configuração: threads={threads}, timeout={timeout}")
                        vulnerabilities = scanner.scan()
                        
                        results['xss'] = {
                            'status': 'completed',
                            'vulnerabilities': len(vulnerabilities),
                            'vulnerable_params': [
                                {
                                    'parameter': v.get('parameter', ''),
                                    'payload': v.get('payload', ''),
                                    'type': v.get('type', ''),
                                    'url': v.get('url', '')
                                }
                                for v in vulnerabilities[:20]
                            ]
                        }
                        self.queue_message("SUCCESS", f"XSS: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("XSS", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "URL não possui parâmetros para testar XSS")
                        results['xss'] = {'status': 'skipped', 'reason': 'No parameters'}
                    
                    self.update_progress(72, "XSS completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no XSS: {str(e)}")
                    self.debug("XSS", f"ERRO: {str(e)}", "ERROR")
                    results['xss'] = {'status': 'error', 'error': str(e)}
            
            # 5. Security Headers Analyzer
            if should_run('headers'):
                self.update_progress(73, "Analisando headers de segurança...")
                self.queue_message("INFO", "Analisando headers de segurança...")
                self.debug("HEADERS", f"Analisando headers em: {url}")
                
                try:
                    analyzer = SecurityHeadersAnalyzer(url)
                    result = analyzer.analyze()
                    
                    results['security_headers'] = {
                        'status': 'completed',
                        'score': result.get('score', 0),
                        'present_headers': result.get('present_headers', []),
                        'missing_headers': result.get('missing_headers', []),
                        'issues': result.get('issues', []),
                        'warnings': result.get('warnings', [])
                    }
                    
                    self.queue_message("SUCCESS", f"Security Headers: Score {result.get('score', 0)}%")
                    self.debug("HEADERS", f"Score: {result.get('score', 0)}%")
                    
                    if result.get('issues'):
                        self.debug("HEADERS", f"Problemas encontrados: {len(result['issues'])}", "WARNING")
                    
                    self.update_progress(75, "Security Headers completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Security Headers: {str(e)}")
                    self.debug("HEADERS", f"ERRO: {str(e)}", "ERROR")
                    results['security_headers'] = {'status': 'error', 'error': str(e)}
            
            # 6. CORS Scanner
            if should_run('cors'):
                self.update_progress(76, "Testando CORS...")
                self.queue_message("INFO", "Testando configuração CORS...")
                self.debug("CORS", f"Testando CORS em: {url}")
                
                try:
                    scanner = CORSScanner(url)
                    result = scanner.test_cors()
                    
                    results['cors'] = {
                        'status': 'completed',
                        'vulnerable': result.get('vulnerable', False),
                        'cors_headers': result.get('cors_headers', {}),
                        'issues': result.get('issues', [])
                    }
                    
                    if result.get('vulnerable'):
                        self.queue_message("WARNING", f"CORS: {len(result.get('issues', []))} problemas encontrados")
                        self.debug("CORS", f"VULNERÁVEL! {len(result.get('issues', []))} problemas", "ERROR")
                    else:
                        self.queue_message("INFO", "CORS: Nenhum problema encontrado")
                        self.debug("CORS", "CORS configurado corretamente")
                    
                    self.update_progress(78, "CORS completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no CORS: {str(e)}")
                    self.debug("CORS", f"ERRO: {str(e)}", "ERROR")
                    results['cors'] = {'status': 'error', 'error': str(e)}
            
            # 7. Server Information Scanner
            if should_run('server_info'):
                self.update_progress(79, "Coletando informações do servidor...")
                self.queue_message("INFO", "Coletando informações do servidor...")
                self.debug("SERVER_INFO", f"Coletando informações de: {url}")
                
                try:
                    scanner = ServerInfoScanner(url)
                    info = scanner.scan()
                    
                    results['server_info'] = {
                        'status': 'completed',
                        'domain': info.get('domain', ''),
                        'ip_addresses': info.get('ip_addresses', []),
                        'ip_info': info.get('ip_info', []),
                        'dns': info.get('dns', {}),
                        'ssl': info.get('ssl', {}),
                        'server_headers': info.get('server_headers', {}),
                        'report': scanner.get_report()
                    }
                    
                    self.queue_message("SUCCESS", f"Informações do servidor coletadas!")
                    self.debug("SERVER_INFO", f"IPs encontrados: {len(info.get('ip_addresses', []))}")
                    if info.get('ip_info'):
                        first_ip = info['ip_info'][0]
                        self.debug("SERVER_INFO", f"Localização: {first_ip.get('city', 'N/A')}, {first_ip.get('country', 'N/A')}")
                    
                    self.update_progress(81, "Informações do servidor completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro ao coletar informações do servidor: {str(e)}")
                    self.debug("SERVER_INFO", f"ERRO: {str(e)}", "ERROR")
                    results['server_info'] = {'status': 'error', 'error': str(e)}
            
            # 8. Subdomain Enumeration
            if should_run('subdomain'):
                self.update_progress(82, "Enumerando subdomínios...")
                self.queue_message("INFO", "Iniciando enumeração de subdomínios...")
                domain = urlparse(url).netloc.split(':')[0]
                self.debug("SUBDOMAIN", f"Enumerando subdomínios de: {domain}")
                
                try:
                    subdomain_config = self.scanner_config.get('subdomain', {})
                    threads = subdomain_config.get('threads', 30)
                    timeout = subdomain_config.get('timeout', 3)
                    scanner = SubdomainScanner(domain, threads=threads, timeout=timeout)
                    self.debug("SUBDOMAIN", f"Configuração: threads={threads}, timeout={timeout}")
                    found = scanner.scan()
                    
                    results['subdomain'] = {
                        'status': 'completed',
                        'domain': domain,
                        'found_count': len(found),
                        'subdomains': [
                            {
                                'subdomain': s.get('subdomain', ''),
                                'ips': s.get('ips', []),
                                'method': s.get('method', '')
                            }
                            for s in found[:50]
                        ]
                    }
                    
                    self.queue_message("SUCCESS", f"Subdomínios: {len(found)} encontrados")
                    self.debug("SUBDOMAIN", f"Subdomínios encontrados: {len(found)}")
                    
                    self.update_progress(84, "Subdomain enumeration completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro na enumeração de subdomínios: {str(e)}")
                    self.debug("SUBDOMAIN", f"ERRO: {str(e)}", "ERROR")
                    results['subdomain'] = {'status': 'error', 'error': str(e)}
            
            # 9. Endpoint Tester - TODOS os endpoints
            if should_run('endpoints') and results.get('scraper'):
                self.update_progress(75, "Carregando endpoints...")
                self.queue_message("INFO", "Carregando endpoints para teste...")
                
                try:
                    output_dir = results['scraper']['output_dir']
                    endpoint_config = self.scanner_config.get('endpoints', {})
                    threads = endpoint_config.get('threads', 10)
                    timeout = endpoint_config.get('timeout', 8)
                    tester = EndpointTester(output_dir, threads=threads, timeout=timeout)
                    self.debug("ENDPOINTS", f"Configuração: threads={threads}, timeout={timeout}")
                    tester.load_data()
                    
                    total_endpoints = len(tester.endpoints)
                    self.queue_message("INFO", f"Total de endpoints encontrados: {total_endpoints}")
                    
                    # Testa TODOS os endpoints, não apenas os sensíveis
                    self.update_progress(80, f"Testando {total_endpoints} endpoints...")
                    self.queue_message("INFO", f"Testando TODOS os {total_endpoints} endpoints...")
                    self.debug("ENDPOINTS", f"Total de endpoints carregados: {total_endpoints}")
                    
                    # Filtra endpoints válidos (mais permissivo)
                    valid_endpoints = []
                    excluded_extensions = ('.png', '.svg', '.ico', '.jpg', '.jpeg', '.gif', '.css', '.js', '.woff', '.woff2', '.ttf', '.eot', '.mp4', '.mp3', '.pdf')
                    
                    for endpoint in tester.endpoints:
                        # Deve começar com http
                        if not endpoint.startswith('http'):
                            continue
                        
                        # Remove caracteres problemáticos mas permite : (será tratado pelo test_endpoint)
                        # Apenas rejeita se tiver caracteres muito problemáticos
                        if any(char in endpoint for char in ['<', '>', '{', '}']):
                            continue
                        
                        # Rejeita arquivos estáticos
                        endpoint_lower = endpoint.lower()
                        if endpoint_lower.endswith(excluded_extensions):
                            continue
                        
                        # Rejeita URLs com query strings muito longas ou suspeitas
                        if '?' in endpoint:
                            base_url = endpoint.split('?')[0]
                            if len(endpoint) - len(base_url) > 200:  # Query muito longa
                                continue
                        
                        valid_endpoints.append(endpoint)
                    
                    self.queue_message("INFO", f"Endpoints válidos para teste: {len(valid_endpoints)}")
                    
                    # Mostra alguns exemplos
                    if valid_endpoints:
                        examples = valid_endpoints[:5]
                        self.queue_message("INFO", f"Exemplos: {', '.join([e.split('/')[-1][:30] for e in examples])}")
                    
                    if len(valid_endpoints) == 0:
                        self.queue_message("WARNING", "Nenhum endpoint válido encontrado após filtragem!")
                        self.queue_message("INFO", "Verificando formato dos endpoints...")
                        # Debug: mostra alguns endpoints originais
                        if tester.endpoints:
                            sample = tester.endpoints[:3]
                            for ep in sample:
                                self.queue_message("INFO", f"  Exemplo endpoint: {ep[:80]}")
                    
                    # Testa todos os endpoints válidos
                    vulnerable = []
                    tested = 0
                    
                    if len(valid_endpoints) > 0:
                        from concurrent.futures import ThreadPoolExecutor, as_completed
                        
                        with ThreadPoolExecutor(max_workers=tester.threads) as executor:
                            futures = {executor.submit(tester.test_endpoint, ep): ep for ep in valid_endpoints}
                            
                            for future in as_completed(futures):
                                tested += 1
                                result = future.result()
                                if result:
                                    tester.results.append(result)
                                    if result.get('vulnerable') or result.get('issues'):
                                        vulnerable.append(result)
                                    
                                    # Atualiza progresso a cada 10 endpoints
                                    if tested % 10 == 0:
                                        progress = 80 + int((tested / len(valid_endpoints)) * 15)
                                        self.update_progress(progress, f"Testados {tested}/{len(valid_endpoints)} endpoints...")
                                        self.queue_message("INFO", f"Progresso: {tested}/{len(valid_endpoints)} endpoints testados")
                                        self.debug("ENDPOINTS", f"Progresso: {tested}/{len(valid_endpoints)} testados, {len(vulnerable)} vulneráveis encontrados")
                                    
                                    # Debug de endpoints vulneráveis
                                    if result.get('vulnerable'):
                                        self.debug("ENDPOINTS", f"VULNERÁVEL: {result.get('clean_endpoint', 'N/A')} - {result.get('issues', [])}", "ERROR")
                    else:
                        self.queue_message("WARNING", "Nenhum endpoint válido para testar. Pulando teste de endpoints.")
                    
                    # Testa credenciais (API keys e tokens)
                    self.update_progress(95, "Testando credenciais...")
                    self.queue_message("INFO", "Testando API keys e tokens...")
                    self.debug("CREDENTIALS", f"API Keys encontradas: {len(tester.api_keys)}")
                    self.debug("CREDENTIALS", f"Tokens encontrados: {len(tester.tokens)}")
                    
                    active_credentials = []
                    if tester.api_keys or tester.tokens:
                        self.debug("CREDENTIALS", "Iniciando teste de credenciais...")
                        active_credentials = tester.test_credentials()
                        self.debug("CREDENTIALS", f"Credenciais ativas: {len(active_credentials)}")
                        self.queue_message("INFO", f"Credenciais ativas encontradas: {len(active_credentials)}")
                        
                        # Debug detalhado das credenciais ativas
                        for cred in active_credentials:
                            self.debug("CREDENTIALS", f"CRÍTICO: Credencial ativa encontrada!", "ERROR")
                            self.debug("CREDENTIALS", f"  Tipo: {'API_KEY' if cred.get('api_key') else 'TOKEN'}")
                            self.debug("CREDENTIALS", f"  Endpoint: {cred.get('endpoint', 'N/A')}")
                            self.debug("CREDENTIALS", f"  Status: {cred.get('status', 'N/A')}")
                    else:
                        self.debug("CREDENTIALS", "Nenhuma credencial encontrada para testar", "WARNING")
                    
                    results['endpoints'] = {
                        'status': 'completed',
                        'total_tested': tested,
                        'total_endpoints': len(valid_endpoints),
                        'vulnerable_count': len(vulnerable),
                        'vulnerable_endpoints': [
                            {
                                'endpoint': r.get('clean_endpoint', r.get('endpoint', '')),
                                'status': r.get('status'),
                                'response_size': r.get('response_size', 0),
                                'issues': r.get('issues', [])
                            }
                            for r in vulnerable[:50]  # Mostra até 50
                        ],
                        'active_credentials_count': len(active_credentials),
                        'active_credentials': [
                            {
                                'type': 'API_KEY' if cred.get('api_key') else 'TOKEN',
                                'value': cred.get('api_key') or cred.get('token', '')[:50] + '...',
                                'endpoint': cred.get('endpoint', ''),
                                'status': cred.get('status', '')
                            }
                            for cred in active_credentials[:20]
                        ]
                    }
                    
                    self.queue_message("SUCCESS", f"Teste completo! {tested} endpoints testados, {len(vulnerable)} vulneráveis")
                    self.update_progress(98, "Teste de endpoints completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no teste de endpoints: {str(e)}")
                    import traceback
                    self.queue_message("ERROR", traceback.format_exc())
                    results['endpoints'] = {'status': 'error', 'error': str(e)}
            
            # 5. Directory Brute Force (Dirb)
            if should_run('dirb'):
                self.update_progress(85, "Iniciando Directory Brute Force...")
                self.queue_message("INFO", "Iniciando Directory Brute Force (Dirb)...")
                self.debug("DIRB", f"Iniciando brute force de diretórios em: {url}")
                
                try:
                    # Usa wordlist configurada ou padrão
                    wordlist_source = self.get_wordlist('dirb')
                    if not wordlist_source:
                        wordlist_source = 'https://raw.githubusercontent.com/v0re/dirb/master/wordlists/common.txt'
                    
                    dirb_config = self.scanner_config.get('dirb', {})
                    threads = dirb_config.get('threads', 10)
                    timeout = dirb_config.get('timeout', 5)
                    dirb_scanner = DirbScanner(url, wordlist_source, threads=threads, timeout=timeout)
                    self.debug("DIRB", f"Configuração: threads={threads}, timeout={timeout}")
                    
                    self.debug("DIRB", "Carregando wordlist...")
                    if dirb_scanner.load_wordlist():
                        self.queue_message("INFO", f"Wordlist carregada: {len(dirb_scanner.wordlist)} palavras")
                        self.debug("DIRB", f"Wordlist: {len(dirb_scanner.wordlist)} palavras")
                        
                        # Executa scan em thread separada para não bloquear
                        self.debug("DIRB", "Iniciando scan de diretórios...")
                        dirb_scanner.scan()
                        
                        results['dirb'] = {
                            'status': 'completed',
                            'routes_found': len(dirb_scanner.results),
                            'wordlist_size': len(dirb_scanner.wordlist),
                            'routes': [
                                {
                                    'route': r[0],
                                    'status': r[1],
                                    'size': r[2],
                                    'info': r[3]
                                }
                                for r in dirb_scanner.results[:50]
                            ]
                        }
                        
                        self.queue_message("SUCCESS", f"Dirb completo! {len(dirb_scanner.results)} rotas encontradas")
                        self.debug("DIRB", f"Scan completo: {len(dirb_scanner.results)} rotas encontradas")
                    else:
                        self.queue_message("ERROR", "Erro ao carregar wordlist do Dirb")
                        results['dirb'] = {'status': 'error', 'error': 'Failed to load wordlist'}
                    
                    self.update_progress(95, "Directory Brute Force completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Dirb: {str(e)}")
                    self.debug("DIRB", f"ERRO: {str(e)}", "ERROR")
                    import traceback
                    self.debug("DIRB", traceback.format_exc(), "ERROR")
                    results['dirb'] = {'status': 'error', 'error': str(e)}
            
            # 10. Port Scanner
            if should_run('port'):
                self.update_progress(86, "Escaneando portas...")
                self.queue_message("INFO", "Iniciando scan de portas...")
                
                try:
                    # Extrai hostname/IP da URL
                    parsed = urlparse(url)
                    target_host = parsed.netloc.split(':')[0]
                    
                    self.debug("PORT_SCAN", f"Escaneando portas de: {target_host}")
                    
                    # Configurações do port scanner
                    port_config = self.scanner_config.get('port_scan', {})
                    threads = port_config.get('threads', 50)
                    timeout = port_config.get('timeout', 1.0)
                    ports = port_config.get('ports', None)  # None = portas comuns
                    
                    self.debug("PORT_SCAN", f"Configuração: threads={threads}, timeout={timeout}s")
                    
                    scanner = PortScanner(target_host, ports=ports, threads=threads, timeout=timeout)
                    scan_results = scanner.scan()
                    
                    results['port_scan'] = {
                        'status': 'completed',
                        'target': scan_results.get('target', target_host),
                        'target_ip': scan_results.get('target_ip', ''),
                        'open_ports': scan_results.get('open_ports', []),
                        'total_scanned': scan_results.get('total_scanned', 0),
                        'scan_time': scan_results.get('scan_time', 0)
                    }
                    
                    open_count = len(scan_results.get('open_ports', []))
                    self.queue_message("SUCCESS", f"Port Scan: {open_count} portas abertas encontradas")
                    self.debug("PORT_SCAN", f"Portas abertas: {open_count}")
                    
                    if open_count > 0:
                        for port_info in scan_results.get('open_ports', [])[:10]:
                            self.debug("PORT_SCAN", f"  Porta {port_info['port']} aberta - {port_info['service']}")
                    
                    self.update_progress(88, "Port Scan completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Port Scan: {str(e)}")
                    self.debug("PORT_SCAN", f"ERRO: {str(e)}", "ERROR")
                    results['port_scan'] = {'status': 'error', 'error': str(e)}
            
            # 11. API Discovery - Descobrir APIs e scripts de comunicação
            if should_run('api_discovery') and results.get('scraper'):
                self.update_progress(89, "Descobrindo APIs...")
                self.queue_message("INFO", "Analisando scripts e descobrindo APIs...")
                self.debug("API_DISCOVERY", "Iniciando descoberta de APIs...")
                
                try:
                    output_dir = results['scraper']['output_dir']
                    scripts_path = os.path.join(output_dir, 'scripts.json')
                    
                    scripts = []
                    if os.path.exists(scripts_path):
                        import json
                        with open(scripts_path, 'r', encoding='utf-8') as f:
                            scripts_data = json.load(f)
                            
                            # Prepara scripts para análise
                            for script in scripts_data:
                                script_info = {
                                    'url': script.get('url', ''),
                                    'src': script.get('src', ''),
                                    'inline': script.get('inline', '')
                                }
                                scripts.append(script_info)
                    
                    self.debug("API_DISCOVERY", f"Scripts encontrados: {len(scripts)}")
                    
                    # Cria descobridor de APIs
                    discovery = APIDiscovery(url)
                    
                    # Analisa scripts
                    discovery_results = discovery.discover(scripts=scripts)
                    
                    results['api_discovery'] = {
                        'status': 'completed',
                        'total_apis': discovery_results.get('total', 0),
                        'apis': discovery_results.get('apis', []),
                        'websockets': discovery_results.get('websockets', []),
                        'graphql': discovery_results.get('graphql', []),
                        'by_type': discovery_results.get('by_type', {})
                    }
                    
                    total_apis = discovery_results.get('total', 0)
                    self.queue_message("SUCCESS", f"API Discovery: {total_apis} APIs descobertas")
                    self.debug("API_DISCOVERY", f"APIs descobertas: {total_apis}")
                    
                    if discovery_results.get('websockets'):
                        ws_count = len(discovery_results['websockets'])
                        self.debug("API_DISCOVERY", f"WebSockets encontrados: {ws_count}")
                    
                    if discovery_results.get('graphql'):
                        gql_count = len(discovery_results['graphql'])
                        self.debug("API_DISCOVERY", f"GraphQL endpoints encontrados: {gql_count}")
                    
                    # Mostra alguns exemplos
                    if discovery_results.get('apis'):
                        examples = discovery_results['apis'][:5]
                        for api in examples:
                            self.debug("API_DISCOVERY", f"  {api.get('method', 'GET')} {api.get('url', '')[:80]}")
                    
                    self.update_progress(91, "API Discovery completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no API Discovery: {str(e)}")
                    self.debug("API_DISCOVERY", f"ERRO: {str(e)}", "ERROR")
                    import traceback
                    self.debug("API_DISCOVERY", traceback.format_exc(), "ERROR")
                    results['api_discovery'] = {'status': 'error', 'error': str(e)}
            
            # 12. API Fuzzing
            if should_run('api_fuzzing'):
                self.update_progress(92, "Executando API Fuzzing...")
                self.queue_message("INFO", "Iniciando API Fuzzing...")
                self.debug("API_FUZZING", f"Iniciando API Fuzzing em: {url}")
                
                try:
                    fuzzer = APIFuzzer(url, threads=10, timeout=5)
                    vulnerabilities = fuzzer.fuzz()
                    
                    results['api_fuzzing'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'type': v.get('type', ''),
                                'severity': v.get('severity', ''),
                                'param': v.get('param', ''),
                                'payload': v.get('payload', ''),
                                'evidence': v.get('evidence', '')
                            }
                            for v in vulnerabilities[:30]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"API Fuzzing: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("API_FUZZING", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "API Fuzzing: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(93, "API Fuzzing completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no API Fuzzing: {str(e)}")
                    self.debug("API_FUZZING", f"ERRO: {str(e)}", "ERROR")
                    results['api_fuzzing'] = {'status': 'error', 'error': str(e)}
            
            # 13. Path Traversal Scanner
            if should_run('path_traversal'):
                self.update_progress(93, "Testando Path Traversal...")
                self.queue_message("INFO", "Iniciando teste de Path Traversal...")
                self.debug("PATH_TRAVERSAL", f"Iniciando Path Traversal scan em: {url}")
                
                try:
                    scanner = PathTraversalScanner(url, threads=10, timeout=5)
                    vulnerabilities = scanner.scan()
                    
                    results['path_traversal'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'url': v.get('url', ''),
                                'param': v.get('param', ''),
                                'payload': v.get('payload', ''),
                                'status': v.get('status', ''),
                                'evidence': v.get('evidence', '')
                            }
                            for v in vulnerabilities[:30]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"Path Traversal: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("PATH_TRAVERSAL", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "Path Traversal: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(94, "Path Traversal completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Path Traversal: {str(e)}")
                    self.debug("PATH_TRAVERSAL", f"ERRO: {str(e)}", "ERROR")
                    results['path_traversal'] = {'status': 'error', 'error': str(e)}
            
            # 14. Command Injection Scanner
            if should_run('command_injection'):
                self.update_progress(94, "Testando Command Injection...")
                self.queue_message("INFO", "Iniciando teste de Command Injection...")
                self.debug("COMMAND_INJECTION", f"Iniciando Command Injection scan em: {url}")
                
                try:
                    scanner = CommandInjectionScanner(url, threads=10, timeout=10)
                    vulnerabilities = scanner.scan()
                    
                    results['command_injection'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'type': v.get('type', ''),
                                'severity': v.get('severity', ''),
                                'param': v.get('param', ''),
                                'payload': v.get('payload', ''),
                                'evidence': v.get('evidence', '')
                            }
                            for v in vulnerabilities[:30]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"Command Injection: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("COMMAND_INJECTION", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "Command Injection: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(95, "Command Injection completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Command Injection: {str(e)}")
                    self.debug("COMMAND_INJECTION", f"ERRO: {str(e)}", "ERROR")
                    results['command_injection'] = {'status': 'error', 'error': str(e)}
            
            # 15. SSRF Scanner
            if should_run('ssrf'):
                self.update_progress(95, "Testando SSRF...")
                self.queue_message("INFO", "Iniciando teste de SSRF...")
                self.debug("SSRF", f"Iniciando SSRF scan em: {url}")
                
                try:
                    scanner = SSRFScanner(url, threads=10, timeout=5)
                    vulnerabilities = scanner.scan()
                    
                    results['ssrf'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'type': v.get('type', ''),
                                'severity': v.get('severity', ''),
                                'param': v.get('param', ''),
                                'payload': v.get('payload', ''),
                                'evidence': v.get('evidence', '')
                            }
                            for v in vulnerabilities[:30]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"SSRF: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("SSRF", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "SSRF: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(96, "SSRF completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no SSRF: {str(e)}")
                    self.debug("SSRF", f"ERRO: {str(e)}", "ERROR")
                    results['ssrf'] = {'status': 'error', 'error': str(e)}
            
            # 16. IDOR Scanner
            if should_run('idor'):
                self.update_progress(96, "Testando IDOR...")
                self.queue_message("INFO", "Iniciando teste de IDOR...")
                self.debug("IDOR", f"Iniciando IDOR scan em: {url}")
                
                try:
                    scanner = IDORScanner(url, threads=10, timeout=5)
                    vulnerabilities = scanner.scan()
                    
                    results['idor'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'type': v.get('type', ''),
                                'severity': v.get('severity', ''),
                                'url': v.get('url', ''),
                                'test_id': v.get('test_id', ''),
                                'indicators': v.get('indicators', [])
                            }
                            for v in vulnerabilities[:30]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"IDOR: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("IDOR", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "IDOR: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(97, "IDOR completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no IDOR: {str(e)}")
                    self.debug("IDOR", f"ERRO: {str(e)}", "ERROR")
                    results['idor'] = {'status': 'error', 'error': str(e)}
            
            # 17. Broken Authentication Scanner
            if should_run('broken_auth'):
                self.update_progress(97, "Testando Broken Authentication...")
                self.queue_message("INFO", "Iniciando teste de Broken Authentication...")
                self.debug("BROKEN_AUTH", f"Iniciando Broken Authentication scan em: {url}")
                
                try:
                    # Tenta descobrir endpoints de login/registro
                    login_endpoints = ['/login', '/signin', '/auth/login', '/api/login']
                    register_endpoints = ['/register', '/signup', '/auth/register', '/api/register']
                    
                    scanner = BrokenAuthScanner(url, threads=5, timeout=5)
                    vulnerabilities = scanner.scan(
                        login_endpoint=login_endpoints[0] if login_endpoints else None,
                        register_endpoint=register_endpoints[0] if register_endpoints else None
                    )
                    
                    results['broken_auth'] = {
                        'status': 'completed',
                        'vulnerabilities_count': len(vulnerabilities),
                        'vulnerabilities': [
                            {
                                'type': v.get('type', ''),
                                'severity': v.get('severity', ''),
                                'username': v.get('username', ''),
                                'password': v.get('password', ''),
                                'evidence': v.get('evidence', '')
                            }
                            for v in vulnerabilities[:20]
                        ]
                    }
                    
                    if vulnerabilities:
                        self.queue_message("SUCCESS", f"Broken Authentication: {len(vulnerabilities)} vulnerabilidades encontradas")
                        self.debug("BROKEN_AUTH", f"Vulnerabilidades encontradas: {len(vulnerabilities)}")
                    else:
                        self.queue_message("INFO", "Broken Authentication: Nenhuma vulnerabilidade encontrada")
                    
                    self.update_progress(98, "Broken Authentication completo")
                    
                except Exception as e:
                    self.queue_message("ERROR", f"Erro no Broken Authentication: {str(e)}")
                    self.debug("BROKEN_AUTH", f"ERRO: {str(e)}", "ERROR")
                    results['broken_auth'] = {'status': 'error', 'error': str(e)}
            
            # 18. Screenshots de páginas vulneráveis
            if scan_type == 'full' or (isinstance(scan_type, list) and selected_scans and len(selected_scans) > 5):
                self.update_progress(98, "Capturando screenshots...")
                self.queue_message("INFO", "Capturando screenshots de páginas vulneráveis...")
                self.debug("SCREENSHOTS", "Iniciando captura de screenshots...")
                
                try:
                    vulnerable_urls = []
                    
                    # URLs com SQL Injection
                    if results.get('sql_injection', {}).get('vulnerable_params'):
                        for param in results['sql_injection']['vulnerable_params'][:3]:
                            if 'url' in param:
                                vulnerable_urls.append(param['url'])
                    
                    # URLs com XSS
                    if results.get('xss', {}).get('vulnerable_params'):
                        for param in results['xss']['vulnerable_params'][:3]:
                            if 'url' in param:
                                vulnerable_urls.append(param['url'])
                    
                    # Endpoints vulneráveis
                    if results.get('endpoints', {}).get('vulnerable_endpoints'):
                        for ep in results['endpoints']['vulnerable_endpoints'][:3]:
                            if 'endpoint' in ep:
                                vulnerable_urls.append(ep['endpoint'])
                    
                    if vulnerable_urls:
                        try:
                            screenshot_config = self.scanner_config.get('screenshots', {})
                            headless = screenshot_config.get('headless', True)
                            wait_time = screenshot_config.get('wait_time', 2)
                            with ScreenshotCapture(headless=headless, timeout=wait_time*2) as capture:
                                screenshots = capture.capture_multiple(vulnerable_urls[:5], wait_between=wait_time)
                                if screenshots:
                                    results['screenshots'] = {
                                        'count': len(screenshots),
                                        'files': [s['filepath'] for s in screenshots]
                                    }
                                    self.queue_message("SUCCESS", f"Screenshots capturados: {len(screenshots)}")
                                    self.debug("SCREENSHOTS", f"Screenshots salvos: {len(screenshots)}")
                        except Exception as e:
                            self.debug("SCREENSHOTS", f"Erro ao capturar screenshots: {str(e)}", "WARNING")
                            self.queue_message("WARNING", f"Erro ao capturar screenshots: {str(e)}")
                    else:
                        self.debug("SCREENSHOTS", "Nenhuma URL vulnerável para capturar screenshot", "INFO")
                    
                    self.update_progress(99, "Screenshots completo")
                    
                except Exception as e:
                    self.debug("SCREENSHOTS", f"ERRO: {str(e)}", "ERROR")
            
            # 19. Geração de Gráficos
            if scan_type == 'full' or (isinstance(scan_type, list) and selected_scans and len(selected_scans) > 5):
                self.update_progress(99, "Gerando gráficos...")
                self.queue_message("INFO", "Gerando visualizações...")
                self.debug("VISUALIZATIONS", "Gerando gráficos de vulnerabilidades...")
                
                try:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    prefix = f"scan_{timestamp}_"
                    chart_files = self.visualizations.generate_all(results, prefix)
                    
                    if chart_files:
                        results['visualizations'] = {
                            'count': len(chart_files),
                            'files': chart_files
                        }
                        self.queue_message("SUCCESS", f"Gráficos gerados: {len(chart_files)}")
                        self.debug("VISUALIZATIONS", f"Gráficos salvos: {', '.join([os.path.basename(f) for f in chart_files])}")
                    
                    self.update_progress(99, "Visualizações completo")
                    
                except Exception as e:
                    self.debug("VISUALIZATIONS", f"ERRO: {str(e)}", "ERROR")
                    self.queue_message("WARNING", f"Erro ao gerar gráficos: {str(e)}")
            
            # 20. Envio de Notificações (se configurado)
            if scan_type == 'full' or (isinstance(scan_type, list) and selected_scans and len(selected_scans) > 5):
                # Verifica se há vulnerabilidades críticas
                has_critical = (
                    results.get('sql_injection', {}).get('vulnerabilities', 0) > 0 or
                    results.get('xss', {}).get('vulnerabilities', 0) > 0 or
                    results.get('cors', {}).get('vulnerable') or
                    results.get('endpoints', {}).get('active_credentials_count', 0) > 0
                )
                
                if has_critical:
                    try:
                        sent = self.notifications.send_vulnerability_report(results, url)
                        if sent:
                            self.queue_message("INFO", f"Notificações enviadas: {', '.join(sent)}")
                            self.debug("NOTIFICATIONS", f"Notificações enviadas para: {', '.join(sent)}")
                    except Exception as e:
                        self.debug("NOTIFICATIONS", f"Erro ao enviar notificações: {str(e)}", "WARNING")
            
            # Finaliza
            self.results = results
            self.update_progress(100, "Análise completa!")
            self.queue_message("SUCCESS", "✅ Análise completa!")
            self.display_results(results)
            
            # Atualiza gráficos na aba se disponível
            if MATPLOTLIB_AVAILABLE and results.get('visualizations'):
                try:
                    self.root.after(500, self.update_chart_display)  # Atualiza após 500ms
                except:
                    pass
            
        except Exception as e:
            self.queue_message("ERROR", f"Erro geral: {str(e)}")
            messagebox.showerror("Erro", f"Erro durante a análise:\n{str(e)}")
        finally:
            self.start_btn.config(state=tk.NORMAL, text="▶ Iniciar Análise")
            self.status_var.set("Concluído")
    
    def update_progress(self, value, message):
        """Atualiza barra de progresso"""
        self.message_queue.put(('progress', value, message))
    
    def queue_message(self, level, message):
        """Adiciona mensagem à fila"""
        self.message_queue.put(('log', level, message))
    
    def process_queue(self):
        """Processa mensagens da fila"""
        try:
            while True:
                msg_type, *args = self.message_queue.get_nowait()
                
                if msg_type == 'progress':
                    value, message = args
                    self.progress_bar['value'] = value
                    self.progress_var.set(message)
                
                elif msg_type == 'log':
                    level, message = args
                    self.log(message, level)
        
        except queue.Empty:
            pass
        
        self.root.after(100, self.process_queue)
    
    def display_results(self, results, search_term="", filter_type="all"):
        """Exibe resultados na interface"""
        # Limpa textos
        self.summary_text.delete(1.0, tk.END)
        self.vuln_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        
        # Summary
        summary_text = "RESUMO DA ANÁLISE\n"
        summary_text += "=" * 50 + "\n\n"
        
        if search_term:
            summary_text += f"[FILTRO ATIVO] Busca: '{search_term}' | Tipo: {filter_type}\n\n"
        
        if results.get('scraper'):
            scraper = results['scraper']
            if scraper.get('summary'):
                s = scraper['summary']
                summary_text += "WEB SCRAPING:\n"
                summary_text += f"  Páginas visitadas: {s.get('pages_visited', 0)}\n"
                summary_text += f"  Links encontrados: {s.get('links_found', 0)}\n"
                summary_text += f"  Scripts encontrados: {s.get('scripts_found', 0)}\n"
                summary_text += f"  Formulários: {s.get('forms_found', 0)}\n"
                summary_text += f"  Endpoints: {s.get('endpoints_found', 0)}\n"
                summary_text += f"  Secrets encontrados: {s.get('secrets_found', 0)}\n\n"
        
        if results.get('vulnerabilities'):
            vuln = results['vulnerabilities']
            summary_text += "VULNERABILIDADES:\n"
            summary_text += f"  Total: {vuln.get('total', 0)}\n"
            summary_text += f"  Avisos: {vuln.get('warnings_count', 0)}\n\n"
        
        if results.get('endpoints'):
            ep = results['endpoints']
            summary_text += "ENDPOINTS:\n"
            summary_text += f"  Total testados: {ep.get('total_tested', 0)}\n"
            summary_text += f"  Vulneráveis: {ep.get('vulnerable_count', 0)}\n"
            summary_text += f"  Credenciais ativas: {ep.get('active_credentials_count', 0)}\n\n"
        
        if results.get('sql_injection'):
            sql = results['sql_injection']
            if sql.get('status') == 'completed':
                summary_text += "SQL INJECTION:\n"
                summary_text += f"  Vulnerabilidades: {sql.get('vulnerabilities', 0)}\n\n"
        
        if results.get('xss'):
            xss = results['xss']
            if xss.get('status') == 'completed':
                summary_text += "XSS:\n"
                summary_text += f"  Vulnerabilidades: {xss.get('vulnerabilities', 0)}\n\n"
        
        if results.get('security_headers'):
            headers = results['security_headers']
            if headers.get('status') == 'completed':
                summary_text += "SECURITY HEADERS:\n"
                summary_text += f"  Score: {headers.get('score', 0)}%\n"
                summary_text += f"  Headers presentes: {len(headers.get('present_headers', []))}\n"
                summary_text += f"  Headers ausentes: {len(headers.get('missing_headers', []))}\n\n"
        
        if results.get('cors'):
            cors = results['cors']
            if cors.get('status') == 'completed':
                summary_text += "CORS:\n"
                summary_text += f"  Vulnerável: {'Sim' if cors.get('vulnerable') else 'Não'}\n"
                summary_text += f"  Problemas: {len(cors.get('issues', []))}\n\n"
        
        if results.get('server_info'):
            server = results['server_info']
            if server.get('status') == 'completed':
                summary_text += "INFORMAÇÕES DO SERVIDOR:\n"
                summary_text += f"  Domínio: {server.get('domain', 'N/A')}\n"
                summary_text += f"  IPs encontrados: {len(server.get('ip_addresses', []))}\n"
                if server.get('ip_info'):
                    first_ip = server['ip_info'][0]
                    summary_text += f"  Localização: {first_ip.get('city', 'N/A')}, {first_ip.get('country', 'N/A')}\n"
                    summary_text += f"  ISP: {first_ip.get('isp', 'N/A')}\n"
                summary_text += f"  SSL/TLS: {'Sim' if server.get('ssl', {}).get('tls_version') else 'Não'}\n\n"
        
        if results.get('subdomain'):
            subdomain = results['subdomain']
            if subdomain.get('status') == 'completed':
                summary_text += "SUBDOMAIN ENUMERATION:\n"
                summary_text += f"  Domínio: {subdomain.get('domain', 'N/A')}\n"
                summary_text += f"  Subdomínios encontrados: {subdomain.get('found_count', 0)}\n\n"
        
        if results.get('dirb'):
            dirb = results['dirb']
            if dirb.get('status') == 'completed':
                summary_text += "DIRECTORY BRUTE FORCE:\n"
                summary_text += f"  Rotas encontradas: {dirb.get('routes_found', 0)}\n"
                summary_text += f"  Wordlist: {dirb.get('wordlist_size', 0)} palavras\n\n"
        
        if results.get('port_scan'):
            port_scan = results['port_scan']
            if port_scan.get('status') == 'completed':
                summary_text += "PORT SCAN:\n"
                summary_text += f"  Alvo: {port_scan.get('target', 'N/A')} ({port_scan.get('target_ip', 'N/A')})\n"
                summary_text += f"  Portas abertas: {len(port_scan.get('open_ports', []))}\n"
                summary_text += f"  Portas escaneadas: {port_scan.get('total_scanned', 0)}\n"
                summary_text += f"  Tempo: {port_scan.get('scan_time', 0):.2f}s\n\n"
        
        if results.get('api_discovery'):
            api_disc = results['api_discovery']
            if api_disc.get('status') == 'completed':
                summary_text += "API DISCOVERY:\n"
                summary_text += f"  APIs descobertas: {api_disc.get('total_apis', 0)}\n"
                summary_text += f"  WebSockets: {len(api_disc.get('websockets', []))}\n"
                summary_text += f"  GraphQL endpoints: {len(api_disc.get('graphql', []))}\n\n"
        
        if results.get('api_fuzzing'):
            api_fuzz = results['api_fuzzing']
            if api_fuzz.get('status') == 'completed':
                summary_text += "API FUZZING:\n"
                summary_text += f"  Vulnerabilidades: {api_fuzz.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('path_traversal'):
            pt = results['path_traversal']
            if pt.get('status') == 'completed':
                summary_text += "PATH TRAVERSAL:\n"
                summary_text += f"  Vulnerabilidades: {pt.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('command_injection'):
            ci = results['command_injection']
            if ci.get('status') == 'completed':
                summary_text += "COMMAND INJECTION:\n"
                summary_text += f"  Vulnerabilidades: {ci.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('ssrf'):
            ssrf = results['ssrf']
            if ssrf.get('status') == 'completed':
                summary_text += "SSRF:\n"
                summary_text += f"  Vulnerabilidades: {ssrf.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('idor'):
            idor = results['idor']
            if idor.get('status') == 'completed':
                summary_text += "IDOR:\n"
                summary_text += f"  Vulnerabilidades: {idor.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('broken_auth'):
            ba = results['broken_auth']
            if ba.get('status') == 'completed':
                summary_text += "BROKEN AUTHENTICATION:\n"
                summary_text += f"  Vulnerabilidades: {ba.get('vulnerabilities_count', 0)}\n\n"
        
        if results.get('screenshots'):
            screenshots = results['screenshots']
            summary_text += "SCREENSHOTS:\n"
            summary_text += f"  Capturados: {screenshots.get('count', 0)}\n\n"
        
        if results.get('visualizations'):
            viz = results['visualizations']
            summary_text += "VISUALIZAÇÕES:\n"
            summary_text += f"  Gráficos gerados: {viz.get('count', 0)}\n\n"
        
        self.summary_text.insert(1.0, summary_text)
        
        # Vulnerabilities
        vuln_text = "VULNERABILIDADES ENCONTRADAS\n"
        vuln_text += "=" * 50 + "\n\n"
        
        if results.get('vulnerabilities'):
            vuln_data = results['vulnerabilities']
            
            if vuln_data.get('vulnerabilities'):
                for v in vuln_data['vulnerabilities']:
                    severity = v.get('severity', 'UNKNOWN')
                    vuln_text += f"[{severity}] {v.get('category', 'N/A')}\n"
                    vuln_text += f"  {v.get('description', '')}\n\n"
            
            if vuln_data.get('warnings'):
                vuln_text += "\nAVISOS\n"
                vuln_text += "-" * 50 + "\n\n"
                for w in vuln_data['warnings']:
                    vuln_text += f"[AVISO] {w.get('category', 'N/A')}\n"
                    vuln_text += f"  {w.get('description', '')}\n\n"
        
        # SQL Injection
        if results.get('sql_injection') and results['sql_injection'].get('status') == 'completed':
            vuln_text += "\nSQL INJECTION\n"
            vuln_text += "=" * 50 + "\n\n"
            sql = results['sql_injection']
            if sql.get('vulnerable_params'):
                for param in sql['vulnerable_params']:
                    vuln_text += f"[VULNERÁVEL] Parâmetro: {param.get('param', 'N/A')}\n"
                    vuln_text += f"  Tipo: {param.get('type', 'N/A')}\n"
                    vuln_text += f"  Payload: {param.get('payload', 'N/A')}\n\n"
            else:
                vuln_text += "Nenhuma vulnerabilidade de SQL Injection encontrada.\n\n"
        
        # XSS
        if results.get('xss') and results['xss'].get('status') == 'completed':
            vuln_text += "\nXSS (CROSS-SITE SCRIPTING)\n"
            vuln_text += "=" * 50 + "\n\n"
            xss = results['xss']
            if xss.get('vulnerable_params'):
                for param in xss['vulnerable_params']:
                    vuln_text += f"[VULNERÁVEL] Parâmetro: {param.get('parameter', 'N/A')}\n"
                    vuln_text += f"  Tipo: {param.get('type', 'N/A')}\n"
                    vuln_text += f"  Payload: {param.get('payload', 'N/A')}\n"
                    vuln_text += f"  URL: {param.get('url', 'N/A')}\n\n"
            else:
                vuln_text += "Nenhuma vulnerabilidade XSS encontrada.\n\n"
        
        # Security Headers
        if results.get('security_headers') and results['security_headers'].get('status') == 'completed':
            vuln_text += "\nSECURITY HEADERS\n"
            vuln_text += "=" * 50 + "\n\n"
            headers = results['security_headers']
            vuln_text += f"Score de Segurança: {headers.get('score', 0)}%\n\n"
            
            if headers.get('issues'):
                vuln_text += "PROBLEMAS CRÍTICOS:\n"
                for issue in headers['issues']:
                    vuln_text += f"  [{issue.get('severity', 'N/A')}] {issue.get('description', 'N/A')}\n"
                vuln_text += "\n"
            
            if headers.get('missing_headers'):
                vuln_text += "HEADERS AUSENTES:\n"
                for header in headers['missing_headers']:
                    vuln_text += f"  - {header}\n"
                vuln_text += "\n"
        
        # CORS
        if results.get('cors') and results['cors'].get('status') == 'completed':
            vuln_text += "\nCORS (CROSS-ORIGIN RESOURCE SHARING)\n"
            vuln_text += "=" * 50 + "\n\n"
            cors = results['cors']
            if cors.get('vulnerable'):
                vuln_text += "[VULNERÁVEL] Problemas de configuração CORS encontrados:\n\n"
                for issue in cors.get('issues', []):
                    vuln_text += f"  [{issue.get('severity', 'N/A')}] {issue.get('issue', 'N/A')}\n"
                    vuln_text += f"    {issue.get('description', 'N/A')}\n\n"
            else:
                vuln_text += "CORS configurado corretamente.\n\n"
        
        # Server Information
        if results.get('server_info') and results['server_info'].get('status') == 'completed':
            vuln_text += "\nINFORMAÇÕES DO SERVIDOR\n"
            vuln_text += "=" * 50 + "\n\n"
            server = results['server_info']
            
            # IPs e Localização
            if server.get('ip_info'):
                for ip_info in server['ip_info']:
                    vuln_text += f"IP: {ip_info.get('ip', 'N/A')}\n"
                    vuln_text += f"  País: {ip_info.get('country', 'N/A')} ({ip_info.get('country_code', 'N/A')})\n"
                    vuln_text += f"  Região: {ip_info.get('region', 'N/A')}\n"
                    vuln_text += f"  Cidade: {ip_info.get('city', 'N/A')}\n"
                    vuln_text += f"  Coordenadas: {ip_info.get('latitude', 0)}, {ip_info.get('longitude', 0)}\n"
                    vuln_text += f"  ISP: {ip_info.get('isp', 'N/A')}\n"
                    vuln_text += f"  Organização: {ip_info.get('organization', 'N/A')}\n"
                    vuln_text += f"  ASN: {ip_info.get('asn', 'N/A')}\n\n"
            
            # DNS
            dns = server.get('dns', {})
            if dns.get('a_records'):
                vuln_text += f"DNS A Records: {', '.join(dns['a_records'])}\n"
            if dns.get('ns_records'):
                vuln_text += f"DNS NS Records: {', '.join(dns['ns_records'])}\n"
            vuln_text += "\n"
            
            # SSL
            ssl_info = server.get('ssl', {})
            if ssl_info.get('tls_version'):
                vuln_text += f"SSL/TLS Versão: {ssl_info.get('tls_version', 'N/A')}\n"
                vuln_text += f"Certificado válido até: {ssl_info.get('not_after', 'N/A')}\n"
                if 'days_until_expiry' in ssl_info:
                    vuln_text += f"Dias até expiração: {ssl_info['days_until_expiry']}\n"
                vuln_text += "\n"
            
            # Server Headers
            headers = server.get('server_headers', {})
            if headers.get('server'):
                vuln_text += f"Servidor Web: {headers.get('server', 'N/A')}\n"
            if headers.get('powered_by'):
                vuln_text += f"Powered By: {headers.get('powered_by', 'N/A')}\n"
            vuln_text += "\n"
        
        # Subdomain Enumeration
        if results.get('subdomain') and results['subdomain'].get('status') == 'completed':
            vuln_text += "\nSUBDOMAIN ENUMERATION\n"
            vuln_text += "=" * 50 + "\n\n"
            subdomain = results['subdomain']
            vuln_text += f"Domínio: {subdomain.get('domain', 'N/A')}\n"
            vuln_text += f"Subdomínios encontrados: {subdomain.get('found_count', 0)}\n\n"
            
            if subdomain.get('subdomains'):
                for sub in subdomain['subdomains'][:20]:
                    vuln_text += f"{sub.get('subdomain', 'N/A')}\n"
                    vuln_text += f"  IPs: {', '.join(sub.get('ips', []))}\n"
                    vuln_text += f"  Método: {sub.get('method', 'N/A')}\n\n"
        
        # Endpoints Vulneráveis
        if results.get('endpoints') and results['endpoints'].get('vulnerable_endpoints'):
            vuln_text += "\nENDPOINTS VULNERÁVEIS\n"
            vuln_text += "=" * 50 + "\n\n"
            for ep in results['endpoints']['vulnerable_endpoints']:
                vuln_text += f"Endpoint: {ep.get('endpoint', 'N/A')}\n"
                vuln_text += f"  Status: {ep.get('status', 'N/A')}\n"
                vuln_text += f"  Tamanho: {ep.get('response_size', 0)} bytes\n"
                if ep.get('issues'):
                    vuln_text += f"  Issues: {', '.join(ep['issues'])}\n"
                vuln_text += "\n"
        
        # Credenciais Ativas
        if results.get('endpoints') and results['endpoints'].get('active_credentials'):
            vuln_text += "\nCREDENCIAIS ATIVAS (CRÍTICO)\n"
            vuln_text += "=" * 50 + "\n\n"
            for cred in results['endpoints']['active_credentials']:
                vuln_text += f"[CRÍTICO] {cred.get('type', 'N/A')}\n"
                vuln_text += f"  Valor: {cred.get('value', 'N/A')}\n"
                vuln_text += f"  Endpoint: {cred.get('endpoint', 'N/A')}\n"
                vuln_text += f"  Status: {cred.get('status', 'N/A')}\n\n"
        
        # Port Scan
        if results.get('port_scan') and results['port_scan'].get('status') == 'completed':
            vuln_text += "\nPORT SCAN\n"
            vuln_text += "=" * 50 + "\n\n"
            port_scan = results['port_scan']
            vuln_text += f"Alvo: {port_scan.get('target', 'N/A')} ({port_scan.get('target_ip', 'N/A')})\n"
            vuln_text += f"Portas escaneadas: {port_scan.get('total_scanned', 0)}\n"
            vuln_text += f"Tempo de scan: {port_scan.get('scan_time', 0):.2f}s\n\n"
            
            if port_scan.get('open_ports'):
                vuln_text += "PORTAS ABERTAS:\n"
                for port_info in port_scan['open_ports']:
                    vuln_text += f"  Porta {port_info.get('port', 'N/A'):5d} - {port_info.get('service', 'Unknown')}\n"
                vuln_text += "\n"
            else:
                vuln_text += "Nenhuma porta aberta encontrada.\n\n"
        
        # API Discovery
        if results.get('api_discovery') and results['api_discovery'].get('status') == 'completed':
            vuln_text += "\nAPI DISCOVERY\n"
            vuln_text += "=" * 50 + "\n\n"
            api_disc = results['api_discovery']
            vuln_text += f"Total de APIs descobertas: {api_disc.get('total_apis', 0)}\n\n"
            
            # Agrupa por tipo
            by_type = api_disc.get('by_type', {})
            for api_type, apis in by_type.items():
                vuln_text += f"{api_type.upper()} APIs ({len(apis)}):\n"
                for api in apis[:10]:  # Limita a 10 por tipo
                    vuln_text += f"  {api.get('method', 'GET')} {api.get('url', 'N/A')}\n"
                    if api.get('source'):
                        vuln_text += f"    Fonte: {api.get('source', 'N/A')}\n"
                vuln_text += "\n"
            
            # WebSockets
            if api_disc.get('websockets'):
                vuln_text += f"WEBSOCKETS ({len(api_disc['websockets'])}):\n"
                for ws in api_disc['websockets'][:10]:
                    vuln_text += f"  {ws.get('url', 'N/A')}\n"
                    if ws.get('source'):
                        vuln_text += f"    Fonte: {ws.get('source', 'N/A')}\n"
                vuln_text += "\n"
            
            # GraphQL
            if api_disc.get('graphql'):
                vuln_text += f"GRAPHQL ENDPOINTS ({len(api_disc['graphql'])}):\n"
                for gql in api_disc['graphql'][:10]:
                    vuln_text += f"  {gql.get('url', 'N/A')}\n"
                    if gql.get('source'):
                        vuln_text += f"    Fonte: {gql.get('source', 'N/A')}\n"
                vuln_text += "\n"
        
        # API Fuzzing
        if results.get('api_fuzzing') and results['api_fuzzing'].get('status') == 'completed':
            vuln_text += "\nAPI FUZZING\n"
            vuln_text += "=" * 50 + "\n\n"
            api_fuzz = results['api_fuzzing']
            vuln_text += f"Vulnerabilidades encontradas: {api_fuzz.get('vulnerabilities_count', 0)}\n\n"
            
            if api_fuzz.get('vulnerabilities'):
                for vuln in api_fuzz['vulnerabilities'][:20]:
                    vuln_text += f"[{vuln.get('severity', 'N/A')}] {vuln.get('type', 'N/A')}\n"
                    vuln_text += f"  Parâmetro: {vuln.get('param', 'N/A')}\n"
                    vuln_text += f"  Payload: {vuln.get('payload', 'N/A')}\n"
                    vuln_text += f"  Evidence: {vuln.get('evidence', 'N/A')}\n\n"
        
        # Path Traversal
        if results.get('path_traversal') and results['path_traversal'].get('status') == 'completed':
            vuln_text += "\nPATH TRAVERSAL\n"
            vuln_text += "=" * 50 + "\n\n"
            pt = results['path_traversal']
            vuln_text += f"Vulnerabilidades encontradas: {pt.get('vulnerabilities_count', 0)}\n\n"
            
            if pt.get('vulnerabilities'):
                for vuln in pt['vulnerabilities'][:20]:
                    vuln_text += f"[HIGH] Path Traversal\n"
                    vuln_text += f"  URL: {vuln.get('url', 'N/A')}\n"
                    vuln_text += f"  Parâmetro: {vuln.get('param', 'N/A')}\n"
                    vuln_text += f"  Payload: {vuln.get('payload', 'N/A')}\n"
                    vuln_text += f"  Evidence: {vuln.get('evidence', 'N/A')[:200]}\n\n"
        
        # Command Injection
        if results.get('command_injection') and results['command_injection'].get('status') == 'completed':
            vuln_text += "\nCOMMAND INJECTION (RCE)\n"
            vuln_text += "=" * 50 + "\n\n"
            ci = results['command_injection']
            vuln_text += f"Vulnerabilidades encontradas: {ci.get('vulnerabilities_count', 0)}\n\n"
            
            if ci.get('vulnerabilities'):
                for vuln in ci['vulnerabilities'][:20]:
                    vuln_text += f"[{vuln.get('severity', 'N/A')}] {vuln.get('type', 'N/A')}\n"
                    vuln_text += f"  Parâmetro: {vuln.get('param', 'N/A')}\n"
                    vuln_text += f"  Payload: {vuln.get('payload', 'N/A')}\n"
                    vuln_text += f"  Evidence: {vuln.get('evidence', 'N/A')}\n\n"
        
        # SSRF
        if results.get('ssrf') and results['ssrf'].get('status') == 'completed':
            vuln_text += "\nSSRF (SERVER-SIDE REQUEST FORGERY)\n"
            vuln_text += "=" * 50 + "\n\n"
            ssrf = results['ssrf']
            vuln_text += f"Vulnerabilidades encontradas: {ssrf.get('vulnerabilities_count', 0)}\n\n"
            
            if ssrf.get('vulnerabilities'):
                for vuln in ssrf['vulnerabilities'][:20]:
                    vuln_text += f"[{vuln.get('severity', 'N/A')}] {vuln.get('type', 'N/A')}\n"
                    vuln_text += f"  Parâmetro: {vuln.get('param', 'N/A')}\n"
                    vuln_text += f"  Payload: {vuln.get('payload', 'N/A')}\n"
                    vuln_text += f"  Evidence: {vuln.get('evidence', 'N/A')}\n\n"
        
        # IDOR
        if results.get('idor') and results['idor'].get('status') == 'completed':
            vuln_text += "\nIDOR (INSECURE DIRECT OBJECT REFERENCE)\n"
            vuln_text += "=" * 50 + "\n\n"
            idor = results['idor']
            vuln_text += f"Vulnerabilidades encontradas: {idor.get('vulnerabilities_count', 0)}\n\n"
            
            if idor.get('vulnerabilities'):
                for vuln in idor['vulnerabilities'][:20]:
                    vuln_text += f"[{vuln.get('severity', 'N/A')}] {vuln.get('type', 'N/A')}\n"
                    vuln_text += f"  URL: {vuln.get('url', 'N/A')}\n"
                    vuln_text += f"  Test ID: {vuln.get('test_id', 'N/A')}\n"
                    if vuln.get('indicators'):
                        vuln_text += f"  Indicadores: {', '.join(vuln['indicators'])}\n"
                    vuln_text += "\n"
        
        # Broken Authentication
        if results.get('broken_auth') and results['broken_auth'].get('status') == 'completed':
            vuln_text += "\nBROKEN AUTHENTICATION\n"
            vuln_text += "=" * 50 + "\n\n"
            ba = results['broken_auth']
            vuln_text += f"Vulnerabilidades encontradas: {ba.get('vulnerabilities_count', 0)}\n\n"
            
            if ba.get('vulnerabilities'):
                for vuln in ba['vulnerabilities'][:20]:
                    vuln_text += f"[{vuln.get('severity', 'N/A')}] {vuln.get('type', 'N/A')}\n"
                    if vuln.get('username'):
                        vuln_text += f"  Username: {vuln.get('username', 'N/A')}\n"
                    if vuln.get('password'):
                        vuln_text += f"  Password: {vuln.get('password', 'N/A')}\n"
                    vuln_text += f"  Evidence: {vuln.get('evidence', 'N/A')}\n\n"
        
        self.vuln_text.insert(1.0, vuln_text)
        
        # Details (JSON)
        self.details_text.insert(1.0, json.dumps(results, indent=2, ensure_ascii=False))
    
    def save_results(self):
        """Salva resultados em arquivo"""
        if not self.results:
            messagebox.showwarning("Aviso", "Nenhum resultado para salvar!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.results, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Sucesso", f"Resultados salvos em:\n{filename}")
                self.log(f"Resultados salvos em: {filename}", "SUCCESS")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar:\n{str(e)}")
    
    def clear_results(self):
        """Limpa resultados"""
        self.summary_text.delete(1.0, tk.END)
        self.vuln_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        self.log_text.delete(1.0, tk.END)
        self.debug_text.delete(1.0, tk.END)
        
        # Limpa gráficos
        for widget in self.chart_container.winfo_children():
            widget.destroy()
        self.chart_placeholder = tk.Label(self.chart_container, 
                                         text="Execute uma análise completa para gerar gráficos",
                                         font=('Arial', 12))
        self.chart_placeholder.pack(expand=True)
        
        self.results = {}
        self.progress_bar['value'] = 0
        self.progress_var.set("Aguardando...")
        self.status_var.set("Pronto")
    
    def config_notifications(self):
        """Abre janela de configuração de notificações"""
        notif_window = tk.Toplevel(self.root)
        notif_window.title("Configurar Notificações")
        notif_window.geometry("600x700")
        
        # Frame principal com scroll
        canvas = tk.Canvas(notif_window)
        scrollbar = ttk.Scrollbar(notif_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Título
        tk.Label(scrollable_frame, text="Configurar Notificações", font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Slack
        slack_frame = tk.LabelFrame(scrollable_frame, text="Slack Webhook")
        slack_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(slack_frame, text="Webhook URL:").pack(anchor=tk.W, padx=5, pady=5)
        slack_url_entry = tk.Entry(slack_frame, width=60)
        slack_url_entry.pack(fill=tk.X, padx=5, pady=5)
        if self.notifications.config.get('slack', {}).get('webhook_url'):
            slack_url_entry.insert(0, self.notifications.config['slack']['webhook_url'])
        
        def save_slack():
            url = slack_url_entry.get().strip()
            if url:
                self.notifications.configure_slack(url)
                messagebox.showinfo("Sucesso", "Slack configurado!")
            else:
                messagebox.showerror("Erro", "Digite a URL do webhook!")
        
        tk.Button(slack_frame, text="Salvar", command=save_slack).pack(pady=5)
        
        # Discord
        discord_frame = tk.LabelFrame(scrollable_frame, text="Discord Webhook")
        discord_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(discord_frame, text="Webhook URL:").pack(anchor=tk.W, padx=5, pady=5)
        discord_url_entry = tk.Entry(discord_frame, width=60)
        discord_url_entry.pack(fill=tk.X, padx=5, pady=5)
        if self.notifications.config.get('discord', {}).get('webhook_url'):
            discord_url_entry.insert(0, self.notifications.config['discord']['webhook_url'])
        
        def save_discord():
            url = discord_url_entry.get().strip()
            if url:
                self.notifications.configure_discord(url)
                messagebox.showinfo("Sucesso", "Discord configurado!")
            else:
                messagebox.showerror("Erro", "Digite a URL do webhook!")
        
        tk.Button(discord_frame, text="Salvar", command=save_discord).pack(pady=5)
        
        # Webhook Genérico
        webhook_frame = tk.LabelFrame(scrollable_frame, text="Webhook Genérico")
        webhook_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(webhook_frame, text="URL:").pack(anchor=tk.W, padx=5, pady=5)
        webhook_url_entry = tk.Entry(webhook_frame, width=60)
        webhook_url_entry.pack(fill=tk.X, padx=5, pady=5)
        if self.notifications.config.get('webhook', {}).get('url'):
            webhook_url_entry.insert(0, self.notifications.config['webhook']['url'])
        
        def save_webhook():
            url = webhook_url_entry.get().strip()
            if url:
                self.notifications.configure_webhook(url)
                messagebox.showinfo("Sucesso", "Webhook configurado!")
            else:
                messagebox.showerror("Erro", "Digite a URL do webhook!")
        
        tk.Button(webhook_frame, text="Salvar", command=save_webhook).pack(pady=5)
        
        # Email
        email_frame = tk.LabelFrame(scrollable_frame, text="Email (SMTP)")
        email_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(email_frame, text="SMTP Server:").pack(anchor=tk.W, padx=5, pady=2)
        smtp_server_entry = tk.Entry(email_frame, width=40)
        smtp_server_entry.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(email_frame, text="SMTP Port:").pack(anchor=tk.W, padx=5, pady=2)
        smtp_port_entry = tk.Entry(email_frame, width=40)
        smtp_port_entry.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(email_frame, text="Username:").pack(anchor=tk.W, padx=5, pady=2)
        email_user_entry = tk.Entry(email_frame, width=40)
        email_user_entry.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(email_frame, text="Password:").pack(anchor=tk.W, padx=5, pady=2)
        email_pass_entry = tk.Entry(email_frame, width=40, show="*")
        email_pass_entry.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(email_frame, text="From Email:").pack(anchor=tk.W, padx=5, pady=2)
        from_email_entry = tk.Entry(email_frame, width=40)
        from_email_entry.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(email_frame, text="To Email:").pack(anchor=tk.W, padx=5, pady=2)
        to_email_entry = tk.Entry(email_frame, width=40)
        to_email_entry.pack(fill=tk.X, padx=5, pady=2)
        
        def save_email():
            try:
                self.notifications.configure_email(
                    smtp_server_entry.get().strip(),
                    int(smtp_port_entry.get().strip()),
                    email_user_entry.get().strip(),
                    email_pass_entry.get().strip(),
                    from_email_entry.get().strip(),
                    to_email_entry.get().strip()
                )
                messagebox.showinfo("Sucesso", "Email configurado!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao configurar email: {str(e)}")
        
        tk.Button(email_frame, text="Salvar", command=save_email).pack(pady=5)
        
        # Preenche campos se já configurado
        if self.notifications.config.get('email'):
            email_cfg = self.notifications.config['email']
            smtp_server_entry.insert(0, email_cfg.get('smtp_server', ''))
            smtp_port_entry.insert(0, str(email_cfg.get('smtp_port', 587)))
            email_user_entry.insert(0, email_cfg.get('username', ''))
            email_pass_entry.insert(0, email_cfg.get('password', ''))
            from_email_entry.insert(0, email_cfg.get('from_email', ''))
            to_email_entry.insert(0, email_cfg.get('to_email', ''))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botão fechar
        tk.Button(notif_window, text="Fechar", command=notif_window.destroy).pack(pady=10)
    
    def update_chart_display(self):
        """Atualiza a exibição do gráfico na aba"""
        if not MATPLOTLIB_AVAILABLE:
            # Limpa o container
            for widget in self.chart_container.winfo_children():
                widget.destroy()
            error_label = tk.Label(self.chart_container, 
                                  text="Matplotlib não está disponível.\nInstale: pip install matplotlib",
                                  font=('Arial', 12),
                                  fg='red')
            error_label.pack(expand=True)
            return
        
        if not self.results:
            # Limpa o container
            for widget in self.chart_container.winfo_children():
                widget.destroy()
            placeholder = tk.Label(self.chart_container, 
                                   text="Execute uma análise completa para gerar gráficos",
                                   font=('Arial', 12))
            placeholder.pack(expand=True)
            return
        
        # Limpa o container
        for widget in self.chart_container.winfo_children():
            widget.destroy()
        
        chart_type = self.chart_type_var.get()
        
        try:
            # Configura backend do matplotlib para TkAgg ANTES de importar pyplot
            import matplotlib
            matplotlib.use('TkAgg', force=True)
            
            # Reimporta pyplot com o backend correto (força reload)
            if 'matplotlib.pyplot' in sys.modules:
                importlib.reload(sys.modules['matplotlib.pyplot'])
            import matplotlib.pyplot as plt
            from matplotlib.figure import Figure
            
            # Gera o gráfico solicitado
            if chart_type == "vulnerabilities":
                fig = self.visualizations.plot_vulnerabilities_by_type(self.results, return_figure=True)
            elif chart_type == "security_score":
                fig = self.visualizations.plot_security_score(self.results, return_figure=True)
            elif chart_type == "endpoints":
                fig = self.visualizations.plot_endpoints_status(self.results, return_figure=True)
            elif chart_type == "timeline":
                fig = self.visualizations.plot_timeline(self.results, return_figure=True)
            else:
                fig = None
            
            if fig is None:
                placeholder = tk.Label(self.chart_container, 
                                       text="Nenhum dado disponível para este gráfico",
                                       font=('Arial', 12))
                placeholder.pack(expand=True)
            else:
                # Cria canvas para exibir o gráfico
                canvas = FigureCanvasTkAgg(fig, self.chart_container)
                canvas.draw()
                
                # Adiciona toolbar de navegação
                toolbar = NavigationToolbar2Tk(canvas, self.chart_container)
                toolbar.update()
                
                # Pack na ordem correta
                canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
                
        except Exception as e:
            # Limpa o container em caso de erro
            for widget in self.chart_container.winfo_children():
                widget.destroy()
            error_label = tk.Label(self.chart_container, 
                                  text=f"Erro ao gerar gráfico: {str(e)}",
                                  font=('Arial', 10),
                                  fg='red')
            error_label.pack(expand=True)
    
    def view_charts(self):
        """Abre janela para visualizar gráficos gerados"""
        if not self.results or not self.results.get('visualizations'):
            messagebox.showinfo("Info", "Nenhum gráfico disponível. Execute uma análise completa primeiro.")
            return
        
        charts_window = tk.Toplevel(self.root)
        charts_window.title("Gráficos e Visualizações")
        charts_window.geometry("900x700")
        
        # Lista de gráficos
        charts_frame = tk.LabelFrame(charts_window, text="Gráficos Gerados")
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        charts_list = tk.Listbox(charts_frame, height=15)
        charts_list.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        chart_files = self.results.get('visualizations', {}).get('files', [])
        for chart_file in chart_files:
            charts_list.insert(tk.END, os.path.basename(chart_file))
        
        def open_chart():
            selection = charts_list.curselection()
            if selection:
                chart_file = chart_files[selection[0]]
                if os.path.exists(chart_file):
                    os.startfile(chart_file)  # Windows
                else:
                    messagebox.showerror("Erro", "Arquivo não encontrado!")
        
        def open_folder():
            if chart_files:
                folder = os.path.dirname(chart_files[0])
                if os.path.exists(folder):
                    os.startfile(folder)  # Windows
        
        btn_frame = tk.Frame(charts_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Abrir Gráfico", command=open_chart).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Abrir Pasta", command=open_folder).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Fechar", command=charts_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def load_scanner_config(self):
        """Carrega configuração dos scanners"""
        default_config = {
            'scraper': {
                'max_depth': 2,
                'max_pages': 30,
                'threads': 5
            },
            'sql_injection': {
                'threads': 3,
                'timeout': 5
            },
            'xss': {
                'threads': 5,
                'timeout': 5
            },
            'endpoints': {
                'threads': 10,
                'timeout': 8
            },
            'dirb': {
                'threads': 10,
                'timeout': 5
            },
            'subdomain': {
                'threads': 30,
                'timeout': 3
            },
            'screenshots': {
                'headless': True,
                'wait_time': 2
            },
            'port_scan': {
                'threads': 50,
                'timeout': 1.0,
                'ports': None
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge com defaults para garantir que todos os campos existam
                    for key in default_config:
                        if key not in loaded:
                            loaded[key] = default_config[key]
                        else:
                            # Merge campos individuais
                            for subkey in default_config[key]:
                                if subkey not in loaded[key]:
                                    loaded[key][subkey] = default_config[key][subkey]
                    return loaded
            except:
                return default_config
        return default_config
    
    def save_scanner_config(self):
        """Salva configuração dos scanners"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.scanner_config, f, indent=2, ensure_ascii=False)
    
    def config_advanced(self):
        """Abre janela de configurações avançadas"""
        config_window = tk.Toplevel(self.root)
        config_window.title("Configurações Avançadas")
        config_window.geometry("600x800")
        
        # Frame principal com scroll
        canvas = tk.Canvas(config_window)
        scrollbar = ttk.Scrollbar(config_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Título
        tk.Label(scrollable_frame, text="Configurações Avançadas dos Scanners", font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Web Scraper
        scraper_frame = tk.LabelFrame(scrollable_frame, text="Web Scraper")
        scraper_frame.pack(fill=tk.X, padx=10, pady=10)
        
        scraper_cfg = self.scanner_config.get('scraper', {})
        
        tk.Label(scraper_frame, text="Max Depth:").pack(anchor=tk.W, padx=5, pady=2)
        scraper_depth_entry = tk.Entry(scraper_frame, width=20)
        scraper_depth_entry.pack(anchor=tk.W, padx=5, pady=2)
        scraper_depth_entry.insert(0, str(scraper_cfg.get('max_depth', 2)))
        
        tk.Label(scraper_frame, text="Max Pages:").pack(anchor=tk.W, padx=5, pady=2)
        scraper_pages_entry = tk.Entry(scraper_frame, width=20)
        scraper_pages_entry.pack(anchor=tk.W, padx=5, pady=2)
        scraper_pages_entry.insert(0, str(scraper_cfg.get('max_pages', 30)))
        
        tk.Label(scraper_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        scraper_threads_entry = tk.Entry(scraper_frame, width=20)
        scraper_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        scraper_threads_entry.insert(0, str(scraper_cfg.get('threads', 5)))
        
        # SQL Injection
        sql_frame = tk.LabelFrame(scrollable_frame, text="SQL Injection Scanner")
        sql_frame.pack(fill=tk.X, padx=10, pady=10)
        
        sql_cfg = self.scanner_config.get('sql_injection', {})
        
        tk.Label(sql_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        sql_threads_entry = tk.Entry(sql_frame, width=20)
        sql_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        sql_threads_entry.insert(0, str(sql_cfg.get('threads', 3)))
        
        tk.Label(sql_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        sql_timeout_entry = tk.Entry(sql_frame, width=20)
        sql_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        sql_timeout_entry.insert(0, str(sql_cfg.get('timeout', 5)))
        
        # XSS Scanner
        xss_frame = tk.LabelFrame(scrollable_frame, text="XSS Scanner")
        xss_frame.pack(fill=tk.X, padx=10, pady=10)
        
        xss_cfg = self.scanner_config.get('xss', {})
        
        tk.Label(xss_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        xss_threads_entry = tk.Entry(xss_frame, width=20)
        xss_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        xss_threads_entry.insert(0, str(xss_cfg.get('threads', 5)))
        
        tk.Label(xss_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        xss_timeout_entry = tk.Entry(xss_frame, width=20)
        xss_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        xss_timeout_entry.insert(0, str(xss_cfg.get('timeout', 5)))
        
        # Endpoint Tester
        endpoint_frame = tk.LabelFrame(scrollable_frame, text="Endpoint Tester")
        endpoint_frame.pack(fill=tk.X, padx=10, pady=10)
        
        endpoint_cfg = self.scanner_config.get('endpoints', {})
        
        tk.Label(endpoint_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        endpoint_threads_entry = tk.Entry(endpoint_frame, width=20)
        endpoint_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        endpoint_threads_entry.insert(0, str(endpoint_cfg.get('threads', 10)))
        
        tk.Label(endpoint_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        endpoint_timeout_entry = tk.Entry(endpoint_frame, width=20)
        endpoint_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        endpoint_timeout_entry.insert(0, str(endpoint_cfg.get('timeout', 8)))
        
        # Dirb Scanner
        dirb_frame = tk.LabelFrame(scrollable_frame, text="Directory Brute Force (Dirb)")
        dirb_frame.pack(fill=tk.X, padx=10, pady=10)
        
        dirb_cfg = self.scanner_config.get('dirb', {})
        
        tk.Label(dirb_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        dirb_threads_entry = tk.Entry(dirb_frame, width=20)
        dirb_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        dirb_threads_entry.insert(0, str(dirb_cfg.get('threads', 10)))
        
        tk.Label(dirb_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        dirb_timeout_entry = tk.Entry(dirb_frame, width=20)
        dirb_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        dirb_timeout_entry.insert(0, str(dirb_cfg.get('timeout', 5)))
        
        # Subdomain Scanner
        subdomain_frame = tk.LabelFrame(scrollable_frame, text="Subdomain Scanner")
        subdomain_frame.pack(fill=tk.X, padx=10, pady=10)
        
        subdomain_cfg = self.scanner_config.get('subdomain', {})
        
        tk.Label(subdomain_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        subdomain_threads_entry = tk.Entry(subdomain_frame, width=20)
        subdomain_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        subdomain_threads_entry.insert(0, str(subdomain_cfg.get('threads', 30)))
        
        tk.Label(subdomain_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        subdomain_timeout_entry = tk.Entry(subdomain_frame, width=20)
        subdomain_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        subdomain_timeout_entry.insert(0, str(subdomain_cfg.get('timeout', 3)))
        
        # Screenshots
        screenshot_frame = tk.LabelFrame(scrollable_frame, text="Screenshot Capture")
        screenshot_frame.pack(fill=tk.X, padx=10, pady=10)
        
        screenshot_cfg = self.scanner_config.get('screenshots', {})
        
        screenshot_headless_var = tk.BooleanVar(value=screenshot_cfg.get('headless', True))
        tk.Checkbutton(screenshot_frame, text="Headless (sem interface gráfica)", variable=screenshot_headless_var).pack(anchor=tk.W, padx=5, pady=2)
        
        tk.Label(screenshot_frame, text="Wait Time (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        screenshot_wait_entry = tk.Entry(screenshot_frame, width=20)
        screenshot_wait_entry.pack(anchor=tk.W, padx=5, pady=2)
        screenshot_wait_entry.insert(0, str(screenshot_cfg.get('wait_time', 2)))
        
        # Port Scanner
        port_frame = tk.LabelFrame(scrollable_frame, text="Port Scanner")
        port_frame.pack(fill=tk.X, padx=10, pady=10)
        
        port_cfg = self.scanner_config.get('port_scan', {})
        
        tk.Label(port_frame, text="Threads:").pack(anchor=tk.W, padx=5, pady=2)
        port_threads_entry = tk.Entry(port_frame, width=20)
        port_threads_entry.pack(anchor=tk.W, padx=5, pady=2)
        port_threads_entry.insert(0, str(port_cfg.get('threads', 50)))
        
        tk.Label(port_frame, text="Timeout (segundos):").pack(anchor=tk.W, padx=5, pady=2)
        port_timeout_entry = tk.Entry(port_frame, width=20)
        port_timeout_entry.pack(anchor=tk.W, padx=5, pady=2)
        port_timeout_entry.insert(0, str(port_cfg.get('timeout', 1.0)))
        
        tk.Label(port_frame, text="Portas (ex: 1-1000, 80,443, ou deixe vazio para comuns):").pack(anchor=tk.W, padx=5, pady=2)
        port_ports_entry = tk.Entry(port_frame, width=40)
        port_ports_entry.pack(anchor=tk.W, padx=5, pady=2)
        ports_value = port_cfg.get('ports', '')
        if ports_value:
            port_ports_entry.insert(0, str(ports_value))
        
        def save_config():
            try:
                # Valida e salva configurações
                self.scanner_config['scraper'] = {
                    'max_depth': int(scraper_depth_entry.get()),
                    'max_pages': int(scraper_pages_entry.get()),
                    'threads': int(scraper_threads_entry.get())
                }
                
                self.scanner_config['sql_injection'] = {
                    'threads': int(sql_threads_entry.get()),
                    'timeout': int(sql_timeout_entry.get())
                }
                
                self.scanner_config['xss'] = {
                    'threads': int(xss_threads_entry.get()),
                    'timeout': int(xss_timeout_entry.get())
                }
                
                self.scanner_config['endpoints'] = {
                    'threads': int(endpoint_threads_entry.get()),
                    'timeout': int(endpoint_timeout_entry.get())
                }
                
                self.scanner_config['dirb'] = {
                    'threads': int(dirb_threads_entry.get()),
                    'timeout': int(dirb_timeout_entry.get())
                }
                
                self.scanner_config['subdomain'] = {
                    'threads': int(subdomain_threads_entry.get()),
                    'timeout': int(subdomain_timeout_entry.get())
                }
                
                self.scanner_config['screenshots'] = {
                    'headless': screenshot_headless_var.get(),
                    'wait_time': int(screenshot_wait_entry.get())
                }
                
                # Port Scanner
                ports_value = port_ports_entry.get().strip()
                if not ports_value:
                    ports_value = None
                elif ports_value.replace('-', '').replace(',', '').replace(' ', '').isdigit() or '-' in ports_value or ',' in ports_value:
                    # Valida formato (range ou lista)
                    pass
                else:
                    ports_value = None
                
                self.scanner_config['port_scan'] = {
                    'threads': int(port_threads_entry.get()),
                    'timeout': float(port_timeout_entry.get()),
                    'ports': ports_value
                }
                
                self.save_scanner_config()
                messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
                config_window.destroy()
                
            except ValueError as e:
                messagebox.showerror("Erro", f"Valor inválido! Certifique-se de que todos os campos são números.\n{str(e)}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar configurações: {str(e)}")
        
        # Botões
        btn_frame = tk.Frame(scrollable_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(btn_frame, text="Salvar", command=save_config).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancelar", command=config_window.destroy).pack(side=tk.LEFT, padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botão fechar
        tk.Button(config_window, text="Fechar", command=config_window.destroy).pack(pady=10)

def main():
    root = tk.Tk()
    app = CybersecurityHubGUI(root)
    root.mainloop()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔒 CYBERSECURITY HUB - Interface Gráfica")
    print("="*60)
    print("\n⚠️  Use apenas em sistemas autorizados!\n")
    
    main()

