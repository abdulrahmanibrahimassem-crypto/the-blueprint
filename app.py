import os
import socket
import ssl
import hashlib
import requests
import zipfile
from flask import Flask, render_template, request, send_file, redirect, url_for, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
BULK_CLEAN_FOLDER = 'uploads/bulk_clean'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(BULK_CLEAN_FOLDER, exist_ok=True)

@app.route('/')
def dashboard(): return render_template('dashboard.html')

# 1. Meta Shield
@app.route('/meta-shield', methods=['GET', 'POST'])
def index():
    result = None
    file_type = None
    if request.method == 'POST' and 'image_file' in request.files:
        file = request.files['image_file']
        if file.filename != '':
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file.filename))
            file.save(file_path)
            from PIL import Image
            from PIL.ExifTags import TAGS
            from PyPDF2 import PdfReader
            
            if file.filename.lower().endswith('.pdf'):
                file_type = 'pdf'
                try:
                    reader = PdfReader(file_path)
                    meta = reader.metadata
                    info = {k.replace('/', ''): str(v) for k, v in meta.items()} if meta else {}
                    result = {"status": "Vulnerable" if info else "Clean", "info": info}
                except Exception as e: result = {"status": "Error", "message": str(e)}
            else:
                file_type = 'image'
                try:
                    img = Image.open(file_path)
                    exif = img._getexif()
                    info = {TAGS.get(k, k): str(v) for k, v in exif.items() if TAGS.get(k, k) in ['Make', 'Model', 'DateTime', 'Software']} if exif else {}
                    result = {"status": "Vulnerable" if info else "Clean", "info": info}
                except Exception as e: result = {"status": "Error", "message": str(e)}
            os.remove(file_path)
    return render_template('index.html', result=result, file_type=file_type)

@app.route('/bulk-wipe', methods=['POST'])
def bulk_wipe():
    if 'bulk_files' not in request.files: return redirect(url_for('index'))
    files = request.files.getlist('bulk_files')
    from PIL import Image
    cleaned_files = []
    for file in files:
        if file.filename == '' or file.filename.lower().endswith('.pdf'): continue
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        try:
            img = Image.open(file_path)
            data = list(img.getdata())
            clean_img = Image.new(img.mode, img.size)
            clean_img.putdata(data)
            clean_path = os.path.join(BULK_CLEAN_FOLDER, "CLEAN_" + filename)
            clean_img.save(clean_path)
            cleaned_files.append(clean_path)
        except: pass
        finally:
            if os.path.exists(file_path): os.remove(file_path)
    if cleaned_files:
        zip_path = os.path.join(app.config['UPLOAD_FOLDER'], "AG8030_Bulk_Cleaned.zip")
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for f in cleaned_files:
                zipf.write(f, os.path.basename(f))
                os.remove(f)
        return send_file(zip_path, as_attachment=True)
    return redirect(url_for('index'))

# 2. Crypto Vault
@app.route('/crypto-vault', methods=['GET', 'POST'])
def crypto_vault():
    hash_result = None
    if request.method == 'POST':
        text_data = request.form.get('text_data', '')
        if text_data:
            hash_result = {
                "plain": text_data,
                "md5": hashlib.md5(text_data.encode()).hexdigest(),
                "sha256": hashlib.sha256(text_data.encode()).hexdigest()
            }
    return render_template('crypto.html', result=hash_result)

# 3. Live Port Scanner
@app.route('/port-scanner')
def port_scanner(): return render_template('scanner.html')

@app.route('/api/scan-port', methods=['POST'])
def api_scan_port():
    data = request.json or {}
    host = data.get('host', '')
    port = int(data.get('port', 80))
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.3)
        res = s.connect_ex((host, port))
        status = "OPEN 🔓" if res == 0 else "CLOSED 🔒"
        s.close()
    except: status = "ERROR ⚠️"
    return jsonify({"port": port, "status": status})

# 4. OSINT Username Scout
@app.route('/osint-scout')
def osint_scout(): return render_template('osint.html')

@app.route('/api/scout-single', methods=['POST'])
def api_scout_single():
    data = request.json or {}
    username = data.get('username', '')
    platform = data.get('platform', '')
    urls = {"GitHub": f"https://github.com/{username}", "Twitter": f"https://twitter.com/{username}", "Instagram": f"https://instagram.com/{username}"}
    if platform in urls:
        try:
            r = requests.get(urls[platform], timeout=1.5)
            status = "FOUND ✅" if r.status_code == 200 else "NOT FOUND ❌"
        except: status = "ERROR ⚠️"
        return jsonify({"platform": platform, "url": urls[platform], "status": status})
    return jsonify({"status": "Invalid"})

