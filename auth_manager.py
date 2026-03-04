#!/usr/bin/env python3
"""
Authentication Manager
Gerencia diferentes tipos de autenticação para os scanners
"""

import base64
import json
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

class AuthManager:
    def __init__(self, config_file='auth_config.json'):
        self.config_file = config_file
        self.auth_config = {}
        self.key = self._get_or_create_key()
        self.cipher = Fernet(self.key)
        self.load_config()
    
    def _get_or_create_key(self):
        """Gera ou recupera chave de criptografia"""
        key_file = '.auth_key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Gera nova chave
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            os.chmod(key_file, 0o600)  # Permissões restritas
            return key
    
    def _encrypt(self, data):
        """Criptografa dados"""
        return self.cipher.encrypt(data.encode()).decode()
    
    def _decrypt(self, encrypted_data):
        """Descriptografa dados"""
        return self.cipher.decrypt(encrypted_data.encode()).decode()
    
    def load_config(self):
        """Carrega configuração de autenticação"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    encrypted_config = json.load(f)
                    # Descriptografa valores sensíveis
                    self.auth_config = {}
                    for key, value in encrypted_config.items():
                        if isinstance(value, dict) and 'encrypted' in value:
                            self.auth_config[key] = self._decrypt(value['encrypted'])
                        else:
                            self.auth_config[key] = value
            except Exception as e:
                print(f"Erro ao carregar configuração: {e}")
                self.auth_config = {}
        else:
            self.auth_config = {}
    
    def save_config(self):
        """Salva configuração de autenticação (criptografada)"""
        encrypted_config = {}
        for key, value in self.auth_config.items():
            # Criptografa apenas valores sensíveis
            if key in ['basic_password', 'bearer_token', 'session_cookie', 'oauth_token']:
                encrypted_config[key] = {'encrypted': self._encrypt(value)}
            else:
                encrypted_config[key] = value
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(encrypted_config, f, indent=2)
        os.chmod(self.config_file, 0o600)  # Permissões restritas
    
    def set_basic_auth(self, username, password):
        """Configura autenticação Basic"""
        self.auth_config['auth_type'] = 'basic'
        self.auth_config['basic_username'] = username
        self.auth_config['basic_password'] = password
        self.save_config()
    
    def set_bearer_token(self, token):
        """Configura Bearer Token"""
        self.auth_config['auth_type'] = 'bearer'
        self.auth_config['bearer_token'] = token
        self.save_config()
    
    def set_session_cookie(self, cookie_name, cookie_value):
        """Configura Session Cookie"""
        self.auth_config['auth_type'] = 'cookie'
        self.auth_config['session_cookie'] = f"{cookie_name}={cookie_value}"
        self.save_config()
    
    def set_custom_headers(self, headers):
        """Configura headers customizados"""
        if 'custom_headers' not in self.auth_config:
            self.auth_config['custom_headers'] = {}
        self.auth_config['custom_headers'].update(headers)
        self.save_config()
    
    def get_auth_headers(self):
        """Retorna headers de autenticação"""
        headers = {}
        
        if self.auth_config.get('auth_type') == 'basic':
            username = self.auth_config.get('basic_username', '')
            password = self.auth_config.get('basic_password', '')
            credentials = f"{username}:{password}"
            encoded = base64.b64encode(credentials.encode()).decode()
            headers['Authorization'] = f'Basic {encoded}'
        
        elif self.auth_config.get('auth_type') == 'bearer':
            token = self.auth_config.get('bearer_token', '')
            headers['Authorization'] = f'Bearer {token}'
        
        elif self.auth_config.get('auth_type') == 'cookie':
            cookie = self.auth_config.get('session_cookie', '')
            headers['Cookie'] = cookie
        
        # Adiciona headers customizados
        if 'custom_headers' in self.auth_config:
            headers.update(self.auth_config['custom_headers'])
        
        return headers
    
    def get_cookies(self):
        """Retorna cookies para requests"""
        cookies = {}
        if self.auth_config.get('auth_type') == 'cookie':
            cookie_str = self.auth_config.get('session_cookie', '')
            for item in cookie_str.split(';'):
                if '=' in item:
                    key, value = item.strip().split('=', 1)
                    cookies[key] = value
        return cookies
    
    def clear_auth(self):
        """Limpa configuração de autenticação"""
        self.auth_config = {}
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
    
    def has_auth(self):
        """Verifica se há autenticação configurada"""
        return bool(self.auth_config.get('auth_type'))

def main():
    """Teste do AuthManager"""
    manager = AuthManager()
    
    print("=== AUTH MANAGER TEST ===\n")
    
    # Testa Basic Auth
    print("1. Configurando Basic Auth...")
    manager.set_basic_auth('admin', 'password123')
    headers = manager.get_auth_headers()
    print(f"   Headers: {headers}")
    
    # Testa Bearer Token
    print("\n2. Configurando Bearer Token...")
    manager.set_bearer_token('eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...')
    headers = manager.get_auth_headers()
    print(f"   Headers: {headers}")
    
    # Testa Cookie
    print("\n3. Configurando Session Cookie...")
    manager.set_session_cookie('sessionid', 'abc123xyz')
    headers = manager.get_auth_headers()
    cookies = manager.get_cookies()
    print(f"   Headers: {headers}")
    print(f"   Cookies: {cookies}")
    
    print("\n✅ Teste completo!")

if __name__ == '__main__':
    main()

