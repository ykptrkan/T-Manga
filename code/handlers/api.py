from .base import BaseHandler
from urllib.parse import urljoin
import re

class ApiHandler(BaseHandler):
    def check_compatibility(self, parsed_url, html_content):
        # Next.js veya Modern API izleri
        if "_next" in html_content: return True
        if "api/uploads" in html_content: return True
        return False

    def get_images(self, soup, html_content, base_url):
        candidates = []
        # JSON API Regex
        pattern = r'(?:src|url)\s*["\\]*:\s*["\\]*(\/api\/uploads\/[^"\\\s]+\.(?:png|jpg|jpeg|webp))'
        matches = re.findall(pattern, html_content)
        for match in matches:
            clean = match.replace('\\/', '/')
            candidates.append(urljoin(base_url, clean))
        
        if candidates:
            seen = set(); return [x for x in candidates if not (x in seen or seen.add(x))]

        # Yedek: React Props Regex
        regex = r'["\'](https?:\/\/[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']'
        matches = re.findall(regex, html_content)
        for m in matches:
             if "uploads" in m and self._is_valid(m):
                 candidates.append(m)

        seen = set(); return [x for x in candidates if not (x in seen or seen.add(x))]