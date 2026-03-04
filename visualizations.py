#!/usr/bin/env python3
"""
Visualizations Module
Gera gráficos e visualizações dos resultados de segurança
"""

import matplotlib
# Backend será definido pelo chamador (TkAgg para GUI, Agg para arquivo)
try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.figure import Figure
except ImportError:
    plt = None
    mpatches = None
    Figure = None

from collections import Counter
from datetime import datetime
import os

class SecurityVisualizations:
    def __init__(self, output_dir='visualizations'):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def plot_vulnerabilities_by_type(self, results: dict, filename='vulnerabilities_by_type.png', return_figure=False):
        """Gera gráfico de vulnerabilidades por tipo"""
        if plt is None:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        vuln_types = []
        counts = []
        colors = []
        
        # SQL Injection
        if results.get('sql_injection', {}).get('vulnerabilities', 0) > 0:
            vuln_types.append('SQL Injection')
            counts.append(results['sql_injection']['vulnerabilities'])
            colors.append('#ff0000')
        
        # XSS
        if results.get('xss', {}).get('vulnerabilities', 0) > 0:
            vuln_types.append('XSS')
            counts.append(results['xss']['vulnerabilities'])
            colors.append('#ff6600')
        
        # CORS
        if results.get('cors', {}).get('vulnerable'):
            vuln_types.append('CORS')
            counts.append(1)
            colors.append('#ffaa00')
        
        # Security Headers (baixo score)
        if results.get('security_headers', {}).get('score', 100) < 50:
            vuln_types.append('Security Headers')
            missing = len(results.get('security_headers', {}).get('missing_headers', []))
            counts.append(missing)
            colors.append('#ffcc00')
        
        # Vulnerabilidades gerais
        if results.get('vulnerabilities', {}).get('total', 0) > 0:
            vuln_types.append('Outras')
            counts.append(results['vulnerabilities']['total'])
            colors.append('#ffdd00')
        
        if not vuln_types:
            # Sem vulnerabilidades
            ax.text(0.5, 0.5, 'Nenhuma vulnerabilidade encontrada', 
                   ha='center', va='center', fontsize=14, transform=ax.transAxes)
            ax.set_title('Vulnerabilidades por Tipo', fontsize=16, fontweight='bold')
        else:
            bars = ax.bar(vuln_types, counts, color=colors, edgecolor='black', linewidth=1.5)
            
            # Adiciona valores nas barras
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontweight='bold')
            
            ax.set_ylabel('Quantidade', fontsize=12)
            ax.set_title('Vulnerabilidades por Tipo', fontsize=16, fontweight='bold')
            ax.grid(axis='y', alpha=0.3)
            plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        
        if return_figure:
            return fig
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_security_score(self, results: dict, filename='security_score.png', return_figure=False):
        """Gera gráfico de score de segurança"""
        if plt is None:
            return None
        
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # Calcula score geral
        score = 100
        deductions = []
        
        if results.get('sql_injection', {}).get('vulnerabilities', 0) > 0:
            score -= 30
            deductions.append(('SQL Injection', 30))
        
        if results.get('xss', {}).get('vulnerabilities', 0) > 0:
            score -= 25
            deductions.append(('XSS', 25))
        
        if results.get('cors', {}).get('vulnerable'):
            score -= 15
            deductions.append(('CORS', 15))
        
        headers_score = results.get('security_headers', {}).get('score', 100)
        if headers_score < 50:
            score -= 20
            deductions.append(('Security Headers', 20))
        
        score = max(0, score)  # Não pode ser negativo
        
        # Cores baseadas no score
        if score >= 80:
            color = '#00ff00'
        elif score >= 60:
            color = '#ffaa00'
        elif score >= 40:
            color = '#ff6600'
        else:
            color = '#ff0000'
        
        # Gráfico de pizza
        sizes = [score, 100 - score]
        colors_pie = [color, '#cccccc']
        explode = (0.1, 0)
        
        ax.pie(sizes, explode=explode, labels=[f'Score: {score}%', f'Deduzido: {100-score}%'],
               colors=colors_pie, autopct='%1.1f%%', startangle=90,
               textprops={'fontsize': 12, 'fontweight': 'bold'})
        
        ax.set_title('Score de Segurança Geral', fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        if return_figure:
            return fig
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_endpoints_status(self, results: dict, filename='endpoints_status.png', return_figure=False):
        """Gera gráfico de status dos endpoints"""
        if plt is None:
            return None
        
        if not results.get('endpoints'):
            return None
        
        endpoints_data = results['endpoints']
        total = endpoints_data.get('total_tested', 0)
        vulnerable = endpoints_data.get('vulnerable_count', 0)
        safe = total - vulnerable
        
        if total == 0:
            return None
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        categories = ['Seguros', 'Vulneráveis']
        counts = [safe, vulnerable]
        colors = ['#00ff00', '#ff0000']
        
        bars = ax.bar(categories, counts, color=colors, edgecolor='black', linewidth=1.5)
        
        # Adiciona valores
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontweight='bold')
        
        ax.set_ylabel('Quantidade', fontsize=12)
        ax.set_title('Status dos Endpoints Testados', fontsize=16, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if return_figure:
            return fig
        
        filepath = os.path.join(self.output_dir, filename)
        if plt:
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            plt.close()
        
        return filepath
    
    def plot_timeline(self, results: dict, filename='timeline.png', return_figure=False):
        """Gera timeline de descobertas (simplificado)"""
        if plt is None:
            return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        discoveries = []
        
        if results.get('scraper'):
            discoveries.append(('Web Scraping', 1))
        
        if results.get('sql_injection', {}).get('vulnerabilities', 0) > 0:
            discoveries.append(('SQL Injection', 2))
        
        if results.get('xss', {}).get('vulnerabilities', 0) > 0:
            discoveries.append(('XSS', 3))
        
        if results.get('cors', {}).get('vulnerable'):
            discoveries.append(('CORS', 4))
        
        if results.get('security_headers'):
            discoveries.append(('Security Headers', 5))
        
        if not discoveries:
            ax.text(0.5, 0.5, 'Nenhuma descoberta para exibir', 
                   ha='center', va='center', fontsize=14, transform=ax.transAxes)
        else:
            times = [d[1] for d in discoveries]
            labels = [d[0] for d in discoveries]
            
            ax.scatter(times, [1] * len(times), s=200, c='red', marker='o', zorder=3)
            
            for i, (label, time) in enumerate(zip(labels, times)):
                ax.annotate(label, (time, 1), xytext=(5, 10), 
                           textcoords='offset points', fontsize=10)
            
            ax.set_xlim(0, 6)
            ax.set_ylim(0.5, 1.5)
            ax.set_xlabel('Ordem de Descoberta', fontsize=12)
            ax.set_title('Timeline de Descobertas', fontsize=16, fontweight='bold')
            ax.set_yticks([])
            ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        
        if return_figure:
            return fig
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def generate_all(self, results: dict, prefix=''):
        """Gera todos os gráficos"""
        files = []
        
        try:
            files.append(self.plot_vulnerabilities_by_type(results, f'{prefix}vulnerabilities_by_type.png'))
        except Exception as e:
            print(f"Erro ao gerar gráfico de vulnerabilidades: {e}")
        
        try:
            files.append(self.plot_security_score(results, f'{prefix}security_score.png'))
        except Exception as e:
            print(f"Erro ao gerar score de segurança: {e}")
        
        try:
            endpoint_file = self.plot_endpoints_status(results, f'{prefix}endpoints_status.png')
            if endpoint_file:
                files.append(endpoint_file)
        except Exception as e:
            print(f"Erro ao gerar gráfico de endpoints: {e}")
        
        try:
            files.append(self.plot_timeline(results, f'{prefix}timeline.png'))
        except Exception as e:
            print(f"Erro ao gerar timeline: {e}")
        
        return files

def main():
    """Teste do módulo"""
    viz = SecurityVisualizations()
    
    # Dados de exemplo
    test_results = {
        'sql_injection': {'vulnerabilities': 3},
        'xss': {'vulnerabilities': 2},
        'cors': {'vulnerable': True},
        'security_headers': {'score': 30, 'missing_headers': ['X-Frame-Options', 'CSP']},
        'endpoints': {'total_tested': 50, 'vulnerable_count': 5}
    }
    
    files = viz.generate_all(test_results)
    print(f"Gráficos gerados: {files}")

if __name__ == '__main__':
    main()

