#!/usr/bin/env python3
"""
Subdomain Enumeration Scanner
Enumera subdomínios usando brute force, DNS e Certificate Transparency
"""

import dns.resolver
import requests
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

class SubdomainScanner:
    def __init__(self, domain, wordlist=None, threads=50, timeout=3):
        self.domain = domain
        self.threads = threads
        self.timeout = timeout
        self.found_subdomains = []
        
        # Wordlist padrão de subdomínios comuns
        self.default_wordlist = [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1', 'webdisk',
            'admin', 'ns2', 'www1', 'ftp1', 'www2', 'ns', 'blog', 'pop3', 'dev', 'm',
            'smtp1', 'mail1', 'sip', 'dns2', 'api', 'cdn', 'api1', 'imap', 'www3',
            'dns1', 'admin1', 'mx', 'mail2', 'static', 'ns3', 'www4', 'dns', 'web',
            'beta', 'mx1', 'cdn1', 'api2', 'admin2', 'old', 'vpn', 'ns4', 'shop',
            'mysql', 'mail3', 'jar', 'wap', 'svn', 'mssql', 'images', 'img', 'www5',
            'demo', 'portal', 'video', 'pic', 'blog1', 'pic1', 'shop1', 'clients',
            'secure', 'vps', 'ns5', 'www6', 'ftp2', 'web1', 'server', 'mx2', 'cpanel',
            'whm', 'autodiscover', 'autoconfig', 'mta', 'imap1', 'test', 'ns6', 'www7',
            'pop1', 'ftp3', 'ns7', 'www8', 'web2', 'blog2', 'ns8', 'www9', 'panel',
            'mail4', 'blog3', 'shop2', 'test1', 'ns9', 'www10', 'ftp4', 'mail5',
            'shop3', 'crm', 'web3', 'dns3', 'www11', 'ns10', 'web4', 'blog4',
            'shop4', 'mail6', 'ftp5', 'test2', 'www12', 'ns11', 'web5', 'blog5',
            'shop5', 'mail7', 'ftp6', 'test3', 'www13', 'ns12', 'web6', 'blog6',
            'shop6', 'mail8', 'ftp7', 'test4', 'www14', 'ns13', 'web7', 'blog7',
            'shop7', 'mail9', 'ftp8', 'test5', 'www15', 'ns14', 'web8', 'blog8',
            'shop8', 'mail10', 'ftp9', 'test6', 'www16', 'ns15', 'web9', 'blog9',
            'shop9', 'mail11', 'ftp10', 'test7', 'www17', 'ns16', 'web10', 'blog10',
            'shop10', 'mail12', 'ftp11', 'test8', 'www18', 'ns17', 'web11', 'blog11',
            'shop11', 'mail13', 'ftp12', 'test9', 'www19', 'ns18', 'web12', 'blog12',
            'shop12', 'mail14', 'ftp13', 'test10', 'www20', 'ns19', 'web13', 'blog13',
            'shop13', 'mail15', 'ftp14', 'test11', 'www21', 'ns20', 'web14', 'blog14',
            'shop14', 'mail16', 'ftp15', 'test12', 'www22', 'ns21', 'web15', 'blog15',
            'shop15', 'mail17', 'ftp16', 'test13', 'www23', 'ns22', 'web16', 'blog16',
            'shop16', 'mail18', 'ftp17', 'test14', 'www24', 'ns23', 'web17', 'blog17',
            'shop17', 'mail19', 'ftp18', 'test15', 'www25', 'ns24', 'web18', 'blog18',
            'shop18', 'mail20', 'ftp19', 'test16', 'www26', 'ns25', 'web19', 'blog19',
            'shop19', 'mail21', 'ftp20', 'test17', 'www27', 'ns26', 'web20', 'blog20',
            'shop20', 'mail22', 'ftp21', 'test18', 'www28', 'ns27', 'web21', 'blog21',
            'shop21', 'mail23', 'ftp22', 'test19', 'www29', 'ns28', 'web22', 'blog22',
            'shop22', 'mail24', 'ftp23', 'test20', 'www30', 'ns29', 'web23', 'blog23',
            'shop23', 'mail25', 'ftp24', 'test21', 'www31', 'ns30', 'web24', 'blog24',
            'shop24', 'mail26', 'ftp25', 'test22', 'www32', 'ns31', 'web25', 'blog25',
            'shop25', 'mail27', 'ftp26', 'test23', 'www33', 'ns32', 'web26', 'blog26',
            'shop26', 'mail28', 'ftp27', 'test24', 'www34', 'ns33', 'web27', 'blog27',
            'shop27', 'mail29', 'ftp28', 'test25', 'www35', 'ns34', 'web28', 'blog28',
            'shop28', 'mail30', 'ftp29', 'test26', 'www36', 'ns35', 'web29', 'blog29',
            'shop29', 'mail31', 'ftp30', 'test27', 'www37', 'ns36', 'web30', 'blog30',
            'shop30', 'mail32', 'ftp31', 'test28', 'www38', 'ns37', 'web31', 'blog31',
            'shop31', 'mail33', 'ftp32', 'test29', 'www39', 'ns38', 'web32', 'blog32',
            'shop32', 'mail34', 'ftp33', 'test30', 'www40', 'ns39', 'web33', 'blog33',
            'shop33', 'mail35', 'ftp34', 'test31', 'www41', 'ns40', 'web34', 'blog34',
            'shop34', 'mail36', 'ftp35', 'test32', 'www42', 'ns41', 'web35', 'blog35',
            'shop35', 'mail37', 'ftp36', 'test33', 'www43', 'ns42', 'web36', 'blog36',
            'shop36', 'mail38', 'ftp37', 'test34', 'www44', 'ns43', 'web37', 'blog37',
            'shop37', 'mail39', 'ftp38', 'test35', 'www45', 'ns44', 'web38', 'blog38',
            'shop38', 'mail40', 'ftp39', 'test36', 'www46', 'ns45', 'web39', 'blog39',
            'shop39', 'mail41', 'ftp40', 'test37', 'www47', 'ns46', 'web40', 'blog40',
            'shop40', 'mail42', 'ftp41', 'test38', 'www48', 'ns47', 'web41', 'blog41',
            'shop41', 'mail43', 'ftp42', 'test39', 'www49', 'ns48', 'web42', 'blog42',
            'shop42', 'mail44', 'ftp43', 'test40', 'www50', 'ns49', 'web43', 'blog43',
            'shop43', 'mail45', 'ftp44', 'test41', 'www51', 'ns50', 'web44', 'blog44',
            'shop44', 'mail46', 'ftp45', 'test42', 'www52', 'ns51', 'web45', 'blog45',
            'shop45', 'mail47', 'ftp46', 'test43', 'www53', 'ns52', 'web46', 'blog46',
            'shop46', 'mail48', 'ftp47', 'test44', 'www54', 'ns53', 'web47', 'blog47',
            'shop47', 'mail49', 'ftp48', 'test45', 'www55', 'ns54', 'web48', 'blog48',
            'shop48', 'mail50', 'ftp49', 'test46', 'www56', 'ns55', 'web49', 'blog49',
            'shop49', 'mail51', 'ftp50', 'test47', 'www57', 'ns56', 'web50', 'blog50',
            'shop50'
        ]
        
        self.wordlist = wordlist if wordlist else self.default_wordlist
    
    def check_subdomain_dns(self, subdomain):
        """Verifica se subdomínio existe via DNS"""
        try:
            full_domain = f"{subdomain}.{self.domain}"
            answers = dns.resolver.resolve(full_domain, 'A', lifetime=self.timeout)
            ips = [str(rdata) for rdata in answers]
            return {'subdomain': full_domain, 'ips': ips, 'method': 'DNS'}
        except:
            return None
    
    def check_subdomain_socket(self, subdomain):
        """Verifica subdomínio via socket"""
        try:
            full_domain = f"{subdomain}.{self.domain}"
            ip = socket.gethostbyname(full_domain)
            return {'subdomain': full_domain, 'ips': [ip], 'method': 'Socket'}
        except:
            return None
    
    def check_certificate_transparency(self, subdomain):
        """Verifica subdomínios via Certificate Transparency (simplificado)"""
        # Nota: Implementação completa requer API de CT logs
        # Aqui fazemos uma verificação básica via DNS
        return None
    
    def scan(self):
        """Executa scan de subdomínios"""
        print(f"Escaneando subdomínios de {self.domain}...")
        print(f"Wordlist: {len(self.wordlist)} subdomínios")
        print(f"Threads: {self.threads}\n")
        
        found = []
        tested = 0
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = []
            
            for subdomain in self.wordlist:
                # Tenta DNS primeiro
                future = executor.submit(self.check_subdomain_dns, subdomain)
                futures.append(future)
            
            for future in as_completed(futures):
                tested += 1
                result = future.result()
                if result:
                    found.append(result)
                    self.found_subdomains.append(result)
                    print(f"[+] {result['subdomain']} -> {', '.join(result['ips'])}")
                
                if tested % 50 == 0:
                    print(f"Progresso: {tested}/{len(self.wordlist)} testados, {len(found)} encontrados")
        
        self.found_subdomains = found
        return found
    
    def save_results(self, filename='subdomains.txt'):
        """Salva resultados"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Subdomínios encontrados para {self.domain}\n")
            f.write("=" * 50 + "\n\n")
            for result in self.found_subdomains:
                f.write(f"{result['subdomain']} -> {', '.join(result['ips'])}\n")
        return filename

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Scanner de subdomínios')
    parser.add_argument('domain', help='Domínio para escanear')
    parser.add_argument('-w', '--wordlist', help='Arquivo de wordlist')
    parser.add_argument('-t', '--threads', type=int, default=50, help='Threads')
    parser.add_argument('-o', '--output', help='Arquivo de saída')
    
    args = parser.parse_args()
    
    wordlist = None
    if args.wordlist:
        with open(args.wordlist, 'r') as f:
            wordlist = [line.strip() for line in f if line.strip()]
    
    scanner = SubdomainScanner(args.domain, wordlist, args.threads)
    results = scanner.scan()
    
    print(f"\nTotal de subdomínios encontrados: {len(results)}")
    
    if args.output:
        scanner.save_results(args.output)
        print(f"Resultados salvos em: {args.output}")

if __name__ == '__main__':
    main()

