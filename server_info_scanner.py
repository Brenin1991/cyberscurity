#!/usr/bin/env python3
"""
Server Information Scanner
Coleta informações detalhadas sobre o servidor: IP, localização, DNS, SSL, etc.
"""

import requests
import socket
import ssl
import json
import dns.resolver
from urllib.parse import urlparse
from datetime import datetime
import ipaddress

class ServerInfoScanner:
    def __init__(self, url, timeout=10):
        self.url = url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        self.info = {}
    
    def get_domain(self):
        """Extrai domínio da URL"""
        parsed = urlparse(self.url)
        return parsed.netloc.split(':')[0]
    
    def get_ip_info(self, ip):
        """Obtém informações de IP usando API pública"""
        try:
            # Usa ip-api.com (gratuito, sem chave)
            response = requests.get(f'http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,query', timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return {
                        'ip': data.get('query', ip),
                        'country': data.get('country', 'N/A'),
                        'country_code': data.get('countryCode', 'N/A'),
                        'region': data.get('regionName', 'N/A'),
                        'city': data.get('city', 'N/A'),
                        'zip': data.get('zip', 'N/A'),
                        'latitude': data.get('lat', 0),
                        'longitude': data.get('lon', 0),
                        'timezone': data.get('timezone', 'N/A'),
                        'isp': data.get('isp', 'N/A'),
                        'organization': data.get('org', 'N/A'),
                        'asn': data.get('as', 'N/A')
                    }
        except Exception as e:
            pass
        
        return {'ip': ip, 'error': 'Não foi possível obter informações'}
    
    def resolve_dns(self, domain):
        """Resolve DNS e obtém informações"""
        dns_info = {
            'a_records': [],
            'aaaa_records': [],
            'mx_records': [],
            'ns_records': [],
            'txt_records': [],
            'cname_records': []
        }
        
        try:
            # A Records (IPv4)
            try:
                answers = dns.resolver.resolve(domain, 'A')
                for rdata in answers:
                    dns_info['a_records'].append(str(rdata))
            except:
                pass
            
            # AAAA Records (IPv6)
            try:
                answers = dns.resolver.resolve(domain, 'AAAA')
                for rdata in answers:
                    dns_info['aaaa_records'].append(str(rdata))
            except:
                pass
            
            # MX Records
            try:
                answers = dns.resolver.resolve(domain, 'MX')
                for rdata in answers:
                    dns_info['mx_records'].append({
                        'priority': rdata.preference,
                        'host': str(rdata.exchange)
                    })
            except:
                pass
            
            # NS Records
            try:
                answers = dns.resolver.resolve(domain, 'NS')
                for rdata in answers:
                    dns_info['ns_records'].append(str(rdata))
            except:
                pass
            
            # TXT Records
            try:
                answers = dns.resolver.resolve(domain, 'TXT')
                for rdata in answers:
                    dns_info['txt_records'].append(str(rdata))
            except:
                pass
            
            # CNAME Records
            try:
                answers = dns.resolver.resolve(domain, 'CNAME')
                for rdata in answers:
                    dns_info['cname_records'].append(str(rdata))
            except:
                pass
            
        except Exception as e:
            dns_info['error'] = str(e)
        
        return dns_info
    
    def get_ssl_info(self, domain):
        """Obtém informações do certificado SSL"""
        ssl_info = {}
        
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    
                    ssl_info = {
                        'subject': dict(x[0] for x in cert.get('subject', [])),
                        'issuer': dict(x[0] for x in cert.get('issuer', [])),
                        'version': cert.get('version', 'N/A'),
                        'serial_number': cert.get('serialNumber', 'N/A'),
                        'not_before': cert.get('notBefore', 'N/A'),
                        'not_after': cert.get('notAfter', 'N/A'),
                        'subject_alt_names': []
                    }
                    
                    # Subject Alternative Names
                    for ext in cert.get('subjectAltName', []):
                        ssl_info['subject_alt_names'].append(ext[1])
                    
                    # Verifica expiração
                    from datetime import datetime
                    try:
                        not_after = datetime.strptime(ssl_info['not_after'], '%b %d %H:%M:%S %Y %Z')
                        days_left = (not_after - datetime.now()).days
                        ssl_info['days_until_expiry'] = days_left
                        ssl_info['expired'] = days_left < 0
                    except:
                        pass
                    
                    # Versão TLS
                    ssl_info['tls_version'] = ssock.version()
                    
        except Exception as e:
            ssl_info['error'] = str(e)
        
        return ssl_info
    
    def get_server_headers(self):
        """Obtém headers do servidor"""
        try:
            response = self.session.get(self.url, timeout=self.timeout, allow_redirects=False)
            headers = dict(response.headers)
            
            server_info = {
                'status_code': response.status_code,
                'server': headers.get('Server', 'N/A'),
                'powered_by': headers.get('X-Powered-By', 'N/A'),
                'content_type': headers.get('Content-Type', 'N/A'),
                'content_length': headers.get('Content-Length', 'N/A'),
                'date': headers.get('Date', 'N/A'),
                'last_modified': headers.get('Last-Modified', 'N/A'),
                'all_headers': headers
            }
            
            return server_info
        except Exception as e:
            return {'error': str(e)}
    
    def get_whois_info(self, domain):
        """Obtém informações WHOIS básicas"""
        # Nota: WHOIS completo requer biblioteca externa ou API
        # Aqui retornamos informações básicas que podemos obter
        return {
            'domain': domain,
            'note': 'Para informações WHOIS completas, use ferramentas especializadas'
        }
    
    def scan(self):
        """Executa scan completo"""
        domain = self.get_domain()
        
        self.info = {
            'url': self.url,
            'domain': domain,
            'scan_time': datetime.now().isoformat(),
            'ip_addresses': [],
            'ip_info': [],
            'dns': {},
            'ssl': {},
            'server_headers': {},
            'whois': {}
        }
        
        # 1. Resolve DNS
        print(f"Resolvendo DNS para {domain}...")
        dns_info = self.resolve_dns(domain)
        self.info['dns'] = dns_info
        
        # 2. Obtém IPs e informações
        ip_addresses = dns_info.get('a_records', [])
        if not ip_addresses:
            # Tenta resolver via socket
            try:
                ip = socket.gethostbyname(domain)
                ip_addresses = [ip]
            except:
                pass
        
        self.info['ip_addresses'] = ip_addresses
        
        # Obtém informações detalhadas de cada IP
        for ip in ip_addresses[:3]:  # Limita a 3 IPs
            print(f"Obtendo informações do IP {ip}...")
            ip_info = self.get_ip_info(ip)
            self.info['ip_info'].append(ip_info)
        
        # 3. Informações SSL/TLS
        print(f"Obtendo informações SSL/TLS...")
        ssl_info = self.get_ssl_info(domain)
        self.info['ssl'] = ssl_info
        
        # 4. Headers do servidor
        print(f"Obtendo headers do servidor...")
        server_headers = self.get_server_headers()
        self.info['server_headers'] = server_headers
        
        # 5. WHOIS básico
        self.info['whois'] = self.get_whois_info(domain)
        
        return self.info
    
    def get_report(self):
        """Gera relatório em texto"""
        report = f"""
=== INFORMAÇÕES DO SERVIDOR ===
URL: {self.info.get('url', 'N/A')}
Domínio: {self.info.get('domain', 'N/A')}
Data do Scan: {self.info.get('scan_time', 'N/A')}

--- ENDEREÇOS IP ---
"""
        for ip in self.info.get('ip_addresses', []):
            report += f"  {ip}\n"
        
        report += "\n--- INFORMAÇÕES DE IP ---\n"
        for ip_info in self.info.get('ip_info', []):
            report += f"IP: {ip_info.get('ip', 'N/A')}\n"
            report += f"  País: {ip_info.get('country', 'N/A')} ({ip_info.get('country_code', 'N/A')})\n"
            report += f"  Região: {ip_info.get('region', 'N/A')}\n"
            report += f"  Cidade: {ip_info.get('city', 'N/A')}\n"
            report += f"  CEP: {ip_info.get('zip', 'N/A')}\n"
            report += f"  Coordenadas: {ip_info.get('latitude', 0)}, {ip_info.get('longitude', 0)}\n"
            report += f"  Timezone: {ip_info.get('timezone', 'N/A')}\n"
            report += f"  ISP: {ip_info.get('isp', 'N/A')}\n"
            report += f"  Organização: {ip_info.get('organization', 'N/A')}\n"
            report += f"  ASN: {ip_info.get('asn', 'N/A')}\n\n"
        
        report += "\n--- DNS ---\n"
        dns = self.info.get('dns', {})
        if dns.get('a_records'):
            report += f"A Records (IPv4): {', '.join(dns['a_records'])}\n"
        if dns.get('aaaa_records'):
            report += f"AAAA Records (IPv6): {', '.join(dns['aaaa_records'])}\n"
        if dns.get('mx_records'):
            report += "MX Records:\n"
            for mx in dns['mx_records']:
                report += f"  {mx['priority']} {mx['host']}\n"
        if dns.get('ns_records'):
            report += f"NS Records: {', '.join(dns['ns_records'])}\n"
        if dns.get('txt_records'):
            report += f"TXT Records: {', '.join(dns['txt_records'])}\n"
        if dns.get('cname_records'):
            report += f"CNAME Records: {', '.join(dns['cname_records'])}\n"
        
        report += "\n--- SSL/TLS ---\n"
        ssl = self.info.get('ssl', {})
        if not ssl.get('error'):
            report += f"Versão TLS: {ssl.get('tls_version', 'N/A')}\n"
            report += f"Assunto: {ssl.get('subject', {}).get('commonName', 'N/A')}\n"
            report += f"Emissor: {ssl.get('issuer', {}).get('organizationName', 'N/A')}\n"
            report += f"Válido até: {ssl.get('not_after', 'N/A')}\n"
            if 'days_until_expiry' in ssl:
                report += f"Dias até expiração: {ssl['days_until_expiry']}\n"
            if ssl.get('subject_alt_names'):
                report += f"Subject Alternative Names: {', '.join(ssl['subject_alt_names'][:5])}\n"
        else:
            report += f"Erro: {ssl.get('error')}\n"
        
        report += "\n--- SERVIDOR WEB ---\n"
        headers = self.info.get('server_headers', {})
        if not headers.get('error'):
            report += f"Status Code: {headers.get('status_code', 'N/A')}\n"
            report += f"Server: {headers.get('server', 'N/A')}\n"
            report += f"Powered By: {headers.get('powered_by', 'N/A')}\n"
            report += f"Content-Type: {headers.get('content_type', 'N/A')}\n"
        
        return report
    
    def save_results(self, filename='server_info.json'):
        """Salva resultados em JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.info, f, indent=2, ensure_ascii=False)
        return filename

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Scanner de informações do servidor')
    parser.add_argument('url', help='URL para analisar')
    parser.add_argument('-o', '--output', help='Arquivo para salvar resultados JSON')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("SERVER INFORMATION SCANNER")
    print("=" * 60)
    print(f"\nAnalisando: {args.url}\n")
    
    scanner = ServerInfoScanner(args.url)
    info = scanner.scan()
    
    print(scanner.get_report())
    
    if args.output:
        scanner.save_results(args.output)
        print(f"\nResultados salvos em: {args.output}")

if __name__ == '__main__':
    main()

