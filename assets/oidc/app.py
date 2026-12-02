"""
app.py -- minimale OIDC relying party (testplan 4.1 / 4.2).

Draait lokaal op http://localhost:5000 en logt in bij Entra via de
authorization-code-flow met PKCE, state en nonce. Na de login:
  - wordt het echte ID-token bewaard in  captured_id_token.txt
    (invoer voor attack_harness.py),
  - wordt het token gevalideerd volgens config.STRICT_VALIDATION,
  - worden de claims (iss, aud, exp, nonce, ...) getoond.

Zet STRICT_VALIDATION op False in config.py om de "bewust zwakke" RP te tonen.

Starten:
    py -3.12 -m pip install -r requirements.txt
    py -3.12 app.py
    open http://localhost:5000
"""

import os
import json
import base64
import hashlib
import secrets
from urllib.parse import urlencode

import requests
from flask import Flask, request, redirect, session, Response

import config
from validation import validate_id_token

app = Flask(__name__)
app.secret_key = os.urandom(32)

AUTHORIZE = f"https://login.microsoftonline.com/{config.TENANT_ID}/oauth2/v2.0/authorize"
TOKEN = f"https://login.microsoftonline.com/{config.TENANT_ID}/oauth2/v2.0/token"


def _pkce_pair():
    verifier = base64.urlsafe_b64encode(os.urandom(40)).rstrip(b"=").decode()
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def _json(data, status=200):
    return Response(json.dumps(data, indent=2, ensure_ascii=False, default=str),
                    status=status, mimetype="application/json")


@app.route("/")
def index():
    mode = "STRICT (sterke RP)" if config.STRICT_VALIDATION else "ZWAK (bewust zwakke RP)"
    return (f"<h3>OIDC-testapp</h3><p>Validatiemodus: <b>{mode}</b> "
            f"(zet in config.py).</p><p><a href='/login'>Log in met Entra</a></p>")


@app.route("/login")
def login():
    state = secrets.token_urlsafe(16)
    nonce = secrets.token_urlsafe(16)
    verifier, challenge = _pkce_pair()
    session.update(state=state, nonce=nonce, verifier=verifier)
    params = {
        "client_id": config.CLIENT_ID,
        "response_type": "code",
        "redirect_uri": config.REDIRECT_URI,
        "response_mode": "query",
        "scope": "openid profile email User.Read",
        "state": state,
        "nonce": nonce,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
    return redirect(f"{AUTHORIZE}?{urlencode(params)}")


@app.route("/callback")
def callback():
    # state-controle (CSRF-bescherming van de flow zelf)
    if request.args.get("state") != session.get("state"):
        return _json({"error": "state komt niet overeen (mogelijke CSRF)"}, 400)
    if "error" in request.args:
        return _json(dict(request.args), 400)

    code = request.args.get("code")
    data = {
        "client_id": config.CLIENT_ID,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": config.REDIRECT_URI,
        "code_verifier": session.get("verifier"),
        "scope": "openid profile email User.Read",
    }
    if config.CLIENT_SECRET:
        data["client_secret"] = config.CLIENT_SECRET

    tok = requests.post(TOKEN, data=data, timeout=10).json()
    id_token = tok.get("id_token")
    if not id_token:
        return _json({"error": "geen id_token ontvangen", "response": tok}, 400)

    # Bewaar het echte token als invoer voor het aanvalsharnas.
    with open("captured_id_token.txt", "w", encoding="utf-8") as f:
        f.write(id_token)
    # Bewaar ook het access-token (voor token_confusion.py, testplan 4.6).
    access_token = tok.get("access_token")
    if access_token:
        with open("captured_access_token.txt", "w", encoding="utf-8") as f:
            f.write(access_token)

    ok, reason, claims = validate_id_token(
        id_token,
        tenant_id=config.TENANT_ID,
        client_id=config.CLIENT_ID,
        expected_nonce=session.get("nonce"),
        strict=config.STRICT_VALIDATION,
    )
    return _json({
        "validatiemodus": "STRICT" if config.STRICT_VALIDATION else "ZWAK",
        "aanvaard": ok,
        "reden": reason,
        "id_token_bewaard_in": "captured_id_token.txt",
        "claims": claims,
    })


if __name__ == "__main__":
    # debug=False: we willen geen reloader die de sessie-sleutel wisselt tijdens de flow.
    app.run(host="localhost", port=5000, debug=False)
