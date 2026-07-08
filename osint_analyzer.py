import os
import requests
from PIL import Image
from PIL.ExifTags import TAGS
from io import BytesIO

def print_report(exif_data):
    print("\n" + "="*50)
    print("          OSINT IMAGE ANALYSIS REPORT          ")
    print("="*50)
    for tag_id, value in exif_data.items():
        tag_name = TAGS.get(tag_id, tag_id)
        if tag_name in ['Make', 'Model', 'DateTime', 'Software', 'Artist', 'Copyright']:
            print(f"[+] {tag_name}: {value}")

def analyze_online_image(image_url):
    try:
        print("[*] Connecting to server and fetching image...")
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(image_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"[-] Failed to fetch image. Status code: {response.status_code}")
            return

        image = Image.open(BytesIO(response.content))
        exif_data = image._getexif()
        
        if not exif_data:
            print("[+] Image fetched successfully, but it is CLEAN (No EXIF data found).")
            return

        print_report(exif_data)
    except Exception as e:
        print(f"[-] OSINT Analysis failed due to bug: {e}")

def analyze_local_image(file_path):
    try:
        if not os.path.exists(file_path):
            print(f"[-] Error: File '{file_path}' not found!")
            return
            
        image = Image.open(file_path)
        exif_data = image._getexif()
        
        if not exif_data:
            print("[+] Image loaded, but it is CLEAN (No EXIF data found).")
            return

        print_report(exif_data)
    except Exception as e:
        print(f"[-] Local Analysis failed due to bug: {e}")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("            AG8030 OSINT IMAGE ANALYZER        ")
    print("="*50)
    print("[1] Analyze via Online Image URL")
    print("[2] Analyze via Local File Path")
    print("="*50)
    
    mode = input("[+] Select mode (1-2): ")
    if mode == '1':
        user_url = input("[+] Enter/Paste the online image URL: ")
        analyze_online_image(user_url)
    elif mode == '2':
        user_path = input("[+] Enter/Paste local image name (e.g. test_image.jpg): ")
        analyze_local_image(user_path)
    else:
        print("[-] Invalid selection.")
