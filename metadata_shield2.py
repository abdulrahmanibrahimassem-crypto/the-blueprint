from PIL import Image
from PIL.ExifTags import TAGS

def convert_to_degrees(value):
    try:
        # Convert the GPS coordinates to float degrees
        d = float(value[0])
        m = float(value[1])
        s = float(value[2])
        return d + (m / 60.0) + (s / 3600.0)
    except:
        return None

def extract_metadata_v2(image_path):
    try:
        image = Image.open(image_path)
        exif_data = image._getexif()
        
        if not exif_data:
            print("[+] Image is clean. No hidden Meta Data found!")
            return

        print(f"\n--- [Analyzing Meta Data v2 for: {image_path}] ---")
        
        gps_info = {}
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            # Print basic device info
            if tag_name in ['Make', 'Model', 'DateTime', 'Software']:
                print(f"[*] {tag_name}: {value}")
                
            # Check if there is GPS info
            if tag_name == 'GPSInfo':
                gps_info = value

        # If GPS info exists, extract Latitude and Longitude
        if gps_info:
            print("\n--- [GPS Location Detected!] ---")
            # 2 is Latitude, 4 is Longitude, 1 is LatRef, 3 is LonRef
            lat = convert_to_degrees(gps_info.get(2))
            lon = convert_to_degrees(gps_info.get(4))
            
            lat_ref = gps_info.get(1)
            lon_ref = gps_info.get(3)
            
            if lat and lon:
                # Adjust sign based on Direction (S and W are negative)
                if lat_ref == 'S': lat = -lat
                if lon_ref == 'W': lon = -lon
                
                print(f"[+] Latitude: {lat}")
                print(f"[+] Longitude: {lon}")
                print(f"[+] Google Maps Link: https://www.google.com/maps?q={lat},{lon}")
            else:
                print("[-] GPS data exists but format is unreadable.")
        else:
            print("\n[-] No GPS Location found in this image.")
                
    except Exception as e:
        print(f"[-] System Bug detected: {e}")

if __name__ == "__main__":
    import os
    print("\n" + "="*50)
    print("        LOCAL IMAGE METADATA & GPS SHIELD      ")
    print("="*50)
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    valid_extensions = ('.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG')
    image_files = [f for f in os.listdir(current_dir) if f.endswith(valid_extensions)]
    
    if not image_files:
        print("[-] No images found in the current directory!")
    else:
        print("[*] Available images in your toolkit folder:")
        for index, file_name in enumerate(image_files, start=1):
            print(f"  [{index}] {file_name}")
        print("="*50)
        
        try:
            choice = int(input("[+] Select image number to analyze: "))
            if 1 <= choice <= len(image_files):
                selected_image = image_files[choice - 1]
                print(f"\n[+] Analyzing: {selected_image}...")
                extract_metadata_v2(selected_image)
            else:
                print("[-] Invalid selection number.")
        except ValueError:
            print("[-] Please enter a valid number.")
