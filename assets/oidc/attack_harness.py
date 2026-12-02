"""
attack_harness.py -- ID-token-validatietests (testplan 4.3, 4.4, 4.5, 4.6).

Dit harnas voert de validator uit validation.py door een reeks vervormde
ID-tokens, in STERKE en in ZWAKKE modus, en drukt een resultaatmatrix af.

Waarom lokaal ondertekende tokens?
  Om elke controle apart te kunnen testen (verkeerde aud, iss, exp, nonce)
  zonder dat de handtekeningcontrole meteen alles tegenhoudt, ondertekenen we
  de testtokens met een EIGEN RSA-sleutel en geven we de bijhorende JWKS aan de
  validator mee. Zo passeert een correct token de handtekeningcontrole en vuurt
  daarna pas de claim-controle. Dit is de standaardmanier om token-validatie te
  testen (unit-test op de RP). Het ECHTE Entra-token wordt in app.py gebruikt
  voor de basislijn (4.2). Als captured_id_token.txt bestaat, testen we dat hier
  ook (basislijn + verkeerde aud + replay).

Starten:
    py -3.12 attack_harness.py
"""

import json
import time
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from validation import validate_id_token, algorithms

try:
    import config
    TENANT, CLIENT = config.TENANT_ID, config.CLIENT_ID
except Exception:
    # Werkt ook zonder config.py: de lokale matrix heeft geen echte tenant nodig.
    TENANT, CLIENT = "test-tenant-guid", "test-client-id"

KID = "harness-key-1"
NONCE = "nonce-abc-123"

# --- eigen onderteken-sleutel + bijhorende JWKS -----------------------------
_priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_jwk = json.loads(algorithms.RSAAlgorithm.to_jwk(_priv.public_key()))
_jwk.update({"kid": KID, "use": "sig", "alg": "RS256"})
LOCAL_JWKS = {"keys": [_jwk]}

NOW = int(time.time())


def base_claims(**overrides):
    c = {
        "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
        "aud": CLIENT,
        "sub": "00000000-aaaa-bbbb-cccc-111122223333",
        "iat": NOW, "nbf": NOW, "exp": NOW + 3600,
        "nonce": NONCE,
        "name": "Test Gebruiker",
    }
    c.update(overrides)
    return c


def sign_rs256(claims):
    return jwt.encode(claims, _priv, algorithm="RS256", headers={"kid": KID})


def sign_none(claims):
    # alg:none -> geen handtekening
    return jwt.encode(claims, key="", algorithm="none")


def tamper(token):
    # verander 1 teken in de handtekening -> handtekening klopt niet meer
    head, payload, sig = token.split(".")
    sig = ("A" if sig[0] != "A" else "B") + sig[1:]
    return ".".join([head, payload, sig])


def check(token, *, expected_nonce=NONCE, client=CLIENT, tenant=TENANT):
    strict_ok, strict_reason, _ = validate_id_token(
        token, tenant_id=tenant, client_id=client,
        expected_nonce=expected_nonce, strict=True, jwks=LOCAL_JWKS)
    weak_ok, weak_reason, _ = validate_id_token(
        token, tenant_id=tenant, client_id=client,
        expected_nonce=expected_nonce, strict=False, jwks=LOCAL_JWKS)
    return (strict_ok, strict_reason), (weak_ok, weak_reason)


def row(name, testplan, token, **kw):
    (s_ok, s_r), (w_ok, w_r) = check(token, **kw)
    verdict = lambda ok: "AANVAARD" if ok else "geweigerd"
    print(f"{name:<34}{testplan:<10}{verdict(s_ok):<12}{verdict(w_ok):<12}")
    return {"test": name, "testplan": testplan,
            "strict": verdict(s_ok), "strict_reden": s_r,
            "zwak": verdict(w_ok), "zwak_reden": w_r}


def main():
    print("=" * 78)
    print("OIDC ID-TOKEN-VALIDATIE -- resultaatmatrix (lokaal ondertekende tokens)")
    print("=" * 78)
    print(f"{'Testgeval':<34}{'Testplan':<10}{'STERKE RP':<12}{'ZWAKKE RP':<12}")
    print("-" * 78)

    results = []
    results.append(row("1. Geldig token (basislijn)", "4.2", sign_rs256(base_claims())))
    results.append(row("2. Verkeerde handtekening", "4.3", tamper(sign_rs256(base_claims()))))
    results.append(row("3. alg:none", "4.3", sign_none(base_claims())))
    results.append(row("4. Verkeerde aud (andere app)", "4.3", sign_rs256(base_claims(aud="andere-client-id"))))
    results.append(row("5. Verkeerde iss", "4.3", sign_rs256(base_claims(iss="https://evil.example/v2.0"))))
    results.append(row("6. Verlopen token (exp < nu)", "4.3", sign_rs256(base_claims(exp=NOW - 60))))
    results.append(row("7. Nonce ontbreekt", "4.4", sign_rs256({k: v for k, v in base_claims().items() if k != "nonce"})))
    results.append(row("8. Verkeerde nonce", "4.4", sign_rs256(base_claims(nonce="fout"))))

    print("-" * 78)
    print("9. Replay: zelfde geldige token tweemaal aangeboden ->")
    t = sign_rs256(base_claims())
    (a_ok, _), _ = check(t)
    (b_ok, _), _ = check(t)
    print(f"   STERKE RP aanvaardt beide keren: {a_ok and b_ok}  "
          f"(het ID-token zelf heeft GEEN replay-bescherming;")
    print("   de nonce bindt het aan EEN login-verzoek -> zie geval 7/8).")

    # --- optioneel: het echte Entra-token uit app.py ------------------------
    try:
        with open("captured_id_token.txt", encoding="utf-8") as f:
            real = f.read().strip()
    except FileNotFoundError:
        real = None
    if real:
        print("-" * 78)
        print("ECHT Entra-token (captured_id_token.txt), tegen de Entra-JWKS:")
        s_ok, s_r, _ = validate_id_token(real, tenant_id=TENANT, client_id=CLIENT,
                                         expected_nonce=None, strict=True)
        print(f"   basislijn (juiste aud)        : {'AANVAARD' if s_ok else 'geweigerd'}  ({s_r})")
        s_ok2, s_r2, _ = validate_id_token(real, tenant_id=TENANT, client_id="andere-client-id",
                                           expected_nonce=None, strict=True)
        print(f"   verkeerde aud (andere app)    : {'AANVAARD' if s_ok2 else 'geweigerd'}  ({s_r2})")

    with open("resultaten_harnas.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("-" * 78)
    print("Volledige redenen opgeslagen in resultaten_harnas.json")
    print("Verwacht: STERKE RP aanvaardt alleen geval 1; ZWAKKE RP aanvaardt alles.")


if __name__ == "__main__":
    main()
