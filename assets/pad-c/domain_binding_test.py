#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
domain_binding_test.py  --  Pad C (proximity passkeys) -- DOMAIN BINDING aantonen
=================================================================================

Doel
----
Bewijzen dat een FIDO2/WebAuthn-credential CRYPTOGRAFISCH gebonden is aan het
domein (de Relying Party ID / origin), en dus phishing-resistent is. Dit is
precies de reden waarom een AiTM/Evilginx-proxy faalt tegen een passkey: de
authenticator tekent alleen voor het domein waarvoor het credential is gemaakt.

Hoe de binding werkt (kort):
  - Bij registratie slaat de authenticator het credential op gekoppeld aan de
    rpId (bij een niet-resident credential zit de rpId versleuteld in het
    credential-ID zelf).
  - In elke authenticator data zit een `rpIdHash` = SHA-256(rpId).
  - Bij een login (get_assertion) leidt de authenticator de sleutel af uit de
    rpId die DE BROWSER meestuurt (de echte origin). Klopt die niet met het
    credential, dan wordt het credential niet herkend -> geen handtekening.

Bewijsopzet:
  STAP 1  Registreer een credential voor het ECHTE domein (RP_LEGIT).
          -> toon rpIdHash == SHA-256(echte domein).
  STAP 2  PHISHING-POGING: gebruik dat credential terwijl we een NAMAAK-domein
          (RP_PHISH) claimen, zoals een Evilginx-proxy zou doen.
          -> de YubiKey vindt geen passend credential en WEIGERT
             (CTAP2_ERR_NO_CREDENTIALS, 0x2E). De key kan eerst een touch vragen
             (anti-probing), maar tekent nooit voor het verkeerde domein.
  STAP 3  CONTROLE: gebruik hetzelfde credential met het ECHTE domein.
          -> SLAAGT, en de rpIdHash in het antwoord matcht SHA-256(echte domein).

Belangrijk: legitiem labwerk tegen je EIGEN YubiKey met eigen test-PIN. De
"domeinen" zijn verzonnen lab-labels; er wordt geen echte site of derde partij
benaderd, en er wordt geen resident credential opgeslagen (rk niet gezet).

