"""
token_confusion.py -- ID-token vs. access-token (testplan 4.6).

Toont twee verwarringen:
  A. Het ID-token aan een API (Microsoft Graph) aanbieden -> geweigerd.
     Het ID-token is bedoeld voor de client (bewijs van login), niet als API-sleutel.
  B. Het access-token als identiteitsbewijs aan de relying party aanbieden ->
     geweigerd door de RP-validatie. Het access-token is voor de API (aud = Graph),
     niet voor deze app.
  Controle: het access-token werkt wel op Graph (/me) -- het juiste gebruik.

Vereist: eerst inloggen via app.py zodat captured_id_token.txt en
captured_access_token.txt bestaan.

Starten:
    py -3.12 token_confusion.py
"""

import json
import requests
import jwt

import config
from validation import validate_id_token

GRAPH_ME = "https://graph.microsoft.com/v1.0/me"


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


def aud_of(token):
    try:
        return jwt.decode(token, options={"verify_signature": False}).get("aud")
    except Exception:
        return "(niet leesbaar)"


def graph_me(token):
    r = requests.get(GRAPH_ME, headers={"Authorization": f"Bearer {token}"}, timeout=10)
    try:
        body = r.json()
    except Exception:
        body = {}
    err = body.get("error", {}).get("code", "")
    return r.status_code, err


def main():
    id_token = read("captured_id_token.txt")
    access_token = read("captured_access_token.txt")
    if not id_token or not access_token:
        print("[-] Log eerst in via app.py (http://localhost:5000) met scope User.Read,")
        print("    zodat captured_id_token.txt EN captured_access_token.txt bestaan.")
        return

    print("=" * 72)
    print("ID-TOKEN vs. ACCESS-TOKEN (testplan 4.6)")
    print("=" * 72)
    print(f"aud van ID-token      : {aud_of(id_token)}   (= deze app / client-ID)")
    print(f"aud van access-token  : {aud_of(access_token)}   (= Microsoft Graph)")
    print("-" * 72)

    # A. ID-token aan de API aanbieden -> moet falen
    code, err = graph_me(id_token)
    print(f"A. ID-token -> Graph /me        : HTTP {code} {err}")
    print("   verwacht: 401 InvalidAuthenticationToken (ID-token is geen API-sleutel)")
    print("-" * 72)

    # Controle: access-token aan de API -> moet werken
    code, err = graph_me(access_token)
    print(f"   (controle) access-token -> /me: HTTP {code} {err}")
    print("   verwacht: 200 (access-token is het juiste token voor de API)")
    print("-" * 72)

    # B. Access-token als identiteitsbewijs bij de RP -> moet falen
    ok, reason, _ = validate_id_token(
        access_token, tenant_id=config.TENANT_ID, client_id=config.CLIENT_ID,
        expected_nonce=None, strict=True)
    print(f"B. Access-token -> RP-validatie : {'AANVAARD' if ok else 'geweigerd'}")
    print(f"   reden: {reason}")
    print("   verwacht: geweigerd (aud is Graph, niet deze app; geen ID-token)")
    print("-" * 72)
    print("Conclusie: ID- en access-token zijn niet uitwisselbaar. Een app die het")
    print("ene voor het andere aanvaardt, is kwetsbaar (token confusion).")


if __name__ == "__main__":
    main()
