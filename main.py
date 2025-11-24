import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from code.ui import TMangaApp
except ImportError as e:
    print(f"Kritik Hata: {e}")
    print("Lütfen 'pip install -r requirements.txt' komutunu çalıştırın.")
    sys.exit(1)

if __name__ == "__main__":
    app = TMangaApp()
    app.run()