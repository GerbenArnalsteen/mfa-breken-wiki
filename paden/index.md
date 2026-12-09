---
title: "De vier paden"
nav_order: 5
has_children: true
---

# De vier paden

De opdracht somt twaalf losse items op. Methoden met dezelfde zwakte delen één aanvalstechniek, dus groepeerden we het werk in vier paden.

| Pad | Wat het test | Hoofdtooling | Status |
|---|---|---|---|
| [A — AiTM via de browser]({{ '/paden/pad-a/' | relative_url }}) | SMS, push, passkey en CBA getest; software-OTP en hardware-OTP niet | Evilginx3 | Getest en gedocumenteerd in PB-21 |
| [B — Tokendiefstal en WHFB]({{ '/paden/pad-b/' | relative_url }}) | PRT, refresh- en access-token; PIN tegenover wachtwoord | roadtx, AADInternals | Getest |
| [C — Proximity bij passkeys]({{ '/paden/pad-c/' | relative_url }}) | Passkey in Authenticator, dongle, WHFB als passkey | python-fido2, Authenticator | Getest en gedocumenteerd |
| [D — PKI en CBA]({{ '/paden/pad-d/' | relative_url }}) | Certificate-based authentication | Certipy | Getest en gedocumenteerd; bewijs van de MFA-omzeiling in de cloud nog niet sluitend |

Elke padpagina heeft dezelfde opbouw: kernvraag, opstelling, aanvallen, resultaten en status.
