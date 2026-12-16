"""
Interesse bancario mensile (Fase F, decima tornata): vedi
typeclasses/scripts.py (InteresseBancarioScript) per il timer e
commands/cthulhu_bank.py per i comandi deposit/withdraw/balance.

TASSO_INTERESSE confermato ESATTO dalla scansione esaustiva del sito
originale (2026-09-12, vedi research/REPORT.md): l'1% al mese non era
una scelta di design arbitraria come pensavamo, ma il valore vero.
"""

from world.lingua import T

TASSO_INTERESSE = 0.01  # 1% al "mese" (vedi InteresseBancarioScript) - confermato dalla fonte

# Audit del 15 dicembre 2026 (ECO-18), decisioni dell'utente. Il «mese»
# di InteresseBancarioScript e' un giorno reale: 1% composto al giorno,
# senza tetto e con un minimo di 1 oro, faceva crescere un conto di 36
# volte l'anno (e 1 oro del 100% al giorno), anche per chi non giocava
# piu'.
INTERESSE_MASSIMO_GIORNALIERO = 10      # oro: tetto all'interesse di ogni accredito (uno al giorno)
GIORNI_INATTIVITA_SENZA_INTERESSI = 30  # chi non entra da piu' di tanti giorni non matura interessi


def calcola_interesse(saldo):
    """L'interesse di un accredito su `saldo`: TASSO_INTERESSE, senza
    minimo (sotto i 100 oro non matura nulla) e al massimo
    INTERESSE_MASSIMO_GIORNALIERO."""
    if not saldo or saldo <= 0:
        return 0
    return min(INTERESSE_MASSIMO_GIORNALIERO, int(saldo * TASSO_INTERESSE))


def e_attivo(personaggio, adesso=None):
    """Vero se chi gioca questo personaggio e' collegato, o e' entrato
    negli ultimi GIORNI_INATTIVITA_SENZA_INTERESSI giorni (l'ultimo
    accesso dell'account, account.last_login). Un personaggio mai
    giocato da nessun account non conta come attivo."""
    from datetime import timedelta

    from django.utils import timezone

    try:
        if personaggio.sessions.count():
            return True
    except Exception:
        pass
    adesso = adesso or timezone.now()
    ultimo = None
    # La data dell'ultimo ingresso in gioco, scritta da at_post_puppet: c'e'
    # anche quando il personaggio e' scollegato. Evennia, all'uscita, toglie
    # il legame con l'account (del obj.account), quindi db_account non basta.
    ultimo_accesso = personaggio.attributes.get("ultimo_accesso", default=None)
    if ultimo_accesso:
        ultimo = ultimo_accesso
    else:
        # personaggi entrati l'ultima volta prima di questa versione
        account = personaggio.db_account or _account_di(personaggio)
        ultimo = getattr(account, "last_login", None) if account else None
    if not ultimo:
        return False
    return adesso - ultimo <= timedelta(days=GIORNI_INATTIVITA_SENZA_INTERESSI)


def _account_di(personaggio):
    """L'account che ha il personaggio fra i suoi giocabili, o None."""
    from evennia.accounts.models import AccountDB

    for account in AccountDB.objects.all():
        try:
            if personaggio in account.characters.all():
                return account
        except Exception:
            continue
    return None


def applica_interesse_a_tutti():
    """Aggiunge l'interesse all'Oro in banca di ogni personaggio che ne
    ha. Chiamata dal tick di InteresseBancarioScript."""
    from evennia.objects.models import ObjectDB

    personaggi = ObjectDB.objects.filter(
        db_typeclass_path="typeclasses.characters.Character"
    )
    for personaggio in personaggi:
        saldo = personaggio.db.banca or 0
        interesse = calcola_interesse(saldo)
        if interesse <= 0 or not e_attivo(personaggio):
            continue
        personaggio.db.banca = saldo + interesse
        personaggio.msg(
            T("La tua banca accredita {interesse} oro di interessi (nuovo saldo: {saldo}).",
              "Your bank credits you {interesse} gold in interest (new balance: {saldo}).").format(
                interesse=interesse, saldo=personaggio.db.banca)
        )


def avvia_interesse_bancario():
    """Crea lo script globale se non e' gia' in esecuzione (idempotente,
    come tutti i builder di questa fase)."""
    from evennia.scripts.models import ScriptDB

    esistente = ScriptDB.objects.filter(db_key="interesse_bancario")
    if esistente:
        return esistente[0]

    from evennia.utils import create
    return create.create_script("typeclasses.scripts.InteresseBancarioScript")
