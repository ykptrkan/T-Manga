import os
import re
import shutil
import aiofiles
from urllib.parse import urlparse
from PIL import Image
try:
    from curl_cffi import requests as cffi_requests
except ImportError:
    pass

class BaseHandler:
    def __init__(self):
        self.session = cffi_requests.Session(impersonate="chrome124")
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Referer': 'https://google.com',
        }
        self.cookies = {}

    def set_cookies(self, cookie_str):
        if not cookie_str: return
        try:
            cookie_str = cookie_str.replace('Cookie:', '').strip()
            for item in cookie_str.split(';'):
                if '=' in item:
                    key, value = item.strip().split('=', 1)
                    self.cookies[key.strip()] = value.strip()
        except: pass

    def check_compatibility(self, parsed_url, html_content):
        return False

    def get_images(self, soup, html_content, base_url):
        return []

    def _is_valid(self, url):
        url_lower = url.lower()
        if ".gif" in url_lower: return False
        
        bad_words = [
            'logo', 'avatar', 'icon', 'banner', 'ads', 'facebook', 'twitter', 'disqus', 
            'recaptcha', 'svg', 'cover', 'poster', 'loader', 'button', 'mascot', 'sticker', 
            'comment', 'wp-includes', 'smile', 'author', 'login', 'theme'
        ]
        if any(w in url_lower for w in bad_words): return False
        
        if re.search(r'[-_]\d{2,4}x\d{2,4}\.', url_lower): return False
        return True

    def natural_keys(self, text):
        return [int(c) if c.isdigit() else c for c in re.split(r'(\d+)', text)]

    def convert_to_pdf(self, folder_path, chap_num, save_path, delete_images, log_callback):
        try:
            images = []
            files = sorted(os.listdir(folder_path), key=self.natural_keys)
            for f in files:
                if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.bmp')):
                    try:
                        img = Image.open(os.path.join(folder_path, f)).convert("RGB")
                        images.append(img)
                    except: pass
            if images:
                pdf_name = f"Bolum_{chap_num}.pdf"
                images[0].save(os.path.join(save_path, pdf_name), "PDF", resolution=100.0, save_all=True, append_images=images[1:])
                log_callback(f"✨ PDF Hazır: {pdf_name}")
                for img in images: img.close()
                if delete_images: 
                    shutil.rmtree(folder_path)
                    log_callback("🧹 Temizlik yapıldı.")
        except Exception as e: 
            log_callback(f"💥 PDF Hatası: {e}")