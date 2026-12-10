---
title: "Verslagen"
nav_order: 10
---

# Verslagen

De verslagen van het project, in het sjabloon van AP Hogeschool. Een klik op de titel opent de PDF in de browser.

De wiki bevat de volledige uitwerking: elke stap, elk commando en elke screenshot. De verslagen zijn de beknopte, afgewerkte versie daarvan. Ze verwijzen voor de details naar de playbooks in deze wiki.

## Eindrapport

| Verslag | Inhoud | Pagina's |
|---|---|---|
| [Technisch eindrapport]({{ '/assets/verslagen/Eindrapport-MFA-breken.pdf' | relative_url }}) | Alle protocollen, tokens, MFA-methoden, verdedigingen, quantumanalyse, scorekaart en aanbevelingen | 49 |

## Deelverslagen per protocol

| Verslag | Kern | Status | Pagina's |
|---|---|---|---|
| [Certificate-based authentication (CBA)]({{ '/assets/verslagen/Protocol-CBA.pdf' | relative_url }}) | Hield stand tegen de AiTM-proxy; een kwetsbare certificaattemplate (ESC1) gaf een certificaat op andermans naam | Getest | 5 |
| [SAML]({{ '/assets/verslagen/Protocol-SAML.pdf' | relative_url }}) | Biedt zelf geen bescherming tegen een proxy; Golden SAML theoretisch uitgewerkt | Analyse | 3 |
| [OAuth 2.0]({{ '/assets/verslagen/Protocol-OAuth2.pdf' | relative_url }}) | Device code phishing geslaagd; geblokkeerd met Conditional Access; familietokens | Getest | 6 |
| [OpenID Connect (OIDC)]({{ '/assets/verslagen/Protocol-OIDC.pdf' | relative_url }}) | Zo sterk als de validatie van het ID-token in de applicatie | Getest | 5 |

## Deelverslagen per MFA-methode

| Verslag | Kern | Score | Status | Pagina's |
|---|---|---|---|---|
| [MFA met SMS]({{ '/assets/verslagen/MFA-SMS.pdf' | relative_url }}) | Omzeild via de AiTM-proxy | 2 | Getest | 4 |
| [MFA met software-OTP]({{ '/assets/verslagen/MFA-Software-OTP.pdf' | relative_url }}) | Een code die door te sturen is, zoals SMS | 3 | Analyse | 3 |
| [MFA met hardware-OTP]({{ '/assets/verslagen/MFA-Hardware-OTP.pdf' | relative_url }}) | Betere opslag van de seed, even phishbaar | 3,5 | Analyse | 3 |
| [MFA met Microsoft Authenticator (push)]({{ '/assets/verslagen/MFA-Authenticator-push.pdf' | relative_url }}) | Omzeild via de AiTM-proxy, ook met number matching | 3,5 | Getest | 4 |
| [Passwordless MFA (phone sign-in)]({{ '/assets/verslagen/MFA-Passwordless.pdf' | relative_url }}) | Geen wachtwoord meer, wel door te sturen | 4,5 | Analyse | 3 |
| [Passkey met Windows Hello for Business]({{ '/assets/verslagen/MFA-WHFB.pdf' | relative_url }}) | Sleutels niet te stelen, token wel te gebruiken; Token Protection blokkeert dat; via een AiTM-proxy houdt Windows Hello stand, het wachtwoord ernaast niet | 8 | Getest | 6 |
| [Passkey met Microsoft Authenticator]({{ '/assets/verslagen/MFA-Passkey-Authenticator.pdf' | relative_url }}) | Niet gephisht; nabijheid betekent Bluetooth-bereik | 7,5 | Getest | 5 |
| [Passkey met hardware dongle]({{ '/assets/verslagen/MFA-Passkey-hardware-dongle.pdf' | relative_url }}) | Weigert een namaakdomein; aanraking vereist | 8 | Getest | 4 |

De scores en hun opbouw staan op de [scorekaart]({{ '/resultaten/scorekaart/' | relative_url }}).

## Opbouw van een deelverslag

Elk deelverslag heeft dezelfde indeling:

1. Inleiding
2. Werking
3. Aanvalsoppervlak
4. Uitgevoerde aanval of analyse
5. Verdediging
6. Quantumbestendigheid
7. Score en motivatie (MFA-methoden) of bevinding (protocollen)
8. Conclusie
9. Verdere documentatie

{: .note }
> De verslagen zijn opgebouwd uit de inhoud van deze wiki op 10 december 2026. Wijzigt de wiki daarna, dan lopen de verslagen achter tot ze opnieuw gemaakt worden.
