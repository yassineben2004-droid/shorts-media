"""Da lanciare UNA volta sul tuo computer per ottenere il refresh token.
1) pip install google-auth-oauthlib
2) metti client_secret.json (scaricato da Google Cloud) in questa cartella
3) python get_token.py  -> si apre il browser, accedi con l'account del canale Bouncy Notes
"""
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", ["https://www.googleapis.com/auth/youtube.upload"])
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
print("\nCopia questi tre valori nei GitHub Secrets:\n")
print("YT_CLIENT_ID     =", creds.client_id)
print("YT_CLIENT_SECRET =", creds.client_secret)
print("YT_REFRESH_TOKEN =", creds.refresh_token)