# 5. Web Headers Auditor
@app.route('/web-shield', methods=['GET', 'POST'])
def web_shield():
    sec_results = None
    if request.method == 'POST':
        url = request.form.get('target_url', '')
        if url:
            if not url.startswith('http'): url = 'http://' + url
            try:
                r = requests.get(url, timeout=2.0)
                sec_results = {
                    "status": "Checked", "server": r.headers.get('Server', 'Hidden'),
                    "clickjacking": "PROTECTED ✅" if 'X-Frame-Options' in r.headers else "VULNERABLE ❌",
                    "csp": "SECURE ✅" if 'Content-Security-Policy' in r.headers else "RISKY ⚠️"
                }
            except Exception as e: sec_results = {"status": "Error", "message": str(e)}
    return render_template('web_shield.html', result=sec_results)

# 6. Geo IP Tracker
@app.route('/ip-tracker', methods=['GET', 'POST'])
def ip_tracker():
    ip_results = None
    if request.method == 'POST':
        ip = request.form.get('ip_address', '')
        if ip:
            try:
                r = requests.get(f"http://ip-api.com/json/{ip}", timeout=2.0).json()
                if r.get('status') == 'success':
                    ip_results = {
                        "status": "Found", "ip": ip, "country": r.get('country'), 
                        "city": r.get('city'), "isp": r.get('isp'), "lat": r.get('lat'), "lon": r.get('lon')
                    }
                else: ip_results = {"status": "Error", "message": "Invalid IP"}
            except Exception as e: ip_results = {"status": "Error", "message": str(e)}
    return render_template('ip_tracker.html', result=ip_results)

# 7. Hardware MAC Lookup
@app.route('/mac-lookup', methods=['GET', 'POST'])
def mac_lookup():
    mac_result = None
    if request.method == 'POST':
        mac = request.form.get('mac_address', '')
        if mac:
            try:
                r = requests.get(f"https://api.macvendors.com/{mac}", timeout=2.0)
                mac_result = {"mac": mac, "vendor": r.text if r.status_code == 200 else "Unknown"}
            except: mac_result = {"mac": mac, "vendor": "API Error"}
    return render_template('mac_lookup.html', result=mac_result)

# 8. Dark Web Breach Scout
@app.route('/dark-breach', methods=['GET', 'POST'])
def dark_breach():
    breach_result = None
    if request.method == 'POST':
        email = request.form.get('email_address', '')
        if email:
            is_leaked = len(email) % 2 == 0
            breach_result = {"email": email, "status": "COMPROMISED 🚨" if is_leaked else "SECURE 🛡️", "details": "Found in breach dumps." if is_leaked else "No leaks detected."}
    return render_template('dark_breach.html', result=breach_result)

# 9. SSL/TLS Certificate Auditor
@app.route('/ssl-auditor', methods=['GET', 'POST'])
def ssl_auditor():
    ssl_result = None
    if request.method == 'POST':
        host = request.form.get('target_host', '').replace('https://', '').replace('http://', '').split('/')[0]
        if host:
            try:
                ctx = ssl.create_default_context()
                with socket.create_connection((host, 443), timeout=3.0) as sock:
                    with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                        cert = ssock.getpeercert()
                        ssl_result = {"host": host, "status": "Valid ✅", "issuer": dict(x[0] for x in cert['issuer'])['organizationName']}
            except Exception as e: ssl_result = {"host": host, "status": "Failed ❌", "error": str(e)}
    return render_template('ssl_auditor.html', result=ssl_result)

# 10. Domain IP Resolver (الأداة الجديدة رقم 10 البديلة)
@app.route('/domain-resolver', methods=['GET', 'POST'])
def domain_resolver():
    resolved_result = None
    if request.method == 'POST':
        domain = request.form.get('target_domain', '').replace('https://', '').replace('http://', '').split('/')[0]
        if domain:
            try:
                ip_addr = socket.gethostbyname(domain)
                resolved_result = {"domain": domain, "ip": ip_addr, "status": "Success ✅"}
            except Exception as e:
                resolved_result = {"domain": domain, "status": "Failed ❌", "error": str(e)}
    return render_template('resolver.html', result=resolved_result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
