import os
import subprocess

def display_menu():
    print("\n" + "="*45)
    print("     AG8030 - SHIELD 1 SECURITY TOOLKIT     ")
    print("="*45)
    print("[1] Extract Image Metadata & GPS Location")
    print("[2] Wipe Metadata (Create Safe Image)")
    print("[3] Run OSINT Online Image Analyzer")
    print("[4] View Emergency Phone Tracking SOPs")
    print("[5] Exit Toolkit")
    print("="*45)

def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    while True:
        display_menu()
        choice = input("[+] Select an option (1-5): ")
        
        if choice == '1':
            print("\n[*] Running Metadata Extractor v2...")
            script_path = os.path.join(current_dir, "metadata_shield2.py")
            subprocess.run(["python3", script_path])
            
        elif choice == '2':
            print("\n[*] Running Metadata Wiper...")
            script_path = os.path.join(current_dir, "metadata_wipe.py")
            subprocess.run(["python3", script_path])
            
        elif choice == '3':
            print("\n[*] Running OSINT Online Image Analyzer...")
            script_path = os.path.join(current_dir, "osint_analyzer.py")
            subprocess.run(["python3", script_path])
            
        elif choice == '4':
            print("\n" + "-"*40)
            print("  EMERGENCY PHONE TRACKING PROTOCOL (SOP)  ")
            print("-"*40)
            print("[ANDROID] Use Google Find My Device (via registered Gmail).")
            print("[SAMSUNG] SmartThings Find tracks devices even offline.")
            print("[APPLE]   Use iCloud Find My (works even if powered off).")
            print("[HARDWARE] Get IMEI from box -> File official Police Report.")
            print("[CELLULAR] NTRA triggers tower-tracking upon new SIM insertion.")
            print("-"*40)
            
        elif choice == '5':
            print("\n[+] Exiting Shield Toolkit. Stay safe, Agent.")
            break
        else:
            print("[-] Invalid option. Try again.")

if __name__ == "__main__":
    main()
