"""
Modello di secret_settings.py: copialo in secret_settings.py (che git
ignora) e metti i valori veri. Qui stanno solo i segnaposto.

    cp server/conf/secret_settings.esempio.py server/conf/secret_settings.py

Template of secret_settings.py: copy it to secret_settings.py (ignored by
git) and put the real values there. Only placeholders here.
"""

# Una chiave lunga e casuale, diversa per ogni installazione. Per generarne una:
# A long random key, different for every installation. To generate one:
#   python3 -c "import secrets; print(secrets.token_urlsafe(50))"
SECRET_KEY = "cambiami-change-me"

# Notifiche email allo staff per i nuovi account (facoltative: con la password
# vuota l'invio si salta, vedi world/notifiche.py).
# Email notifications to the staff about new accounts (optional: with an empty
# password nothing is sent, see world/notifiche.py).
EMAIL_HOST_USER = ""
EMAIL_HOST_PASSWORD = ""
DEFAULT_FROM_EMAIL = "CthulhuMud <noreply@example.com>"  # non tradurre
