---
title: "Bronnen"
nav_order: 6
parent: "Naslag"
---

# Bronnen

**Standaarden**

- RFC 6749 — The OAuth 2.0 Authorization Framework
- RFC 7636 — Proof Key for Code Exchange (PKCE)
- RFC 8628 — OAuth 2.0 Device Authorization Grant
- RFC 9700 — Best Current Practice for OAuth 2.0 Security
- RFC 6238 — TOTP: Time-Based One-Time Password Algorithm
- OpenID Connect Core 1.0
- SAML 2.0 Technical Overview (OASIS)
- W3C Web Authentication (WebAuthn) en FIDO CTAP 2
- NIST FIPS 203, 204 en 205; NIST IR 8547 (overgang naar post-quantumcryptografie)

**Microsoft-documentatie**

- Microsoft Learn — Primary Refresh Token, refresh tokens, Token Protection in Conditional Access
- Microsoft Learn — Windows Hello for Business, TPM anti-hammering, Entra smart lockout
- Microsoft Learn — Entra certificate-based authentication

**Onderzoek en tooling**

- Dirk-jan Mollema — ROADtools en onderzoek naar PRT en toestelregistratie (dirkjanm.io)
- Nestori Syynimaa — AADInternals (aadinternals.com)
- SpecterOps — Certified Pre-Owned (ESC-reeks voor AD CS)
- Kuba Gretzky — Evilginx (GitHub `kgretzky/evilginx2`)
- Fabian Bader — TokenTacticsV2 (GitHub `f-bader/TokenTacticsV2`)
- Oliver Lyak — Certipy (GitHub `ly4k/Certipy`)
- Yubico — python-fido2 en YubiKey Manager
- MITRE ATT&CK — Evilginx (S9003)
- Expel — analyse en rechtzetting van de PoisonSeed-claim over FIDO2-relaying

**Achtergrond bij OAuth en tokendiefstal**

- Auth0, Okta, Curity, Duende — uitleg van de protocollen en het verschil tussen OAuth en OIDC
- Proofpoint, Sophos/Secureworks, CSO Online, Infosecurity Magazine — device code phishing en Storm-2372
- HYPR, NetSPI, Deepwatch, Microsoft Security Blog — AiTM en Evilginx
- Doyensec, Praetorian — code-onderschepping, `redirect_uri` en PKCE
- Obsidian Security — consent phishing en het incident bij Salesloft-Drift
- Xintra, dirkjanm.io — tokentypes in Entra ID en PRT-phishing

**Labomgeving**

- Broadcom — VMware Workstation Pro, gratis sinds november 2024; een vTPM vereist VM-encryptie
- Microsoft — Microsoft 365 Developer Program: de gratis E5-sandbox is sinds februari 2024 beperkt
- Yubico — knowledgebase over het doorgeven van een YubiKey aan een VMware-gast

{: .todo }
> Bronnen aanvullen met exacte URL's en raadpleegdatum, en met de bronnen van Pad A, C en D.
