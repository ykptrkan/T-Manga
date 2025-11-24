import customtkinter as ctk
from tkinter import messagebox, filedialog
import threading
import asyncio
import os
import time
from .backend import TMangaBackend

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- TOOLTIP (BİLGİ KUTUCUĞU) ---
class ToolTip(object):
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.widget.bind("<Enter>", self.showtip)
        self.widget.bind("<Leave>", self.hidetip)

    def showtip(self, event=None):
        if self.tipwindow or not self.text: return
        x = self.widget.winfo_pointerx() + 10
        y = self.widget.winfo_pointery() + 10
        self.tipwindow = tw = ctk.CTkToplevel(self.widget)
        tw.wm_overrideredirect(1)
        tw.wm_geometry("+%d+%d" % (x, y))
        tw.attributes('-topmost', True) 
        frame = ctk.CTkFrame(tw, fg_color="#1a1a1a", corner_radius=5, border_width=1, border_color="#505050")
        frame.pack()
        ctk.CTkLabel(frame, text=self.text, justify='left', text_color="#e0e0e0", width=250, wraplength=240, font=("Arial", 11)).pack(padx=10, pady=5)

    def hidetip(self, event=None):
        if self.tipwindow: self.tipwindow.destroy(); self.tipwindow = None

class TMangaApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("T-Manga")
        # Daha kompakt bir pencere boyutu
        self.root.geometry("600x700")
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(current_dir)
        try: self.root.iconbitmap(os.path.join(self.project_root, "static", "T-Manga.ico"))
        except: pass
        
        self.backend = TMangaBackend()
        self.is_downloading = False
        self.stop_event = threading.Event()
        self.setup_ui()

    def create_info_icon(self, parent, tooltip_text):
        info_label = ctk.CTkLabel(parent, text="ⓘ", font=("Arial", 14), cursor="hand2", text_color="#3B8ED0")
        info_label.pack(side="right", padx=5)
        ToolTip(info_label, tooltip_text)

    def setup_ui(self):
        # Ana Grid
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        # 1. BAŞLIK (Header)
        header = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20,10))
        ctk.CTkLabel(header, text="T-MANGA", font=("Impact", 32)).pack()
        ctk.CTkLabel(header, text="Evrensel Manga İndirici", font=("Arial", 12), text_color="gray").pack()

        # 2. SEKMELİ YAPI (Tab View)
        self.tab_view = ctk.CTkTabview(self.root)
        self.tab_view.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # Sekmeleri Oluştur
        self.tab_indir = self.tab_view.add("🚀 İndirme Merkezi")
        self.tab_log = self.tab_view.add("📋 İşlem Kayıtları (Log)")
        
        # --- SEKME 1: İNDİRME MERKEZİ ---
        self.setup_download_tab()
        
        # --- SEKME 2: LOGLAR ---
        self.setup_log_tab()

        # 3. ALT BİLGİ (Footer)
        footer = ctk.CTkFrame(self.root, height=40, corner_radius=0)
        footer.grid(row=2, column=0, sticky="ew")
        
        self.status_lbl = ctk.CTkLabel(footer, text="Hazır", font=("Arial", 12))
        self.status_lbl.pack(side="left", padx=20, pady=5)
        
        self.progress = ctk.CTkProgressBar(footer, height=10)
        self.progress.pack(side="right", padx=20, pady=10, fill="x", expand=True)
        self.progress.set(0)

    def setup_download_tab(self):
        """Ana İndirme Arayüzü"""
        frame = self.tab_indir
        frame.grid_columnconfigure(0, weight=1)
        
        # URL Alanı
        url_box = ctk.CTkFrame(frame, fg_color="transparent")
        url_box.pack(fill="x", pady=10)
        
        lbl_frame = ctk.CTkFrame(url_box, fg_color="transparent")
        lbl_frame.pack(fill="x")
        ctk.CTkLabel(lbl_frame, text="Manga Linki", font=("Arial", 13, "bold")).pack(side="left")
        self.create_info_icon(lbl_frame, "Tek link veya noktalı virgül (;) ile ayrılmış çoklu linkler.")
        
        self.url_entry = ctk.CTkEntry(url_box, placeholder_text="https://site.com/manga/bolum-1", height=35)
        self.url_entry.pack(fill="x", pady=5)
        
        # Analiz Butonu (Küçük)
        self.analyze_btn = ctk.CTkButton(url_box, text="Bağlantıyı Analiz Et", command=self.start_analysis, fg_color="#4a4a4a", hover_color="#333333")
        self.analyze_btn.pack(fill="x")

        # Ayarlar Kutusu (Gruplanmış)
        settings_box = ctk.CTkFrame(frame)
        settings_box.pack(fill="x", pady=10, ipady=5)
        
        # Bölüm Aralığı
        range_row = ctk.CTkFrame(settings_box, fg_color="transparent")
        range_row.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(range_row, text="Bölüm Aralığı:", width=100, anchor="w").pack(side="left")
        self.start_chapter = ctk.CTkEntry(range_row, width=60, placeholder_text="Baş")
        self.start_chapter.pack(side="left", padx=5)
        ctk.CTkLabel(range_row, text="-").pack(side="left")
        self.end_chapter = ctk.CTkEntry(range_row, width=60, placeholder_text="Son")
        self.end_chapter.pack(side="left", padx=5)
        self.create_info_icon(range_row, "Sadece tek link modunda çalışır. Çoklu link listesinde devre dışıdır.")

        # Hız Slider
        speed_row = ctk.CTkFrame(settings_box, fg_color="transparent")
        speed_row.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(speed_row, text="İndirme Hızı:", width=100, anchor="w").pack(side="left")
        self.thread_val = ctk.IntVar(value=5)
        self.thread_slider = ctk.CTkSlider(speed_row, from_=1, to=20, number_of_steps=19, variable=self.thread_val)
        self.thread_slider.pack(side="left", fill="x", expand=True, padx=5)
        self.thread_label = ctk.CTkLabel(speed_row, textvariable=self.thread_val, width=20)
        self.thread_label.pack(side="right")

        # Cookie
        cookie_row = ctk.CTkFrame(settings_box, fg_color="transparent")
        cookie_row.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(cookie_row, text="Cookie:", width=100, anchor="w").pack(side="left")
        self.cookie_entry = ctk.CTkEntry(cookie_row, placeholder_text="Opsiyonel (403 Çözümü)")
        self.cookie_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.create_info_icon(cookie_row, "Korumalı siteler için tarayıcıdan alınan Cookie (Oturum Anahtarı).")

        # Klasör Seçimi
        path_row = ctk.CTkFrame(frame, fg_color="transparent")
        path_row.pack(fill="x", pady=5)
        default_path = os.path.join(self.project_root, "Downloads")
        self.path_var = ctk.StringVar(value=default_path)
        
        ctk.CTkButton(path_row, text="📂", width=40, command=self.select_folder, fg_color="#555").pack(side="left")
        ctk.CTkLabel(path_row, textvariable=self.path_var, font=("Arial", 11), text_color="gray", anchor="w").pack(side="left", padx=10, fill="x")

        # Seçenekler (Checkboxes)
        check_row = ctk.CTkFrame(frame, fg_color="transparent")
        check_row.pack(fill="x", pady=5)
        self.pdf_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(check_row, text="PDF Yap", variable=self.pdf_var).pack(side="left", padx=10)
        self.del_img_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(check_row, text="Temizle", variable=self.del_img_var).pack(side="left", padx=10)

        # BAŞLAT BUTONU
        self.start_btn = ctk.CTkButton(frame, text="🚀 İNDİRMEYİ BAŞLAT", command=self.toggle_download, height=50, font=("Arial", 16, "bold"), fg_color="green", hover_color="darkgreen")
        self.start_btn.pack(fill="x", pady=20, side="bottom")

    def setup_log_tab(self):
        """Log Görüntüleme Alanı"""
        frame = self.tab_log
        
        # Log Kutusu
        self.log_box = ctk.CTkTextbox(frame, font=("Consolas", 12), state="disabled", wrap="word")
        self.log_box.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Temizle Butonu
        ctk.CTkButton(frame, text="Temizle", command=self.clear_log, height=25, fg_color="#444").pack(fill="x", padx=5, pady=5)

    def clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def log(self, message):
        """Log sekmesine yaz, hata varsa oraya odakla"""
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        
        # Eğer hata mesajıysa ve kullanıcı "İndir" sekmesindeyse, durum çubuğunda da göster
        if "Hata" in message or "❌" in message:
            self.status_lbl.configure(text=f"Hata: {message[:30]}...", text_color="#ff5555")

    def update_progress(self, val, text=None):
        self.progress.set(val)
        if text: 
            self.status_lbl.configure(text=text, text_color="white")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder: self.path_var.set(folder)

    def start_analysis(self):
        raw_input = self.url_entry.get()
        user_cookie = self.cookie_entry.get().strip()
        if not raw_input: return messagebox.showerror("Hata", "Link girin!")
        url = raw_input.split(';')[0].strip()
        
        def run():
            self.analyze_btn.configure(state="disabled", text="Analiz Ediliyor...")
            self.log(f"🔍 Analiz Başlatıldı: {url}")
            try:
                images, _ = self.backend.analyze_url(url, user_cookie)
                if images: 
                    self.log(f"✅ Başarılı! {len(images)} sayfa bulundu.")
                    self.status_lbl.configure(text=f"Analiz Başarılı: {len(images)} sayfa", text_color="#55ff55")
                else: 
                    self.log("⚠️ Sayfa boş veya korumalı.")
            except Exception as e: 
                self.log(f"❌ Analiz Hatası: {e}")
                # Hata olunca Log sekmesine geçmeyi teklif edebiliriz ama şimdilik sadece status
                self.status_lbl.configure(text="Analiz Hatası! Loglara bakın.", text_color="#ff5555")
            finally: 
                self.analyze_btn.configure(state="normal", text="Bağlantıyı Analiz Et")
        threading.Thread(target=run, daemon=True).start()

    def toggle_download(self):
        if self.is_downloading:
            self.stop_event.set()
            self.is_downloading = False
            self.start_btn.configure(text="🚀 İNDİRMEYİ BAŞLAT", fg_color="green")
            self.log("🛑 İşlem kullanıcı tarafından durduruldu.")
        else:
            raw_input = self.url_entry.get()
            user_cookie = self.cookie_entry.get().strip()
            max_threads = self.thread_val.get()
            url_list = [u.strip() for u in raw_input.split(";") if u.strip()] if ";" in raw_input else [raw_input.strip()]
            
            start, end = 1, 1
            if len(url_list) == 1:
                try:
                    if self.start_chapter.get(): start = int(self.start_chapter.get())
                    if self.end_chapter.get(): end = int(self.end_chapter.get())
                except: return messagebox.showerror("Hata", "Bölüm numarası sayı olmalıdır.")

            self.is_downloading = True
            self.stop_event.clear()
            self.start_btn.configure(text="⏹️ DURDUR", fg_color="red")
            
            # Log sekmesine otomatik geçiş yapmasın, kullanıcı isterse baksın.
            # self.tab_view.set("📋 Loglar") 
            
            threading.Thread(target=self.run_download, args=(url_list, start, end, user_cookie, max_threads), daemon=True).start()

    def run_download(self, url_list, start, end, user_cookie, max_threads):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(self.backend.download_manager(
                url_list=url_list, 
                start=start, 
                end=end, 
                save_path=self.path_var.get(),
                pdf=self.pdf_var.get(), 
                del_img=self.del_img_var.get(),
                cookie=user_cookie, 
                threads=max_threads,
                log=self.log, 
                prog=self.update_progress, 
                stop=self.stop_event
            ))
        except Exception as e:
            self.log(f"💥 Kritik Program Hatası: {e}")
        finally:
            loop.close()
            self.is_downloading = False
            self.start_btn.configure(text="🚀 İNDİRMEYİ BAŞLAT", fg_color="green")

    def run(self):
        self.root.mainloop()