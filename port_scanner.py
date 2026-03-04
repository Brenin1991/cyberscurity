#!/usr/bin/env python3
"""
Port Scanner Module
Escaneia portas abertas em um host
"""

import socket
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from urllib.parse import urlparse

class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'

class PortScanner:
    def __init__(self, target, ports=None, threads=50, timeout=1.0):
        """
        Inicializa o scanner de portas
        
        Args:
            target: IP ou hostname do alvo
            ports: Lista de portas ou range (ex: [80, 443] ou "1-1000")
            threads: Número de threads para escaneamento paralelo
            timeout: Timeout para cada conexão (segundos)
        """
        self.target = target
        self.threads = threads
        self.timeout = timeout
        self.open_ports = []
        self.closed_ports = []
        self.filtered_ports = []
        
        # Parse ports
        if ports is None:
            # Portas comuns por padrão
            self.ports = self.get_common_ports()
        elif isinstance(ports, str):
            # Range de portas (ex: "1-1000")
            if '-' in ports:
                start, end = map(int, ports.split('-'))
                self.ports = list(range(start, end + 1))
            else:
                self.ports = [int(p) for p in ports.split(',')]
        elif isinstance(ports, list):
            self.ports = ports
        else:
            self.ports = self.get_common_ports()
    
    def get_common_ports(self):
        """Retorna lista de portas comuns"""
        return [
            21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
            1723, 3306, 3389, 5900, 8080, 8443, 8888, 9000, 27017, 3306, 5432
        ]
    
    def resolve_hostname(self, hostname):
        """Resolve hostname para IP"""
        try:
            ip = socket.gethostbyname(hostname)
            return ip
        except socket.gaierror:
            return None
    
    def scan_port(self, port):
        """Escaneia uma porta individual"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((self.target, port))
            sock.close()
            
            if result == 0:
                return ('open', port)
            else:
                return ('closed', port)
        except socket.timeout:
            return ('filtered', port)
        except Exception as e:
            return ('error', port)
    
    def get_service_name(self, port):
        """Retorna nome do serviço comum para a porta"""
        services = {
            21: 'FTP',
            22: 'SSH',
            23: 'Telnet',
            25: 'SMTP',
            53: 'DNS',
            80: 'HTTP',
            110: 'POP3',
            111: 'RPC',
            135: 'MSRPC',
            139: 'NetBIOS',
            143: 'IMAP',
            443: 'HTTPS',
            445: 'SMB',
            993: 'IMAPS',
            995: 'POP3S',
            1723: 'PPTP',
            3306: 'MySQL',
            3389: 'RDP',
            5900: 'VNC',
            8080: 'HTTP-Proxy',
            8443: 'HTTPS-Alt',
            8888: 'HTTP-Alt',
            9000: 'SonarQube',
            27017: 'MongoDB',
            5432: 'PostgreSQL'
        }
        return services.get(port, 'Unknown')
    
    def scan(self):
        """Executa o escaneamento de portas"""
        # Resolve hostname se necessário
        if not self.target.replace('.', '').isdigit():
            ip = self.resolve_hostname(self.target)
            if ip:
                self.target_ip = ip
            else:
                print(f"{Colors.RED}[-]{Colors.RESET} Não foi possível resolver o hostname: {self.target}")
                return {
                    'target': self.target,
                    'target_ip': None,
                    'open_ports': [],
                    'closed_ports': [],
                    'filtered_ports': [],
                    'total_scanned': 0
                }
        else:
            self.target_ip = self.target
        
        print(f"{Colors.BLUE}[*]{Colors.RESET} Escaneando {self.target} ({self.target_ip})...")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Portas para escanear: {len(self.ports)}")
        print(f"{Colors.BLUE}[*]{Colors.RESET} Threads: {self.threads}, Timeout: {self.timeout}s")
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = {executor.submit(self.scan_port, port): port for port in self.ports}
            
            for future in as_completed(futures):
                port = futures[future]
                try:
                    status, scanned_port = future.result()
                    if status == 'open':
                        service = self.get_service_name(scanned_port)
                        self.open_ports.append({
                            'port': scanned_port,
                            'service': service,
                            'status': 'open'
                        })
                        print(f"{Colors.GREEN}[+]{Colors.RESET} Porta {scanned_port:5d} aberta - {service}")
                    elif status == 'closed':
                        self.closed_ports.append(scanned_port)
                    elif status == 'filtered':
                        self.filtered_ports.append(scanned_port)
                except Exception as e:
                    pass
        
        elapsed_time = time.time() - start_time
        
        print(f"\n{Colors.CYAN}[*]{Colors.RESET} Escaneamento completo em {elapsed_time:.2f}s")
        print(f"{Colors.GREEN}[+]{Colors.RESET} Portas abertas: {len(self.open_ports)}")
        print(f"{Colors.YELLOW}[*]{Colors.RESET} Portas fechadas: {len(self.closed_ports)}")
        print(f"{Colors.YELLOW}[*]{Colors.RESET} Portas filtradas: {len(self.filtered_ports)}")
        
        return {
            'target': self.target,
            'target_ip': self.target_ip,
            'open_ports': self.open_ports,
            'closed_ports': self.closed_ports,
            'filtered_ports': self.filtered_ports,
            'total_scanned': len(self.ports),
            'scan_time': elapsed_time
        }

def main():
    """Função principal para uso via CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Port Scanner')
    parser.add_argument('target', help='IP ou hostname do alvo')
    parser.add_argument('-p', '--ports', help='Portas para escanear (ex: 80,443 ou 1-1000)', default=None)
    parser.add_argument('-t', '--threads', type=int, default=50, help='Número de threads')
    parser.add_argument('--timeout', type=float, default=1.0, help='Timeout em segundos')
    
    args = parser.parse_args()
    
    scanner = PortScanner(args.target, args.ports, args.threads, args.timeout)
    results = scanner.scan()
    
    print("\n" + "="*60)
    print("RESULTADOS DO ESCANEAMENTO")
    print("="*60)
    print(f"Alvo: {results['target']} ({results['target_ip']})")
    print(f"Portas escaneadas: {results['total_scanned']}")
    print(f"Tempo: {results['scan_time']:.2f}s")
    print(f"\nPortas Abertas ({len(results['open_ports'])}):")
    for port_info in results['open_ports']:
        print(f"  {port_info['port']:5d} - {port_info['service']}")

if __name__ == '__main__':
    main()

