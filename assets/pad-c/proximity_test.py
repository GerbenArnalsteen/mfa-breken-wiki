#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
proximity_test.py  --  Pad C (proximity passkeys) -- User Presence (UP) aantonen
================================================================================

Doel
----
Bewijzen dat een USB FIDO2-authenticator (YubiKey) de PROXIMITY CHECK afdwingt
via User Presence (UP): er moet een FYSIEKE handeling (knopdruk) gebeuren vóór
de authenticator een credential/handtekening produceert. "Nabijheid" bij een
USB-dongle = iemand staat er fysiek bij en raakt de knop aan.

Bewijsopzet (twee runs van dezelfde make_credential-operatie):
  RUN 1  "GEEN AANRAKING"  -> jij raakt de knop NIET aan.
          Het script ziet de keepalive-status UP_NEEDED (de key knippert en
          wacht op een touch) en breekt na een timeout af. De operatie FAALT.
          => Zonder fysieke aanwezigheid komt er geen credential. Proximity
             wordt afgedwongen.
  RUN 2  "WEL AANRAKING"   -> jij drukt op de gouden knop.
          make_credential SLAAGT. Het script toont dat de UP-vlag (bit 0) in de
          authenticator data op 1 staat => de authenticator bevestigt
          cryptografisch dat er een fysieke aanwezigheid was.

Belangrijk: dit is legitiem security-labwerk tegen je EIGEN YubiKey met een
eigen test-PIN. Er wordt geen enkele echte aanval op een derde uitgevoerd. Er
wordt ook geen resident/discoverable credential opgeslagen (rk niet gezet), dus
er blijft niets op de key achter.

Vereisten
---------
  pip install fido2
  Een YubiKey met een ingestelde FIDO2-PIN (clientPin = True).

Gebruik
-------
  python proximity_test.py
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

# ---- Keepalive-statuscodes (CTAP2) -----------------------------------------
STATUS_PROCESSING = 0x01   # authenticator is bezig
STATUS_UP_NEEDED  = 0x02   # authenticator WACHT op een fysieke aanraking (touch)

# ---- Vaste testparameters (niet-resident credential) -----------------------
RP = {"id": "proximity-lab.local", "name": "Pad C Proximity Lab"}
USER = {"id": b"\x01\x02\x03\x04", "name": "tu_fido2", "displayName": "Proximity Test"}
KEY_PARAMS = [{"type": "public-key", "alg": -7}]   # ES256 (ECDSA P-256)
CLIENT_DATA_HASH = hashlib.sha256(b"proximity-test-pad-c").digest()

NO_TOUCH_TIMEOUT = 8.0     # seconden dat we in RUN 1 bewust NIET aanraken
TOUCH_TIMEOUT    = 30.0    # veiligheidstimeout in RUN 2


def _fido2_version():
    try:
        return _pkg_version("fido2")
    except Exception:
        return getattr(fido2, "__version__", "onbekend")


def banner(txt):
    print("\n" + "=" * 70)
    print(txt)
    print("=" * 70)


def get_device():
    devices = list(CtapHidDevice.list_devices())
    if not devices:
        print("[-] Geen FIDO2 USB-apparaat gevonden. Steek je YubiKey in.")
        sys.exit(1)
    dev = devices[0]
    print(f"[+] Apparaat gevonden : {dev}")
    return dev


def run_make_credential(ctap2, client_pin, pin, auto_cancel, timeout, label):
    """Voert één make_credential uit.
    auto_cancel=True  -> na `timeout` seconden de operatie afbreken (RUN 1).
    auto_cancel=False -> wachten tot de gebruiker aanraakt (RUN 2), met een
                         ruime veiligheidstimeout.
    Returns een dict met het resultaat.
    """
    event = threading.Event()
    seen = {"up_needed": False, "first_up_needed_at": None}
    start = time.monotonic()

    def on_keepalive(status):
        if status == STATUS_UP_NEEDED and not seen["up_needed"]:
            seen["up_needed"] = True
            seen["first_up_needed_at"] = time.monotonic() - start
            print(f"    [keepalive] UP_NEEDED  ->  de YubiKey knippert en wacht "
                  f"op een aanraking ({seen['first_up_needed_at']:.1f}s)")

    timer = threading.Timer(timeout, event.set)
    timer.daemon = True
    timer.start()

    # Verse pinUvAuthToken met MAKE_CREDENTIAL-permissie (PIN-invoer vereist GEEN touch)
    token = client_pin.get_pin_token(
        pin, ClientPin.PERMISSION.MAKE_CREDENTIAL, RP["id"]
    )
    pin_uv_param = client_pin.protocol.authenticate(token, CLIENT_DATA_HASH)
    pin_uv_protocol = client_pin.protocol.VERSION

    result = {"ok": False, "cancelled": False, "up_flag": None,
              "up_needed_seen": False, "error": None}
    try:
        att = ctap2.make_credential(
            CLIENT_DATA_HASH, RP, USER, KEY_PARAMS,
            pin_uv_protocol=pin_uv_protocol,
            pin_uv_param=pin_uv_param,
            event=event,
            on_keepalive=on_keepalive,
        )
        auth_data = att.auth_data
        up = bool(auth_data.flags & AuthenticatorData.FLAG.UP)
        uv = bool(auth_data.flags & AuthenticatorData.FLAG.UV)
        result["ok"] = True
        result["up_flag"] = up
        result["uv_flag"] = uv
    except CtapError as e:
        result["error"] = f"CtapError 0x{e.code:02X} ({e.code!r})"
        if event.is_set():
            result["cancelled"] = True
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
        if event.is_set():
            result["cancelled"] = True
    finally:
        timer.cancel()

    result["up_needed_seen"] = seen["up_needed"]
    return result