Vereisten:  pip install fido2   +   een YubiKey met FIDO2-PIN.
Gebruik  :  python domain_binding_test.py
"""

import sys
import time
import hashlib
import threading
from getpass import getpass

try:
    from fido2.hid import CtapHidDevice
    from fido2.ctap2 import Ctap2
    from fido2.ctap2.pin import ClientPin
    from fido2.ctap import CtapError
    from fido2.webauthn import AuthenticatorData
    import fido2
    from importlib.metadata import version as _pkg_version
except ImportError:
    print("[-] python-fido2 niet gevonden. Installeer met:  pip install fido2")
    sys.exit(1)

STATUS_UP_NEEDED = 0x02

# ---- Twee "domeinen": het echte, en het namaak/phishing-domein -------------
RP_LEGIT = {"id": "login.goeddomein-lab.local", "name": "Echte dienst (lab)"}
RP_PHISH_ID = "login.namaak-phishing.local"   # wat een Evilginx-proxy zou claimen

USER = {"id": b"\x0A\x0B\x0C\x0D", "name": "tu_fido2", "displayName": "Domain Binding Test"}
KEY_PARAMS = [{"type": "public-key", "alg": -7}]        # ES256 (ECDSA P-256)
CDH_REG = hashlib.sha256(b"domain-binding-registratie").digest()
CDH_AUTH = hashlib.sha256(b"domain-binding-login").digest()

TOUCH_TIMEOUT = 30.0


def _fido2_version():
    try:
        return _pkg_version("fido2")
    except Exception:
        return getattr(fido2, "__version__", "onbekend")


def banner(txt):
    print("\n" + "=" * 72)
    print(txt)
    print("=" * 72)


def sha(text):
    return hashlib.sha256(text.encode()).digest()


def keepalive_printer():
    seen = {"up": False}

    def cb(status):
        if status == STATUS_UP_NEEDED and not seen["up"]:
            seen["up"] = True
            print("    [keepalive] UP_NEEDED -> raak de knop aan")
    return cb, seen


def get_pin_token(client_pin, pin, permission, rp_id, cdh):
    token = client_pin.get_pin_token(pin, permission, rp_id)
    return client_pin.protocol.authenticate(token, cdh), client_pin.protocol.VERSION


def register(ctap2, client_pin, pin):
    banner("STAP 1  --  REGISTREER CREDENTIAL VOOR HET ECHTE DOMEIN")
    print(f"Domein (rpId)     : {RP_LEGIT['id']}")
    print(">>> Raak de knop aan zodra de key knippert.\n")
    cb, _ = keepalive_printer()
    event = threading.Event()
    t = threading.Timer(TOUCH_TIMEOUT, event.set); t.daemon = True; t.start()
    try:
        puv, ver = get_pin_token(client_pin, pin,
                                 ClientPin.PERMISSION.MAKE_CREDENTIAL,
                                 RP_LEGIT["id"], CDH_REG)
        att = ctap2.make_credential(
            CDH_REG, RP_LEGIT, USER, KEY_PARAMS,
            pin_uv_protocol=ver, pin_uv_param=puv,
            event=event, on_keepalive=cb,
        )
    finally:
        t.cancel()

    cred_id = att.auth_data.credential_data.credential_id
    rp_hash = att.auth_data.rp_id_hash
    expected = sha(RP_LEGIT["id"])
    print(f"\n[+] Registratie geslaagd.")
    print(f"[+] credential-ID (len {len(cred_id)}): {cred_id.hex()[:48]}...")
    print(f"[+] rpIdHash in auth data : {rp_hash.hex()}")
    print(f"[+] SHA-256(echte domein) : {expected.hex()}")
    print(f"[+] rpIdHash == SHA-256(rpId)? -> {rp_hash == expected}")
    return cred_id


def try_assertion(ctap2, client_pin, pin, rp_id, cred_id, label):
    """Probeer het credential te gebruiken onder opgegeven rp_id.
    Returns dict met resultaat.
    """
    allow_list = [{"type": "public-key", "id": cred_id}]
    cb, seen = keepalive_printer()
    event = threading.Event()
    t = threading.Timer(TOUCH_TIMEOUT, event.set); t.daemon = True; t.start()
    res = {"ok": False, "error": None, "rp_id_hash": None, "touch_needed": None}
    try:
        puv, ver = get_pin_token(client_pin, pin,
                                 ClientPin.PERMISSION.GET_ASSERTION,
                                 rp_id, CDH_AUTH)
        assertion = ctap2.get_assertion(
            rp_id, CDH_AUTH, allow_list,
            pin_uv_protocol=ver, pin_uv_param=puv,
            event=event, on_keepalive=cb,
        )
        res["ok"] = True
        res["rp_id_hash"] = assertion.auth_data.rp_id_hash
        res["touch_needed"] = seen["up"]
    except CtapError as e:
        res["error"] = f"CtapError 0x{e.code:02X}"
        res["code"] = e.code
        res["touch_needed"] = seen["up"]
    except Exception as e:
        res["error"] = f"{type(e).__name__}: {e}"
        res["touch_needed"] = seen["up"]
    finally:
        t.cancel()
    return res


def main():
    banner("PAD C  --  DOMAIN BINDING (PHISHING-RESISTENTIE) TEST")
    print(f"python-fido2 versie : {_fido2_version()}")

    devices = list(CtapHidDevice.list_devices())
    if not devices:
        print("[-] Geen FIDO2 USB-apparaat gevonden. Steek je YubiKey in.")
        sys.exit(1)
    dev = devices[0]
    print(f"[+] Apparaat gevonden : {dev}")
    ctap2 = Ctap2(dev)
    info = ctap2.get_info()
    if not info.options.get("clientPin", False):
        print("[-] Geen FIDO2-PIN ingesteld; dit script heeft er een nodig.")
        sys.exit(1)

    pin = getpass("\nVoer je FIDO2-PIN in (niet zichtbaar): ")
    client_pin = ClientPin(ctap2)

    # STAP 1 -----------------------------------------------------------------
    cred_id = register(ctap2, client_pin, pin)

    # STAP 2: phishing-poging ------------------------------------------------
    banner("STAP 2  --  PHISHING-POGING (verkeerd/namaak-domein)")
    print(f"Een AiTM-proxy (bv. Evilginx) zou zich voordoen als: {RP_PHISH_ID}")
    print("We bieden het echte credential aan, maar claimen het NAMAAK-domein.")
    print(">>> Knippert de key? Raak hem aan -- hij weigert toch (touch voorkomt stil aftasten).\n")
    phish = try_assertion(ctap2, client_pin, pin, RP_PHISH_ID, cred_id, "phishing")
    if phish["ok"]:
        print("\n[!] ONVERWACHT: de key tekende toch voor het namaak-domein. "
              "Controleer de opzet -- dit zou NIET mogen.")
    else:
        print(f"\n[+] GEWEIGERD door de YubiKey. ({phish['error']})")
        if phish.get("code") == 0x2E:
            print("    0x2E = CTAP2_ERR_NO_CREDENTIALS: de authenticator vindt "
                  "geen credential dat bij dit domein hoort.")
        print(f"    Touch nodig geweest? -> {phish['touch_needed']}")
        print("    => Het credential is gebonden aan het ECHTE domein. Een "
              "phishing-proxy op een ander domein krijgt geen handtekening.")

    # STAP 3: controle -------------------------------------------------------
    banner("STAP 3  --  CONTROLE (echt domein, moet SLAGEN)")
    print(f"Domein (rpId) : {RP_LEGIT['id']}")
    print(">>> Raak de knop aan zodra de key knippert.\n")
    legit = try_assertion(ctap2, client_pin, pin, RP_LEGIT["id"], cred_id, "legit")
    if legit["ok"]:
        expected = sha(RP_LEGIT["id"])
        match = legit["rp_id_hash"] == expected
        print(f"\n[+] Login GESLAAGD voor het echte domein.")
        print(f"[+] rpIdHash in antwoord  : {legit['rp_id_hash'].hex()}")
        print(f"[+] SHA-256(echte domein) : {expected.hex()}")
        print(f"[+] rpIdHash == SHA-256(rpId)? -> {match}")
    else:
        print(f"\n[!] Controle mislukte ({legit['error']}). Probeer opnieuw.")

    # SAMENVATTING -----------------------------------------------------------
    banner("SAMENVATTING  --  DOMAIN BINDING")
    print(f"{'Poging':<34}{'Domein (rpId)':<30}{'Resultaat'}")
    print("-" * 72)
    print(f"{'Login via NAMAAK-domein (phish)':<34}{RP_PHISH_ID:<30}"
          f"{'GEWEIGERD' if not phish['ok'] else 'geslaagd(!)'}")
    print(f"{'Login via ECHTE domein':<34}{RP_LEGIT['id']:<30}"
          f"{'GESLAAGD' if legit['ok'] else 'mislukt'}")
    print("-" * 72)

    if (not phish["ok"]) and legit["ok"]:
        print("\n[+] CONCLUSIE: domain binding BEVESTIGD. Hetzelfde credential "
              "wordt GEWEIGERD onder een namaak-domein en GEACCEPTEERD onder het "
              "echte domein. Een AiTM/Evilginx-proxy draait per definitie op een "
              "ander domein dan het echte, dus de YubiKey levert daar nooit een "
              "geldige handtekening -- dit is de kern van de phishing-resistentie "
              "van FIDO2/passkeys.")
    else:
        print("\n[i] Onvolledige demo -- herhaal voor een zuiver resultaat.")

    print("\n[+] Analyse voltooid. Maak een screenshot van deze samenvatting "
          "voor je lab-documentatie.")


if __name__ == "__main__":
    main()
