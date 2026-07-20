from flask import Flask, request, render_template_string, send_file
import os
from urllib.parse import urlparse, parse_qs
# gpapi kütüphanesi Google Play'e doğrudan, aracısız bağlanmayı sağlar.
# Kurmak için: pip install gpapi
try:
    from gpapi.googleplay import GooglePlayAPI
except ImportError:
    print("UYARI: gpapi kütüphanesi bulunamadı. Lütfen 'pip install gpapi' komutunu çalıştırın.")

app = Flask(__name__)

# --- GÜVENLİK AYARLARI ---
# BU BİLGİLERİ SADECE KENDİ SUNUCUNDA/BİLGİSAYARINDA GİR.
# Güvenliğin için ana şifreni değil, Google hesabından "Uygulama Şifreleri" (App Passwords) oluşturup kullanman tavsiye edilir.
EMAIL = "tikmeh111@gmail.com" 
PASSWORD = "mavon12345678910" 

# İndirilen APK'ların tutulacağı klasör
DOWNLOAD_DIR = "apk_havuzu"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Arayüz Şablonu (Tailwind CSS)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tengri APK Motoru</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { background-color: #0f172a; }
    </style>
</head>
<body class="text-gray-100 min-h-screen flex items-center justify-center p-4">
    <div class="bg-gray-800 border border-gray-700 p-8 rounded-2xl shadow-2xl w-full max-w-lg">
        <div class="flex items-center space-x-3 mb-6">
            <div class="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
            <h1 class="text-3xl font-bold text-red-500 tracking-wider">Tengri APK Motoru</h1>
        </div>
        <p class="text-gray-400 mb-8 text-sm">Hiçbir aracı yok. Doğrudan Google Play sunucularına bağlanır ve orijinal dosyayı sunucuna çeker.</p>
        
        <form action="/indir" method="POST" class="space-y-4">
            <input type="text" name="link" required placeholder="Google Play linki (https://play.google.com/...)" 
                   class="w-full p-4 bg-gray-900 border border-gray-600 rounded-xl text-white placeholder-gray-500 focus:ring-2 focus:ring-red-500 outline-none transition">
            
            <button type="submit" class="w-full bg-red-600 hover:bg-red-700 font-bold py-4 rounded-xl transition duration-300 transform active:scale-95 shadow-lg text-white">
                Sisteme Çek ve İndir
            </button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/indir', methods=['POST'])
def indir():
    link = request.form.get('link')
    try:
        # 1. URL'den uygulamanın kimliğini (Package ID) ayıkla
        parsed_url = urlparse(link)
        package_name = parse_qs(parsed_url.query).get('id', [None])[0]
        
        if not package_name:
            return "Hata: Geçerli bir Google Play linki değil.", 400

        # 2. Google Play API İstemcisini Başlat (Aracısız)
        api = GooglePlayAPI(locale="tr_TR", timezone="UTC")
        
        # Google'a giriş yap (Bu işlem sunucuyu bir Android cihazı gibi gösterir)
        api.login(EMAIL, PASSWORD)
        
        # 3. İndirme URL'sini al ve dosyayı çek
        download_data = api.download(package_name)
        
        # 4. Dosyayı sunucuya (kendi sistemine) kaydet
        apk_path = os.path.join(DOWNLOAD_DIR, f"{package_name}.apk")
        with open(apk_path, "wb") as f:
            for chunk in download_data.get('file').get('data'):
                f.write(chunk)
                
        # 5. Sunucuya inen dosyayı kullanıcıya (tarayıcıya) gönder
        return send_file(apk_path, as_attachment=True, download_name=f"{package_name}.apk")

    except Exception as e:
        return f"""
        <div style='background:#0f172a; color:white; padding:20px; font-family:sans-serif;'>
            <h2 style='color:#ef4444;'>Bağlantı veya İndirme Hatası</h2>
            <p>Detay: {str(e)}</p>
            <br>
            <small>Not: Google bazen düz şifre girişlerini engeller. Google hesabınızdan 'Uygulama Şifresi' alarak denemeniz gerekebilir.</small>
            <br><br>
            <a href='/' style='color:#3b82f6;'>Geri Dön</a>
        </div>
        """, 500

if __name__ == '__main__':
    # Flask sunucusunu başlat
    app.run(host='0.0.0.0', port=5000, debug=True)
