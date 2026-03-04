#!/usr/bin/env python3
"""
Screenshot Capture Module
Captura screenshots de páginas vulneráveis para evidências visuais
"""

import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from PIL import Image

class ScreenshotCapture:
    def __init__(self, headless=True, window_size=(1920, 1080), timeout=10):
        self.headless = headless
        self.window_size = window_size
        self.timeout = timeout
        self.driver = None
        self.screenshots_dir = 'screenshots'
        self.screenshots = []
        
        # Cria diretório de screenshots
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)
    
    def _init_driver(self):
        """Inicializa o driver do Selenium"""
        if self.driver:
            return
        
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument(f'--window-size={self.window_size[0]},{self.window_size[1]}')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(self.timeout)
        except Exception as e:
            print(f"Erro ao inicializar driver: {e}")
            print("Certifique-se de que o ChromeDriver está instalado e no PATH")
            raise
    
    def capture(self, url, filename=None, wait_time=2):
        """Captura screenshot de uma URL"""
        if not self.driver:
            self._init_driver()
        
        try:
            # Navega para a URL
            self.driver.get(url)
            
            # Aguarda um pouco para a página carregar
            time.sleep(wait_time)
            
            # Tenta aguardar até que a página esteja carregada
            try:
                WebDriverWait(self.driver, self.timeout).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except TimeoutException:
                pass  # Continua mesmo se timeout
            
            # Gera nome do arquivo se não fornecido
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # Sanitiza URL para nome de arquivo
                safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_').replace('&', '_')[:50]
                filename = f"{safe_url}_{timestamp}.png"
            
            # Garante que o nome do arquivo termina com .png
            if not filename.endswith('.png'):
                filename += '.png'
            
            filepath = os.path.join(self.screenshots_dir, filename)
            
            # Captura screenshot
            self.driver.save_screenshot(filepath)
            
            # Otimiza a imagem
            try:
                img = Image.open(filepath)
                # Redimensiona se muito grande
                max_size = (1920, 1080)
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                    img.save(filepath, optimize=True, quality=85)
            except Exception as e:
                print(f"Erro ao otimizar imagem: {e}")
            
            screenshot_info = {
                'url': url,
                'filepath': filepath,
                'filename': filename,
                'timestamp': datetime.now().isoformat(),
                'size': os.path.getsize(filepath) if os.path.exists(filepath) else 0
            }
            
            self.screenshots.append(screenshot_info)
            return screenshot_info
            
        except WebDriverException as e:
            print(f"Erro ao capturar screenshot de {url}: {e}")
            return None
        except Exception as e:
            print(f"Erro inesperado ao capturar screenshot: {e}")
            return None
    
    def capture_multiple(self, urls, wait_between=1):
        """Captura screenshots de múltiplas URLs"""
        results = []
        for url in urls:
            result = self.capture(url, wait_time=wait_between)
            if result:
                results.append(result)
            time.sleep(wait_between)
        return results
    
    def close(self):
        """Fecha o driver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def __enter__(self):
        """Context manager entry"""
        self._init_driver()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

def main():
    """Teste do módulo"""
    print("Testando Screenshot Capture...")
    
    with ScreenshotCapture(headless=True) as capture:
        result = capture.capture('https://httpbin.org')
        if result:
            print(f"Screenshot salvo em: {result['filepath']}")
        else:
            print("Erro ao capturar screenshot")

if __name__ == '__main__':
    main()

