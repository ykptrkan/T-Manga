import os
import re
import asyncio
import aiohttp
import aiofiles
import random
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
try: from curl_cffi import requests as cffi_requests
except: pass

from .handlers.wordpress import WordpressHandler
from .handlers.api import ApiHandler

class TMangaBackend:
    def __init__(self):
        self.session = cffi_requests.Session(impersonate="chrome124")
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Referer': 'https://google.com',
        }
        self.cookies = {}

        # Sadece Modern Altyapılar
        self.wordpress = WordpressHandler()
        self.api = ApiHandler()
        self.handlers = [self.wordpress, self.api]

    def _parse_manual_cookie(self, cookie_str):
        if not cookie_str: return
        try:
            cookie_str = cookie_str.replace('Cookie:', '').strip()
            for item in cookie_str.split(';'):
                if '=' in item:
                    k, v = item.strip().split('=', 1)
                    self.cookies[k.strip()] = v.strip()
            self.session.cookies.update(self.cookies)
        except: pass

    def analyze_url(self, url, user_cookie=None):
        if user_cookie: self._parse_manual_cookie(user_cookie)
        
        parsed = urlparse(url)
        domain = parsed.netloc
        clean_url = f"{parsed.scheme}://{domain}{parsed.path}".rstrip('/')
        self.headers['Referer'] = f"{parsed.scheme}://{domain}/"

        try:
            response = self.session.get(clean_url, headers=self.headers, cookies=self.cookies, timeout=30)
            self.cookies.update(response.cookies)
            try: html = response.content.decode('utf-8')
            except: html = response.content.decode('utf-8', errors='ignore')

            if response.status_code == 403: raise Exception("403 Erişim Engeli! Cookie tazeleyin.")
            
            soup = BeautifulSoup(html, 'html.parser')
            base = f"{parsed.scheme}://{domain}"
            
            images = []
            for handler in self.handlers:
                if handler.check_compatibility(parsed, html):
                    images = handler.get_images(soup, html, base)
                    if images: break
            
            if not images:
                raise Exception("Desteklenmeyen site veya boş içerik.")

            return images, self.find_next(soup, url)

        except Exception as e:
            raise e

    def find_next(self, soup, url):
        try:
            base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
            btn = soup.find('a', string=re.compile(r'Sonraki|Next', re.I))
            if not btn: btn = soup.find('a', class_=re.compile(r'next', re.I))
            if not btn: 
                div = soup.find('div', class_='nav-next')
                if div: btn = div.find('a')
            return urljoin(base, btn.get('href')) if btn else None
        except: return None

    def extract_chapter_number(self, url):
        clean = url.split('?')[0].split('#')[0].rstrip('/')
        match = re.search(r'(?:chapter|ch|bolum|vol|cilt)[-_]?(\d+)', clean, re.I)
        if match: return match.group(1)
        last = clean.split('/')[-1]
        return last if last.isdigit() and len(last)<5 else None

    def generate_urls(self, base, start, end):
        urls = []
        base = base.split('#')[0].rstrip('/')
        match = re.search(r'(\d+)', base)
        if not match: return []
        prefix = base[:match.start()]
        suffix = base[match.end():]
        pad = len(match.group(1))
        for i in range(start, end+1):
            urls.append((str(i), f"{prefix}{str(i).zfill(pad)}{suffix}"))
        return urls

    async def download_manager(self, url_list, start, end, save_path, pdf, del_img, cookie, threads, log, prog, stop):
        if cookie: self.analyze_url(url_list[0], cookie)
        
        queue = []
        if len(url_list) > 1:
            log(f"📋 Liste Modu.")
            for i, u in enumerate(url_list):
                num = self.extract_chapter_number(u)
                queue.append((num if num else f"Link_{i+1}", u))
        else:
            base = url_list[0]
            if start == end:
                num = self.extract_chapter_number(base)
                queue = [(num if num else str(start), base)]
                log(f"ℹ️ Tek bölüm.")
            else:
                gen = self.generate_urls(base, start, end)
                if gen:
                    queue = gen
                    log(f"🚀 Paralel Mod: {len(queue)} bölüm.")
                else:
                    log("⚠️ URL üretilemedi. Sıralı takip başlatılıyor...")
                    await self.seq_download(base, start, end, save_path, pdf, del_img, log, stop)
                    return

        os.makedirs(save_path, exist_ok=True)
        sem = asyncio.Semaphore(threads)
        conn = aiohttp.TCPConnector(limit=threads*5)
        
        async with aiohttp.ClientSession(connector=conn, headers=self.headers, cookies=self.cookies) as session:
            tasks = [self.process_chap(session, sem, n, u, save_path, pdf, del_img, log, i) for i, (n, u) in enumerate(queue)]
            await asyncio.gather(*tasks)
        prog(1.0, "Bitti")

    async def process_chap(self, session, sem, name, url, path, pdf, del_img, log, idx):
        await asyncio.sleep(idx * 0.5)
        async with sem:
            if log: log(f"📥 {name} analiz...")
            try:
                await asyncio.sleep(random.uniform(0.5, 1.5))
                imgs, _ = self.analyze_url(url)
                folder = os.path.join(path, f"Bolum_{name}")
                os.makedirs(folder, exist_ok=True)
                tasks = []
                h = self.headers.copy(); h['Referer'] = url
                for i, u in enumerate(imgs):
                    ext = os.path.splitext(urlparse(u).path)[1] or ".jpg"
                    tasks.append(self.dl_img(session, u, os.path.join(folder, f"{i:03d}{ext}"), h))
                await asyncio.gather(*tasks)
                log(f"✅ {name} indi.")
                if pdf: self.wordpress.convert_to_pdf(folder, name, path, del_img, log)
            except Exception as e: 
                if "Desteklenmeyen" in str(e): log(f"⚠️ {name} atlandı (Boş/Desteklenmiyor).")
                else: log(f"❌ {name}: {e}")

    async def dl_img(self, s, u, p, h):
        try:
            async with s.get(u, headers=h) as r:
                if r.status==200: 
                    d = await r.read()
                    async with aiofiles.open(p, 'wb') as f: await f.write(d)
        except: pass

    async def seq_download(self, url, start, end, path, pdf, del_img, log, stop):
        curr, chap = url, start
        conn = aiohttp.TCPConnector(limit=10)
        async with aiohttp.ClientSession(connector=conn, headers=self.headers, cookies=self.cookies) as s:
            while chap <= end and not stop.is_set():
                log(f"📥 [Sıralı] Bölüm {chap}...")
                try:
                    imgs, next_url = self.analyze_url(curr)
                    folder = os.path.join(path, f"Bolum_{chap}")
                    os.makedirs(folder, exist_ok=True)
                    tasks = []
                    h = self.headers.copy(); h['Referer'] = curr
                    for i, u in enumerate(imgs):
                        ext = os.path.splitext(urlparse(u).path)[1] or ".jpg"
                        tasks.append(self.dl_img(s, u, os.path.join(folder, f"{i:03d}{ext}"), h))
                    await asyncio.gather(*tasks)
                    
                    if pdf: self.wordpress.convert_to_pdf(folder, chap, path, del_img, log)
                    log(f"✅ {chap} bitti.")
                    
                    if chap == end or not next_url: break
                    curr = next_url; chap += 1
                    await asyncio.sleep(3)
                except Exception as e:
                    log(f"❌ {chap}: {e}"); break