# Kopieer dit bestand naar  config.py  en vul je eigen waarden in.
# config.py staat in .gitignore-stijl buiten de wiki: deel het niet publiek.

# Tenant-GUID van aplab.be (Entra > Overzicht > Tenant-id), of "aplab.be".
TENANT_ID = "<jouw-tenant-id>"

# Application (client) ID van je eigen app-registratie (stap: Entra-app aanmaken).
CLIENT_ID = "<app-registratie-client-id>"

# Leeg laten voor een PUBLIC client met PKCE (aanbevolen voor deze test).
# Vul alleen in als je de app als confidential client registreert.
CLIENT_SECRET = ""

# Moet exact overeenkomen met de redirect-URI in de app-registratie.
REDIRECT_URI = "http://localhost:5000/callback"

# True  = sterke relying party: handtekening, iss, aud, exp en nonce worden gecontroleerd.
# False = bewust ZWAK geconfigureerde relying party (testplan 4.5): niets wordt gecontroleerd.
STRICT_VALIDATION = True
