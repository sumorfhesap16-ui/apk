from flask import Flask, request, render_template_string, send_file
import os
from urllib.parse import urlparse, parse_qs
try:
    from gpapi.googleplay import GooglePlayAPI
except ImportError:
    print("UYARI: gpapi kütüphanesi bulunamadı. Lütfen terminalde 'pip install gpapi' çalıştır.")

app = Flask(__name__)

# İstediğin gibi bilgileri doğrudan gömdüm.
EMAIL = "tikmeh111@gmail.com"
PASSWORD = "mavon12345678910"

# APK'ların birikeceği klasör
DOWNLOAD_DIR = "apk_havuzu"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sıfırdan APK Motoru</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-950 text-gray-100 min-h-screen flex items-center justify-center p-4">
    <div class="bg-gray-900 border border-gray-800 p-8 rounded-2xl shadow-2xl w-full max-w-lg">
        <h1 class="text-3xl font-bold mb-2 text-red-500">Kendi APK Motorumuz</h1>
        <p class="text-gray-400 mb-6 text-sm">Google sunucularına direkt bağlanır.</p>
        
        <form action="/indir" method="POST" class="space-y-4">
            <input type="text" name="link" required placeholder="Google Play linkini buraya yapıştır..." 
                   class="w-full p-4 bg-gray-800 border border-gray-700 rounded-xl focus:ring-2 focus:ring-red-500 outline-none transition text-white">
            
            <button type="submit" class="w-full bg-red-600 hover:bg-red-700 font-bold py-4 rounded-xl transition duration-300 transform active:scale-95 shadow-lg text-white">
                İndirmeyi Başlat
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
        # Linki parçala ve id'yi al
        parsed_url = urlparse(link)
        package_name = parse_qs(parsed_url.query).get('id', [None])[0]
        
        if not package_name:
            return "Kanka düzgün bir Google Play linki girmedin.", 400

        # Google Play API'ye giriş
        api = GooglePlayAPI(locale="tr_TR", timezone="UTC")
        api.login(EMAIL, PASSWORD)
        
        # Hataları önlemek için uygulamanın güncel sürüm kodunu çekiyoruz
        app_details = api.details(package_name)
        
        # gpapi veri yapısından versionCode'u ayıklama
        try:
            doc_v2 = app_details.get('docV2', {})
            details = doc_v2.get('details', {}).get('appDetails', {})
            version_code = details.get('versionCode')
        except AttributeError:
            return "Uygulama verisi okunamadı.", 500

        if not version_code:
            return "Bu uygulamanın sürüm kodu Google sunucularında bulunamadı.", 404
        
        # Sürüm koduyla indirme isteği at
        download_data = api.download(package_name, version_code)
        
        # Dosyayı sunucuya yaz
        apk_path = os.path.join(DOWNLOAD_DIR, f"{package_name}.apk")
        with open(apk_path, "wb") as f:
            # Gelen veriyi parça parça yazıyoruz ki RAM şişmesin
            for chunk in download_data.get('file').get('data'):
                f.write(chunk)
                
        # Dosyayı tarayıcıya yolla
        return send_file(apk_path, as_attachment=True, download_name=f"{package_name}.apk")

    except Exception as e:
        return f"Sistemde hata patladı kanka: {str(e)} <br><br> Not: Google girişi engellediyse (Auth Error), o hesaba web'den girip güvenlik ayarlarını kontrol etmen gerek.", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
 
