from .base import BaseHandler
from urllib.parse import urljoin
import re

class WordpressHandler(BaseHandler):
    def check_compatibility(self, parsed_url, html_content):
        # WordPress veya Madara teması izleri
        if "wp-content" in html_content: return True
        if "reading-content" in html_content: return True
        if "madara" in html_content.lower(): return True
        return False

    def get_images(self, soup, html_content, base_url):
        candidates = []
        
        # 1. Kutu Taraması
        selectors = ['div.reading-content img', 'div.page-break img', 'div.entry-content img']
        for sel in selectors:
            for img in soup.select(sel):
                src = img.get('data-src') or img.get('data-lazy-src') or img.get('src')
                if src:
                    full = urljoin(base_url, src.strip())
                    if self._is_valid(full): candidates.append(full)
        
        if candidates:
            seen = set(); return [x for x in candidates if not (x in seen or seen.add(x))]

        # 2. Regex Taraması (Yedek)
        pattern = r'((?:https?:\\?/\\?|/|\\/)[^"\'<>\s]+\.(?:jpg|jpeg|png|webp))'
        raw_links = re.findall(pattern, html_content, re.IGNORECASE)
        for raw in raw_links:
            url = raw.replace('\\/', '/').strip()
            full = urljoin(base_url, url)
            if self._is_valid(full):
                # Sadece WordPress Uploads klasörünü kabul et
                if "wp-content/uploads" in full or "data/manga" in full:
                     candidates.append(full)
                
        seen = set(); return [x for x in candidates if not (x in seen or seen.add(x))]