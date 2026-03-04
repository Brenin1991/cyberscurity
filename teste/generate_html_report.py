#!/usr/bin/env python3
"""
Gera relatório HTML profissional a partir dos resultados dos testes
"""

import json
import os
from datetime import datetime
from glob import glob

def generate_html_report(json_file: str = None):
    """Gera relatório HTML profissional"""
    
    # Encontrar o arquivo JSON mais recente se não especificado
    if not json_file:
        json_files = glob("security_report_*.json")
        if json_files:
            json_file = max(json_files, key=os.path.getctime)
        else:
            print("❌ Nenhum arquivo de relatório encontrado!")
            return
    
    # Carregar dados
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Estatísticas
    total = len(data["vulnerabilities"])
    critical = len([v for v in data["vulnerabilities"] if v["severity"] == "CRITICAL"])
    high = len([v for v in data["vulnerabilities"] if v["severity"] == "HIGH"])
    medium = len([v for v in data["vulnerabilities"] if v["severity"] == "MEDIUM"])
    low = len([v for v in data["vulnerabilities"] if v["severity"] == "LOW"])
    
    # Gerar HTML
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Segurança - {data['target']}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            color: #333;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .info-box {{
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 20px;
            margin-bottom: 30px;
            border-radius: 5px;
        }}
        
        .info-box h2 {{
            color: #667eea;
            margin-bottom: 15px;
        }}
        
        .info-box p {{
            margin: 5px 0;
            line-height: 1.6;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        
        .stat-card {{
            background: white;
            border-radius: 10px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-card.critical {{
            border-top: 4px solid #dc3545;
        }}
        
        .stat-card.high {{
            border-top: 4px solid #fd7e14;
        }}
        
        .stat-card.medium {{
            border-top: 4px solid #ffc107;
        }}
        
        .stat-card.low {{
            border-top: 4px solid #28a745;
        }}
        
        .stat-number {{
            font-size: 3em;
            font-weight: bold;
            margin: 10px 0;
        }}
        
        .stat-card.critical .stat-number {{
            color: #dc3545;
        }}
        
        .stat-card.high .stat-number {{
            color: #fd7e14;
        }}
        
        .stat-card.medium .stat-number {{
            color: #ffc107;
        }}
        
        .stat-card.low .stat-number {{
            color: #28a745;
        }}
        
        .stat-label {{
            color: #666;
            font-size: 1.1em;
        }}
        
        .vulnerability {{
            background: white;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            border-left: 5px solid;
        }}
        
        .vulnerability.critical {{
            border-left-color: #dc3545;
        }}
        
        .vulnerability.high {{
            border-left-color: #fd7e14;
        }}
        
        .vulnerability.medium {{
            border-left-color: #ffc107;
        }}
        
        .vulnerability.low {{
            border-left-color: #28a745;
        }}
        
        .vuln-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        
        .vuln-title {{
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }}
        
        .severity-badge {{
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .severity-badge.critical {{
            background: #dc3545;
            color: white;
        }}
        
        .severity-badge.high {{
            background: #fd7e14;
            color: white;
        }}
        
        .severity-badge.medium {{
            background: #ffc107;
            color: #333;
        }}
        
        .severity-badge.low {{
            background: #28a745;
            color: white;
        }}
        
        .vuln-details {{
            margin-top: 15px;
        }}
        
        .vuln-details p {{
            margin: 10px 0;
            line-height: 1.6;
        }}
        
        .vuln-details strong {{
            color: #667eea;
        }}
        
        .code-block {{
            background: #f4f4f4;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            margin: 10px 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            overflow-x: auto;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 30px;
            text-align: center;
            color: #666;
            border-top: 1px solid #ddd;
        }}
        
        .no-vulns {{
            text-align: center;
            padding: 60px 20px;
            color: #28a745;
        }}
        
        .no-vulns h2 {{
            font-size: 2em;
            margin-bottom: 20px;
        }}
        
        .no-vulns p {{
            font-size: 1.2em;
            color: #666;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔒 Relatório de Segurança</h1>
            <p>{data['target']}</p>
            <p style="margin-top: 10px; font-size: 0.9em;">Gerado em {datetime.fromisoformat(data['timestamp']).strftime('%d/%m/%Y %H:%M:%S')}</p>
        </div>
        
        <div class="content">
            <div class="info-box">
                <h2>📋 Informações do Teste</h2>
                <p><strong>Alvo:</strong> {data['target']}</p>
                <p><strong>Data:</strong> {datetime.fromisoformat(data['timestamp']).strftime('%d/%m/%Y %H:%M:%S')}</p>
                <p><strong>Total de Testes:</strong> 8 tipos de vulnerabilidades testadas</p>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card critical">
                    <div class="stat-label">Críticas</div>
                    <div class="stat-number">{critical}</div>
                </div>
                <div class="stat-card high">
                    <div class="stat-label">Altas</div>
                    <div class="stat-number">{high}</div>
                </div>
                <div class="stat-card medium">
                    <div class="stat-label">Médias</div>
                    <div class="stat-number">{medium}</div>
                </div>
                <div class="stat-card low">
                    <div class="stat-label">Baixas</div>
                    <div class="stat-number">{low}</div>
                </div>
            </div>
            
            <h2 style="margin: 40px 0 20px 0; color: #333;">🔍 Vulnerabilidades Encontradas</h2>
"""
    
    if total == 0:
        html += """
            <div class="no-vulns">
                <h2>✅ Nenhuma Vulnerabilidade Encontrada</h2>
                <p>Nenhuma vulnerabilidade óbvia foi detectada nos testes realizados.</p>
                <p style="margin-top: 20px; color: #999;">Nota: Isso não garante que o sistema está 100% seguro. Testes mais profundos podem ser necessários.</p>
            </div>
        """
    else:
        for i, vuln in enumerate(data["vulnerabilities"], 1):
            severity_class = vuln["severity"].lower()
            html += f"""
            <div class="vulnerability {severity_class}">
                <div class="vuln-header">
                    <div class="vuln-title">{i}. {vuln['name']}</div>
                    <span class="severity-badge {severity_class}">{vuln['severity']}</span>
                </div>
                <div class="vuln-details">
                    <p><strong>Descrição:</strong> {vuln['description']}</p>
                    <p><strong>Evidência:</strong> {vuln['evidence']}</p>
                    {f'<p><strong>Payload:</strong></p><div class="code-block">{vuln["payload"]}</div>' if vuln.get('payload') else ''}
                    <p><strong>Status:</strong> <span style="color: #dc3545; font-weight: bold;">{vuln['status']}</span></p>
                </div>
            </div>
            """
    
    html += """
        </div>
        
        <div class="footer">
            <p><strong>Relatório gerado automaticamente</strong></p>
            <p style="margin-top: 10px; font-size: 0.9em;">Este relatório foi gerado por ferramenta de teste de segurança automatizada.</p>
            <p style="margin-top: 5px; font-size: 0.9em; color: #999;">⚠️ Use apenas em sistemas com autorização explícita para testes.</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Salvar arquivo HTML
    html_filename = json_file.replace('.json', '.html')
    with open(html_filename, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Relatório HTML gerado: {html_filename}")
    print(f"📂 Abra o arquivo no navegador para visualizar")
    
    return html_filename


if __name__ == "__main__":
    import sys
    json_file = sys.argv[1] if len(sys.argv) > 1 else None
    generate_html_report(json_file)

