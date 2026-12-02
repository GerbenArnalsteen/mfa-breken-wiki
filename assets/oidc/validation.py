"""
validation.py -- OIDC ID-token-validatie voor de testapp en het aanvalsharnas.

De functie validate_id_token() is het "hart" van de relying party. Ze bepaalt
of de app een ID-token aanvaardt of weigert. Met strict=True gedraagt ze zich
als een correcte RP; met strict=False als een bewust ZWAK geconfigureerde RP
(testplan 4.5), die alles aanvaardt.

De harde controles (sterke modus):
  - handtekening (RS256) tegen de JWKS van de uitgever;  alg:none wordt geweigerd
  - iss  = https://login.microsoftonline.com/<tenant>/v2.0
  - aud  = de client-ID van deze app
  - exp  (en de aanwezigheid van exp/iat/aud/iss)
  - nonce = de nonce uit het login-verzoek (als die wordt meegegeven)
"""

import json
import requests
import jwt
from jwt import algorithms


class ValidationError(Exception):
    pass


def get_jwks(tenant_id):
    """Haal de publieke onderteken-sleutels (JWKS) van Entra op."""
    url = f"https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys"
    return requests.get(url, timeout=10).json()


def _signing_key_for(token, jwks):
    """Zoek in de JWKS de RSA-sleutel die bij de 'kid' in de token-header hoort."""
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    if not kid:
        raise ValidationError("token-header heeft geen 'kid' (bv. alg:none)")
    for key in jwks.get("keys", []):
        if key.get("kid") == kid:
            return algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
    raise ValidationError(f"geen JWKS-sleutel gevonden voor kid={kid}")


def validate_id_token(token, *, tenant_id, client_id, expected_nonce=None,
                      strict=True, jwks=None):
    """Valideer een OIDC ID-token.

    Returns (ok: bool, reason: str, claims: dict | None).

    Parameters
    ----------
    tenant_id, client_id : de verwachte uitgever en doelgroep.
    expected_nonce       : de nonce uit het login-verzoek; None = niet controleren.
    strict               : True = sterke RP, False = zwakke RP.
    jwks                 : optioneel een eigen JWKS (gebruikt door attack_harness.py
                           om lokaal ondertekende testtokens te valideren).
    """
    # ---- ZWAKKE RP (testplan 4.5): geen enkele controle ----------------------
    if not strict:
        try:
            claims = jwt.decode(token, options={"verify_signature": False})
            return True, "ZWAK: geen validatie -> token geaccepteerd", claims
        except Exception as e:
            return True, f"ZWAK: token geaccepteerd (decode-fout genegeerd: {e})", None

    # ---- STERKE RP -----------------------------------------------------------
    issuer = f"https://login.microsoftonline.com/{tenant_id}/v2.0"
    if jwks is None:
        try:
            jwks = get_jwks(tenant_id)
        except Exception as e:
            return False, f"STRICT geweigerd: JWKS ophalen mislukt ({e})", None

    try:
        key = _signing_key_for(token, jwks)
    except ValidationError as e:
        return False, f"STRICT geweigerd: {e}", None

    try:
        claims = jwt.decode(
            token,
            key=key,
            algorithms=["RS256"],          # alg:none en HS* worden hiermee geweigerd
            audience=client_id,            # aud-controle
            issuer=issuer,                 # iss-controle
            options={"require": ["exp", "iat", "aud", "iss"]},
            leeway=0,                      # geen speling op exp
        )
    except jwt.PyJWTError as e:
        return False, f"STRICT geweigerd: {type(e).__name__}: {e}", None

    if expected_nonce is not None and claims.get("nonce") != expected_nonce:
        return False, "STRICT geweigerd: nonce komt niet overeen (replay/CSRF)", None

    return True, "STRICT: token geldig", claims
