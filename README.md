# 🏴‍☠️ T-Manga
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Stable-orange)

**T-Manga**, modern web teknolojilerini (WordPress/Madara ve Next.js) kullanan manga sitelerinden içerik indirmek, PDF'e dönüştürmek ve arşivlemek için geliştirilmiş, yüksek performanslı ve modüler bir Python uygulamasıdır.



![T-Manga](static/T-Manga.ico)

## 🌟 Özellikler

* **🚀 Akıllı Altyapı Tespiti:**
    * **WordPress / Madara:** Site ismine bakmaksızın `wp-content` ve `reading-content` yapısını otomatik tanır.
    * **Next.js / API:** Modern sitelerin gizli JSON verilerini ve API uçlarını kazır.
* **⚡ Asenkron & Paralel İndirme:** `aiohttp` ve `asyncio` teknolojisi ile aynı anda çok sayıda bölümü (veya tek bölümü) ışık hızında indirir.
* **🛡️ Gelişmiş Koruma Aşımı:**
    * **TLS Fingerprinting:** `curl_cffi` kütüphanesi ile gerçek bir Chrome tarayıcısı gibi davranarak Cloudflare korumalarını aşar.
    * **Cookie Desteği:** Yüksek korumalı siteler için manuel Cookie girişi sağlar.
* **🧹 Temiz İndirme:**
    * **Akıllı Filtreleme:** Sayfalardaki logo, banner, reklam ve gereksiz arayüz görsellerini (thumbnail) otomatik olarak eler. Sadece manga sayfalarını indirir.
* **📄 PDF Dönüştürücü:** İndirilen bölümleri otomatik olarak tek bir PDF dosyası haline getirir.
* **🎨 Modern Arayüz:** Kullanıcı dostu, sekmeli ve bilgi kutucuklu (tooltip) şık bir arayüz sunar.

## 📂 Proje Mimarisi

Proje, **Single Responsibility Principle (Tek Sorumluluk Prensibi)** gözetilerek, sadece modern ve stabil altyapıları destekleyecek şekilde tasarlanmıştır:
```text
code/
├── ui.py                 # Modern Arayüz (CustomTkinter)
├── backend.py            # İndirme Yöneticisi (Orkestra Şefi)
└── handlers/             # Teknoloji İşleyicileri (Uzmanlar)
    ├── base.py           # Temel Sınıf (Ortak fonksiyonlar)
    ├── wordpress.py      # WordPress/Madara temaları için işleyici
    └── api.py            # Next.js ve JSON API'ler için işleyici
```

## 🔧 Kurulum

### 1. Projeyi İndirin:
```bash
git clone [https://github.com/ykptrkan/T-Manga.git](https://github.com/ykptrkan/T-Manga.git)
cd T-Manga
```

### 2. Sanal Ortam (venv) Oluşturun (Önerilen):
```bash
python -m venv venv
# Windows için aktifleştirme:
.\venv\Scripts\activate
# Mac/Linux için aktifleştirme:
source venv/bin/activate
```

### 3. Gereksinimleri Yükleyin:
```bash
pip install -r requirements.txt
```

## 🎮 Kullanım

Uygulamayı başlatmak için terminale şu komutu yazın:
```bash
python main.py
```

### Arayüz Rehberi

1. **Link:** İndirmek istediğiniz manganın **herhangi bir bölümünün** linkini yapıştırın.
   * **Toplu İndirme:** Birden fazla linki aralarına `;` (noktalı virgül) koyarak yapıştırabilirsiniz.

2. **Analiz Et:** Butona basın. Program sitenin altyapısını (WP veya API) otomatik algılar.

3. **Aralık:** (Sadece tek link için) Başlangıç ve Bitiş bölüm numaralarını girin (Örn: 10 - 20).

4. **Hız:** Eş zamanlı indirilecek bölüm sayısını seçin.

5. **Başlat:** İndirme işlemini başlatın.

## 🍪 403 Hatası ve Cookie Kullanımı

Bazı siteler Cloudflare veya özel güvenlik önlemleri kullanır. Eğer log ekranında **"403 Erişim Engeli"** hatası alırsanız:

1. Tarayıcınızdan (Chrome/Edge) o siteye girin.
2. `F12` tuşuna basıp Geliştirici Araçlarını açın.
3. **Network (Ağ)** sekmesine gelin ve sayfayı yenileyin (F5).
4. Listede en üstteki (HTML/Doc) dosyaya tıklayın.
5. Sağdaki panelden **Request Headers (İstek Başlıkları)** altındaki **Cookie** değerinin tamamını kopyalayın.
6. T-Manga'daki **"Cookie"** kutusuna yapıştırıp tekrar deneyin.

## 🤝 Katkıda Bulunma

Bu proje açık kaynaklıdır. Hataları düzeltmek veya yeni modern altyapı destekleri eklemek için Pull Request göndermekten çekinmeyin.

## 📄 Lisans

Bu proje [MIT Lisansı](https://opensource.org/licenses/MIT) ile lisanslanmıştır.
## ⚠️ Yasal Uyarı

Bu proje eğitim ve kişisel kullanım amaçlı geliştirilmiştir. Telif hakkıyla korunan içeriklerin izinsiz indirilmesi ve dağıtılması, ilgili platformların hizmet şartlarına aykırı olabilir. Tüm sorumluluk kullanıcıya aittir.

---


**Geliştirici:** [Yakup "ykptrkan" TÜRKAN]