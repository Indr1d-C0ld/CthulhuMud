"""
Notifiche email allo staff (Fase K, pre-release, punto 2 della checklist
dell'utente): al momento solo la notifica di nuova registrazione
account, inviata a STAFF_NOTIFICATION_EMAIL tramite il relay SMTP Brevo
gia' configurato in server/conf/settings.py / secret_settings.py.

Fallisce in modo silenzioso (solo un log server) se le credenziali non
sono ancora state inserite o se l'invio fallisce per qualsiasi motivo:
un problema di posta non deve MAI impedire la creazione di un account.
"""

from django.conf import settings

from evennia.utils import logger


def notifica_nuovo_account(username, indirizzo_ip):
    if not getattr(settings, "NOTIFY_STAFF_ON_NEW_ACCOUNT", False):
        return
    if not getattr(settings, "EMAIL_HOST_PASSWORD", ""):
        logger.log_info(
            "Notifica nuovo account saltata (EMAIL_HOST_PASSWORD non configurato in "
            "secret_settings.py)."
        )
        return

    destinatario = getattr(settings, "STAFF_NOTIFICATION_EMAIL", None)
    if not destinatario:
        return

    # Analisi del 13 dicembre 2026: send_mail() e' sincrono e girava nel
    # thread del reattore di Twisted, cioe' quello che fa girare l'intero
    # gioco. Finche' il relay SMTP non rispondeva, ogni giocatore restava
    # fermo; e non c'era nemmeno un timeout. Ora l'invio va in un thread a
    # parte (deferToThread) e settings.py fissa EMAIL_TIMEOUT.
    from twisted.internet.threads import deferToThread

    d = deferToThread(_invia, username, indirizzo_ip, destinatario)
    d.addErrback(lambda fallimento: logger.log_err(
        f"Invio della notifica email di nuova registrazione fallito: {fallimento.getErrorMessage()}"
    ))


def _invia(username, indirizzo_ip, destinatario):
    """Il vero invio, eseguito fuori dal thread del reattore."""
    try:
        from django.core.mail import send_mail

        send_mail(
            # email allo staff: resta in italiano
            subject=f"[CthulhuMud] Nuova registrazione: {username}",  # non tradurre
            message=(
                f"E' stato appena creato un nuovo account su CthulhuMud.\n\n"  # non tradurre
                f"Nome utente: {username}\n"
                f"Indirizzo IP: {indirizzo_ip}\n"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[destinatario],
            fail_silently=False,
        )
    except Exception:
        logger.log_trace("Invio della notifica email di nuova registrazione fallito.")
