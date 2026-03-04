#!/usr/bin/env python3
"""
Notifications Module
Envia notificações para Slack, Discord, Webhooks e Email
"""

import requests
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, List, Optional

class Notifications:
    def __init__(self):
        self.config = self.load_config()
    
    def load_config(self):
        """Carrega configuração de notificações"""
        config_file = 'notifications_config.json'
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_config(self):
        """Salva configuração"""
        config_file = 'notifications_config.json'
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def configure_slack(self, webhook_url: str):
        """Configura webhook do Slack"""
        self.config['slack'] = {'webhook_url': webhook_url, 'enabled': True}
        self.save_config()
    
    def configure_discord(self, webhook_url: str):
        """Configura webhook do Discord"""
        self.config['discord'] = {'webhook_url': webhook_url, 'enabled': True}
        self.save_config()
    
    def configure_webhook(self, webhook_url: str, headers: Optional[Dict] = None):
        """Configura webhook genérico"""
        self.config['webhook'] = {
            'url': webhook_url,
            'headers': headers or {},
            'enabled': True
        }
        self.save_config()
    
    def configure_email(self, smtp_server: str, smtp_port: int, username: str, password: str, from_email: str, to_email: str):
        """Configura email"""
        self.config['email'] = {
            'smtp_server': smtp_server,
            'smtp_port': smtp_port,
            'username': username,
            'password': password,
            'from_email': from_email,
            'to_email': to_email,
            'enabled': True
        }
        self.save_config()
    
    def send_slack(self, message: str, title: str = "Cybersecurity Hub", color: str = "good"):
        """Envia mensagem para Slack"""
        if not self.config.get('slack', {}).get('enabled'):
            return False
        
        webhook_url = self.config.get('slack', {}).get('webhook_url')
        if not webhook_url:
            return False
        
        payload = {
            "attachments": [{
                "color": color,
                "title": title,
                "text": message,
                "footer": "Cybersecurity Hub",
                "ts": int(datetime.now().timestamp())
            }]
        }
        
        try:
            response = requests.post(webhook_url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao enviar para Slack: {e}")
            return False
    
    def send_discord(self, message: str, title: str = "Cybersecurity Hub", color: int = 0x00ff00):
        """Envia mensagem para Discord"""
        if not self.config.get('discord', {}).get('enabled'):
            return False
        
        webhook_url = self.config.get('discord', {}).get('webhook_url')
        if not webhook_url:
            return False
        
        payload = {
            "embeds": [{
                "title": title,
                "description": message,
                "color": color,
                "timestamp": datetime.now().isoformat()
            }]
        }
        
        try:
            response = requests.post(webhook_url, json=payload, timeout=10)
            return response.status_code in [200, 204]
        except Exception as e:
            print(f"Erro ao enviar para Discord: {e}")
            return False
    
    def send_webhook(self, data: Dict):
        """Envia dados para webhook genérico"""
        if not self.config.get('webhook', {}).get('enabled'):
            return False
        
        url = self.config.get('webhook', {}).get('url')
        headers = self.config.get('webhook', {}).get('headers', {})
        
        if not url:
            return False
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=10)
            return response.status_code in [200, 201, 204]
        except Exception as e:
            print(f"Erro ao enviar webhook: {e}")
            return False
    
    def send_email(self, subject: str, body: str, is_html: bool = False):
        """Envia email"""
        if not self.config.get('email', {}).get('enabled'):
            return False
        
        email_config = self.config.get('email', {})
        
        try:
            msg = MIMEMultipart()
            msg['From'] = email_config.get('from_email')
            msg['To'] = email_config.get('to_email')
            msg['Subject'] = subject
            
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(email_config.get('smtp_server'), email_config.get('smtp_port'))
            server.starttls()
            server.login(email_config.get('username'), email_config.get('password'))
            server.send_message(msg)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Erro ao enviar email: {e}")
            return False
    
    def send_vulnerability_report(self, results: Dict, url: str):
        """Envia relatório de vulnerabilidades"""
        # Formata mensagem
        message_parts = [f"🔒 Relatório de Vulnerabilidades para: {url}\n"]
        message_parts.append(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        if results.get('vulnerabilities'):
            vuln_count = results['vulnerabilities'].get('total', 0)
            message_parts.append(f"⚠️ Vulnerabilidades encontradas: {vuln_count}\n")
        
        if results.get('sql_injection'):
            sql_count = results['sql_injection'].get('vulnerabilities', 0)
            if sql_count > 0:
                message_parts.append(f"🔴 SQL Injection: {sql_count} vulnerabilidades\n")
        
        if results.get('xss'):
            xss_count = results['xss'].get('vulnerabilities', 0)
            if xss_count > 0:
                message_parts.append(f"🔴 XSS: {xss_count} vulnerabilidades\n")
        
        if results.get('cors'):
            if results['cors'].get('vulnerable'):
                message_parts.append(f"⚠️ CORS: Configuração vulnerável\n")
        
        if results.get('security_headers'):
            score = results['security_headers'].get('score', 0)
            message_parts.append(f"📊 Security Headers Score: {score}%\n")
        
        message = "\n".join(message_parts)
        
        # Envia para todos os canais configurados
        results_sent = []
        
        if self.config.get('slack', {}).get('enabled'):
            if self.send_slack(message, "Vulnerabilidade Detectada", "danger"):
                results_sent.append("Slack")
        
        if self.config.get('discord', {}).get('enabled'):
            if self.send_discord(message, "Vulnerabilidade Detectada", 0xff0000):
                results_sent.append("Discord")
        
        if self.config.get('webhook', {}).get('enabled'):
            if self.send_webhook({'type': 'vulnerability_report', 'url': url, 'results': results}):
                results_sent.append("Webhook")
        
        if self.config.get('email', {}).get('enabled'):
            if self.send_email(f"Vulnerabilidade Detectada - {url}", message):
                results_sent.append("Email")
        
        return results_sent

import os

def main():
    """Teste do módulo"""
    notifications = Notifications()
    
    # Exemplo de configuração
    # notifications.configure_slack("https://hooks.slack.com/services/YOUR/WEBHOOK/URL")
    # notifications.configure_discord("https://discord.com/api/webhooks/YOUR/WEBHOOK/URL")
    
    print("Módulo de notificações carregado!")
    print("Use configure_slack(), configure_discord(), etc. para configurar")

if __name__ == '__main__':
    main()