def main():
    banner("PAD C  --  PROXIMITY CHECK (USER PRESENCE) TEST")
    print(f"python-fido2 versie : {_fido2_version()}")

    dev = get_device()
    ctap2 = Ctap2(dev)
    info = ctap2.get_info()

    if not info.options.get("clientPin", False):
        print("[-] Er staat geen FIDO2-PIN op deze key. Stel er eerst één in "
              "(ykman fido access change-pin) -- dit script heeft die nodig.")
        sys.exit(1)

    print(f"[+] CTAP-versies     : {info.versions}")
    print(f"[+] UP ondersteund   : {info.options.get('up', True)}")
    print(f"[+] clientPin        : {info.options.get('clientPin')}")

    pin = getpass("\nVoer je FIDO2-PIN in (niet zichtbaar): ")
    client_pin = ClientPin(ctap2)

    # ---------------- RUN 1: GEEN AANRAKING --------------------------------
    banner("RUN 1  --  GEEN AANRAKING (verwacht: FAALT door timeout)")
    print(f">>> RAAK DE KNOP NU NIET AAN. De key gaat knipperen; negeer dat "
          f"{int(NO_TOUCH_TIMEOUT)} seconden.\n")
    time.sleep(1)
    r1 = run_make_credential(ctap2, client_pin, pin,
                             auto_cancel=True, timeout=NO_TOUCH_TIMEOUT,
                             label="geen-aanraking")
    if r1["ok"]:
        print("\n[!] De operatie SLAAGDE toch -- je hebt waarschijnlijk toch "
              "aangeraakt. Herhaal RUN 1 zonder de knop te drukken voor een "
              "zuivere demo.")
    else:
        print(f"\n[+] Operatie AFGEBROKEN zonder resultaat. ({r1['error']})")
        print("[+] UP_NEEDED gezien :", r1["up_needed_seen"])
        print("    => Zonder fysieke aanraking komt er GEEN credential. "
              "Proximity/User Presence wordt afgedwongen.")

    # ---------------- RUN 2: WEL AANRAKING ---------------------------------
    banner("RUN 2  --  WEL AANRAKING (verwacht: SLAAGT, UP-vlag = True)")
    print(">>> DRUK NU OP DE GOUDEN KNOP zodra de key knippert.\n")
    time.sleep(1)
    r2 = run_make_credential(ctap2, client_pin, pin,
                             auto_cancel=False, timeout=TOUCH_TIMEOUT,
                             label="wel-aanraking")
    if r2["ok"]:
        print(f"\n[+] make_credential GESLAAGD.")
        print(f"[+] UP-vlag (User Presence) : {r2['up_flag']}")
        print(f"[+] UV-vlag (User Verified)  : {r2.get('uv_flag')}")
        print("    => De authenticator bevestigt cryptografisch dat er een "
              "fysieke aanwezigheid (touch) was.")
    else:
        print(f"\n[!] RUN 2 is niet geslaagd ({r2['error']}). Probeer opnieuw "
              "en druk op de knop zodra hij knippert.")

    # ---------------- SAMENVATTING -----------------------------------------
    banner("SAMENVATTING  --  PROXIMITY / USER PRESENCE")
    print(f"{'Scenario':<28}{'Resultaat':<16}{'UP-vlag':<10}{'UP_NEEDED gezien'}")
    print("-" * 70)
    r1_res = "AFGEBROKEN" if not r1["ok"] else "geslaagd(!)"
    r1_up = "-" if r1["up_flag"] is None else str(r1["up_flag"])
    print(f"{'1. Geen aanraking':<28}{r1_res:<16}{r1_up:<10}{r1['up_needed_seen']}")
    r2_res = "GESLAAGD" if r2["ok"] else "mislukt"
    r2_up = "-" if r2["up_flag"] is None else str(r2["up_flag"])
    print(f"{'2. Wel aanraking':<28}{r2_res:<16}{r2_up:<10}{r2['up_needed_seen']}")
    print("-" * 70)

    if (not r1["ok"]) and r2["ok"] and r2["up_flag"]:
        print("\n[+] CONCLUSIE: proximity check BEVESTIGD. Zonder fysieke "
              "aanraking faalt de operatie; met aanraking slaagt ze en is de "
              "User-Presence-vlag gezet. Voor een USB-dongle is 'nabijheid' "
              "exact deze afgedwongen knopdruk -- zonder iemand die fysiek "
              "aanraakt komt er geen handtekening (relaying-nuance: zie rapport).")
    else:
        print("\n[i] Onvolledige demo -- herhaal de runs voor een zuiver "
              "resultaat (RUN 1 zonder drukken, RUN 2 met drukken).")

    print("\n[+] Analyse voltooid. Maak een screenshot van deze samenvatting "
          "voor je lab-documentatie.")


if __name__ == "__main__":
    main()
