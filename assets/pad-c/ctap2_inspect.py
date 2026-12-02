import sys
from fido2.hid import CtapHidDevice
from fido2.ctap2 import Ctap2

def analyze_yubikey():
    # 1. Zoek aangesloten USB FIDO2-apparaten
    devices = list(CtapHidDevice.list_devices())
    if not devices:
        print("[-] Geen FIDO2 USB-apparaat gevonden. Controleer of je YubiKey is aangesloten.")
        return

    dev = devices[0]
    print(f"[+] Apparaat gedetecteerd: {dev}")

    # 2. Start CTAP2 communicatie
    ctap2 = Ctap2(dev)
    
    # 3. Vraag apparaatinformatie op (GetInfo)
    info = ctap2.get_info()

    print("\n" + "=" * 40)
    print("      YUBIKEY CTAP2 TECHNISCHE RAPPORTAGE")
    print("=" * 40)
    
    print(f"• Ondersteunde CTAP-versies : {info.versions}")
    
    if info.aaguid:
        print(f"• AAGUID (Hex)              : {info.aaguid.hex()}")
    else:
        print("• AAGUID                    : Niet beschikbaar")

    print("\n--- Ondersteunde Opties & Vlaggen ---")
    for key, value in info.options.items():
        print(f"  - {key.ljust(20)} : {value}")

    if getattr(info, 'max_msg_size', None):
        print(f"\n• Maximale berichtgrootte   : {info.max_msg_size} bytes")

    if info.extensions:
        print(f"\n• Ondersteunde Extensies    : {list(info.extensions)}")
    else:
        print("\n• Ondersteunde Extensies    : Geen gerapporteerd")
        
    print("=" * 40)
    print("[+] Analyse voltooid!")

if __name__ == "__main__":
    analyze_yubikey()