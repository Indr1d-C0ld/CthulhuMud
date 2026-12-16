"""
Le azioni della regia: POST /azione con {"tipo": ..., ...}.

Ogni azione restituisce un dizionario {"ok": True, "testo": "...", ...}
oppure solleva Errore (che il servizio trasforma in {"errore": ...} con
il suo codice). Ogni azione riuscita o fallita finisce nel registro degli
eventi con tipo "admin".

I testi di risposta sono per l'amministratore (solo italiano). Cio' che
arriva ai GIOCATORI (annunci, messaggi, avvisi) e' bilingue con T(), e
ciascuno lo legge nella sua lingua.
"""

import inspect

import evennia

from world.lingua import T
from world.regia import dati, eventi, regolazioni


class Errore(Exception):
    def __init__(self, testo, codice=400):
        super().__init__(testo)
        self.testo = testo
        self.codice = codice


def _richiesto(corpo, campo):
    valore = corpo.get(campo)
    if valore is None or (isinstance(valore, str) and not valore.strip()):
        raise Errore(f"manca il campo '{campo}'")  # non tradurre
    return valore


def _stringa(corpo, campo):
    """Un campo di testo obbligatorio. Audit del 15 dicembre 2026 (REG-11):
    prima un numero, una lista o un oggetto JSON diventavano testo con
    str() (`["py", "1"]` eseguito come comando)."""
    valore = _richiesto(corpo, campo)
    if not isinstance(valore, str):
        raise Errore(f"il campo '{campo}' deve essere un testo")  # non tradurre
    return valore


def _stringa_facoltativa(corpo, campo):
    valore = corpo.get(campo)
    if valore is None:
        return ""
    if not isinstance(valore, str):
        raise Errore(f"il campo '{campo}' deve essere un testo")  # non tradurre
    return valore.strip()


def _testo_giocatore(corpo, campo_it="it", campo_en="en"):
    """Il testo bilingue di un annuncio o messaggio: senza inglese, a
    tutti l'italiano."""
    it = _stringa(corpo, campo_it).strip()
    en = _stringa_facoltativa(corpo, campo_en) or None
    return T(it, en or it)


def _personaggio(corpo):
    try:
        return dati.trova_personaggio(_richiesto(corpo, "personaggio_id"))
    except dati.NonTrovato as err:
        raise Errore(str(err), 404)


def _account(corpo):
    try:
        return dati.trova_account(_richiesto(corpo, "account_id"))
    except dati.NonTrovato as err:
        raise Errore(str(err), 404)


# ---------------------------------------------------------------- annunci


def annuncio(corpo):
    testo = _testo_giocatore(corpo)
    messaggio = T("|y[Annuncio dell'amministrazione]|n {testo}",
                  "|y[Announcement from the administration]|n {testo}").format(testo=testo)
    sessioni = [s for s in evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True)]
    for s in sessioni:
        try:
            s.msg(messaggio)
        except Exception:
            continue
    return {"ok": True, "testo": f"annuncio inviato a {len(sessioni)} sessioni", "sessioni": len(sessioni)}  # non tradurre


def messaggio(corpo):
    p = _personaggio(corpo)
    if not p.sessions.count():
        raise Errore(f"{p.key} non e' collegato: il messaggio andrebbe perso", 409)  # non tradurre
    testo = _testo_giocatore(corpo)
    p.msg(T("|m[Messaggio dall'amministrazione]|n {testo}",
            "|m[Message from the administration]|n {testo}").format(testo=testo))
    return {"ok": True, "testo": f"messaggio inviato a {p.key}"}  # non tradurre


# -------------------------------------------------------------- moderazione


def espelli(corpo):
    motivo = _stringa_facoltativa(corpo, "motivo")
    bersagli = []
    if corpo.get("sessid") is not None:
        # Audit del 15 dicembre 2026 (REG-11): niente true, 1.9 o cifre non ASCII
        sessid = dati._intero(corpo["sessid"], None)
        if sessid is None:
            raise Errore("sessid non valido")  # non tradurre
        bersagli = [s for s in evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True)
                    if s.sessid == sessid]
        nome = f"sessione {sessid}"  # non tradurre
    else:
        account = _account(corpo)
        bersagli = list(evennia.SESSION_HANDLER.sessions_from_account(account))
        nome = account.key
    if not bersagli:
        raise Errore(f"{nome}: nessuna sessione collegata", 409)  # non tradurre
    avviso = T("Sei stato disconnesso dall'amministrazione.\n",
               "You have been disconnected by the administration.\n")
    if motivo:
        avviso += T("\nMotivo indicato: {motivo}", "\nReason given: {motivo}").format(motivo=motivo)
    for s in bersagli:
        try:
            s.msg(avviso)
            if s.account:
                s.account.disconnect_session_from_account(s, motivo)
            else:
                s.sessionhandler.disconnect(s, motivo)
        except Exception:
            continue
    return {"ok": True, "testo": f"{nome}: {len(bersagli)} sessioni chiuse"}  # non tradurre


def congela(corpo, attivo=True):
    p = _personaggio(corpo)
    p.db.frozen = bool(attivo)
    if attivo:
        # Audit del 15 dicembre 2026 (LIN-11f): «da un Immortale», non «da uno»
        p.msg(T("|rSei stato/a congelato/a da un Immortale: non puoi piu' agire.|n",
                "|rYou have been frozen by an Immortal: you can no longer act.|n"))
        return {"ok": True, "testo": f"{p.key} congelato"}  # non tradurre
    p.msg(T("|gPuoi di nuovo agire.|n", "|gYou can act again.|n"))
    return {"ok": True, "testo": f"{p.key} scongelato"}  # non tradurre


def banna(corpo):
    """Come BAN: per nome (dell'account) o per indirizzo. Le regole stanno
    in world/ban.py, comuni con il comando BAN (audit del 15 dicembre 2026,
    SIS-2, ACC-7, REG-9): IPv4 anche con *, reti CIDR, IPv6. Il ban chiude
    subito le sessioni connesse che ci ricadono."""
    from world import ban as bandi

    motivo = _stringa_facoltativa(corpo, "motivo")
    lista = bandi.lista()
    if corpo.get("account_id") is not None:
        account = _account(corpo)
        if account.is_superuser:
            raise Errore("non si puo' bandire il superutente", 403)  # non tradurre
        if bandi.gia_presente(nome=account.key, voci=lista):
            raise Errore(f"{account.key} e' gia' bandito", 409)  # non tradurre
        lista.append(bandi.nuova_voce(nome=account.key, motivo=motivo))
        descrizione = f"account {account.key}"  # non tradurre
    else:
        testo = _stringa(corpo, "indirizzo").strip()
        indirizzo = bandi.interpreta_indirizzo(testo)
        if not indirizzo:
            raise Errore("indirizzo non valido: serve un IPv4 (anche con *), una rete CIDR o un IPv6")  # non tradurre
        if bandi.e_loopback(indirizzo):
            raise Errore("non si bandisce un indirizzo locale: da li' passano sito e client web", 403)  # non tradurre
        if bandi.gia_presente(indirizzo=indirizzo, voci=lista):
            raise Errore(f"{indirizzo} e' gia' bandito", 409)  # non tradurre
        lista.append(bandi.nuova_voce(indirizzo=indirizzo, motivo=motivo))
        descrizione = f"indirizzo {indirizzo}"  # non tradurre
    bandi.salva(lista)
    chiuse = bandi.disconnetti_banditi()
    testo = f"{descrizione} bandito"  # non tradurre
    if chiuse:
        testo += f", sessioni chiuse: {chiuse}"  # non tradurre
    return {"ok": True, "testo": testo, "sessioni_chiuse": chiuse}


def sbanna(corpo):
    from world import ban as bandi

    lista = bandi.lista()
    if corpo.get("account_id") is not None:
        account = _account(corpo)
        nome = bandi.normalizza_nome(account.key)
        restanti = [b for b in lista if bandi.campi(b)[0] != nome]
        descrizione = f"account {account.key}"  # non tradurre
    else:
        testo = _stringa(corpo, "indirizzo").strip()
        indirizzo = bandi.interpreta_indirizzo(testo) or testo.lower()
        restanti = [b for b in lista
                    if not bandi.campi(b)[1]
                    or (bandi.interpreta_indirizzo(bandi.campi(b)[1]) or bandi.campi(b)[1]) != indirizzo]
        descrizione = f"indirizzo {indirizzo}"  # non tradurre
    if len(restanti) == len(lista):
        raise Errore(f"{descrizione}: nessun ban da togliere", 404)  # non tradurre
    bandi.salva(restanti)
    return {"ok": True, "testo": f"{descrizione} riammesso"}  # non tradurre


def wizlock(corpo):
    from evennia.server.models import ServerConfig

    if "attivo" not in corpo:
        raise Errore("manca il campo 'attivo'")  # non tradurre
    # Audit del 15 dicembre 2026 (REG-11): "false" (una stringa) valeva vero
    attivo = corpo["attivo"]
    if not isinstance(attivo, bool):
        raise Errore("il campo 'attivo' deve essere true o false")  # non tradurre
    ServerConfig.objects.conf("wizlock", attivo)
    return {"ok": True, "testo": "WIZLOCK attivo" if attivo else "WIZLOCK disattivo"}  # non tradurre


# --------------------------------------------------------------- personaggi


def teletrasporta(corpo):
    p = _personaggio(corpo)
    try:
        destinazione = dati.trova_stanza(_richiesto(corpo, "stanza_id"))
    except dati.NonTrovato as err:
        raise Errore(str(err), 404)
    if p.location is None:
        # non collegato: Evennia lo rimette nel mondo al prossimo accesso,
        # nella stanza in cui si era scollegato
        p.db.prelogout_location = destinazione
        return {"ok": True, "testo": f"{p.key} non e' collegato: entrera' in {destinazione.key}"}  # non tradurre
    if p.db.combat_target is not None:
        p.ferma_combattimento()
    p.msg(T("|yUna forza invisibile ti afferra e ti trasporta altrove.|n",
            "|yAn invisible force seizes you and carries you elsewhere.|n"))
    if not p.move_to(destinazione, quiet=False, move_type="teleport"):
        raise Errore(f"spostamento di {p.key} non riuscito", 500)  # non tradurre
    return {"ok": True, "testo": f"{p.key} spostato in {destinazione.key}"}  # non tradurre


def ristora(corpo):
    from world.staff import restaura

    p = _personaggio(corpo)
    if p.db.combat_target is not None:
        p.ferma_combattimento()
    restaura(p)
    if p.db.sanity_max is not None:
        p.db.sanity = p.db.sanity_max
    p.msg(T("|gUn'ondata di sollievo ti attraversa: sei di nuovo in piene forze.|n",
            "|gA wave of relief washes over you: you are back at full strength.|n"))
    try:
        from world.gmcp import invia_vitali

        invia_vitali(p)
    except Exception:
        pass
    return {"ok": True, "testo": f"{p.key} ristorato"}  # non tradurre


# ------------------------------------------------------------------ account


LIVELLI_PERMESSO = ("Player", "Helper", "Builder", "Admin", "Developer")


def permesso(corpo):
    from django.conf import settings

    account = _account(corpo)
    # Audit del 15 dicembre 2026 (REG-12): un clic sbagliato declassava il
    # superutente (#1), come BANNA invece gia' impediva.
    if account.is_superuser:
        raise Errore("il permesso del superutente non si cambia dal pannello", 403)  # non tradurre
    livello = _stringa(corpo, "livello").strip().capitalize()
    if livello not in LIVELLI_PERMESSO:
        raise Errore(f"livello non valido: uno fra {', '.join(LIVELLI_PERMESSO)}")  # non tradurre
    gerarchia = {p.lower() for p in settings.PERMISSION_HIERARCHY}
    for attuale in list(account.permissions.all()):
        if attuale.lower() in gerarchia:
            account.permissions.remove(attuale)
    account.permissions.add(livello)
    return {"ok": True, "testo": f"{account.key}: permesso {livello}"}  # non tradurre


def password(corpo):
    account = _account(corpo)
    nuova = _stringa(corpo, "nuova")
    try:
        valida, errore = account.validate_password(nuova, account=account)
    except Exception:
        valida, errore = len(nuova) >= 8, None
    if not valida:
        dettagli = "; ".join(str(e) for e in (getattr(errore, "messages", None) or [errore])) if errore else ""
        raise Errore(f"password non accettata{': ' + dettagli if dettagli else ''}")  # non tradurre
    account.set_password(nuova)
    account.save()
    # Audit del 15 dicembre 2026 (REG-12): chi era gia' dentro restava
    # dentro anche dopo il cambio di password di un account compromesso. Le
    # sessioni aperte si chiudono, a meno di "disconnetti": false.
    chiuse = 0
    if corpo.get("disconnetti", True) is not False:
        for sessione in list(evennia.SESSION_HANDLER.sessions_from_account(account)):
            sessione.msg(T("|yLa password del tuo account e' stata cambiata dall'amministrazione: rientra con quella nuova.|n",
                           "|yYour account password was changed by the administration: log in again with the new one.|n"))
            evennia.SESSION_HANDLER.disconnect(sessione, "password cambiata")  # non tradurre
            chiuse += 1
    testo = f"{account.key}: password cambiata"  # non tradurre
    if chiuse:
        testo += f", sessioni chiuse: {chiuse}"  # non tradurre
    return {"ok": True, "testo": testo, "sessioni_chiuse": chiuse}


def lingua(corpo):
    from world.lingua import imposta_lingua_account, normalizza

    account = _account(corpo)
    scelta = normalizza(_stringa(corpo, "lingua"))
    if scelta not in ("it", "en"):
        raise Errore("lingua non valida: it oppure en")  # non tradurre
    imposta_lingua_account(account, scelta)
    return {"ok": True, "testo": f"{account.key}: lingua {scelta}"}  # non tradurre


# ------------------------------------------------------------------- mondo


def riarma_script(corpo):
    from evennia.scripts.models import ScriptDB

    chiave = _stringa(corpo, "chiave").strip()
    trovati = list(ScriptDB.objects.filter(db_key=chiave, db_obj__isnull=True, db_account__isnull=True))
    if not trovati:
        raise Errore(f"script globale {chiave} non trovato", 404)  # non tradurre
    riavviati = 0
    for script in trovati:
        # interval=None conserva quello gia' impostato (come il battito in
        # server/conf/at_server_startstop.py)
        script.start(force_restart=True)
        riavviati += 1
    prossimo = trovati[0].time_until_next_repeat()
    return {"ok": True, "testo": f"{chiave} riavviato (prossimo giro fra {prossimo} s)",  # non tradurre
            "prossimo_s": prossimo}


def regolazione(corpo):
    chiave = _stringa(corpo, "chiave")
    if "valore" not in corpo:
        raise Errore("manca il campo 'valore'")  # non tradurre
    try:
        prima, dopo = regolazioni.imposta(chiave, corpo["valore"])
    except KeyError:
        raise Errore(f"regolazione {chiave} sconosciuta", 404)  # non tradurre
    except ValueError as err:
        raise Errore(f"{chiave}: {err}")
    return {"ok": True, "testo": f"{chiave}: {prima} -> {dopo}", "valore": dopo}


def ripristina_regolazione(corpo):
    chiave = _stringa(corpo, "chiave")
    try:
        prima, dopo = regolazioni.ripristina(chiave)
    except KeyError:
        raise Errore(f"regolazione {chiave} sconosciuta", 404)  # non tradurre
    return {"ok": True, "testo": f"{chiave}: {prima} -> {dopo} (predefinito)", "valore": dopo}  # non tradurre


# Audit del 15 dicembre 2026 (REG-7): una costruzione alla volta. Il
# comando COSTRUISCIMONDO parte mezzo secondo dopo il suo avviso: in quel
# mezzo secondo, o mentre gira, la regia non ne lancia un'altra.
COSTRUZIONE_IN_CORSO = [False]

# Revisione della tornata 6: la costruzione blocca il reattore, e le richieste
# arrivate nel frattempo (un secondo COSTRUISCIMONDO dal gioco o dalla regia)
# restano in coda e si leggono solo alla fine. Se la guardia si abbassasse
# subito, quelle troverebbero via libera e il gioco si fermerebbe due volte.
# Si abbassa un attimo dopo: prima il reattore smaltisce la coda.
ATTESA_FINE_COSTRUZIONE = 2.0


def fine_costruzione():
    """Abbassa la guardia della costruzione dopo ATTESA_FINE_COSTRUZIONE
    secondi, quando le richieste rimaste in coda sono gia' state lette."""
    from twisted.internet import reactor

    def abbassa():
        COSTRUZIONE_IN_CORSO[0] = False

    try:
        reactor.callLater(ATTESA_FINE_COSTRUZIONE, abbassa)
    except Exception:
        abbassa()


def costruisci_mondo(corpo):
    from world.costruisci_mondo import costruisci_mondo as costruisci, testo_fase

    if COSTRUZIONE_IN_CORSO[0]:
        raise Errore("una costruzione del mondo e' gia' in corso", 409)  # non tradurre
    COSTRUZIONE_IN_CORSO[0] = True
    try:
        esito = costruisci(verboso=False)
    finally:
        fine_costruzione()
    fasi = [{"etichetta": dati._it(etichetta), "creati": creati, "descrizione": dati._it(testo_fase(descrizione))}
            for etichetta, creati, descrizione in esito.get("fasi", [])]
    errori = [{"fase": dati._it(e[0]), "errore": dati._it(e[-1])} for e in esito.get("errori", [])]
    righe = [f"Oggetti: {esito['oggetti_prima']} -> {esito['oggetti_dopo']} (creati: {esito['creati']})"]  # non tradurre
    righe += [f"  +{f['creati']}  {f['etichetta']} - {f['descrizione']}" for f in fasi if f["creati"]]
    if esito.get("script_creati"):
        righe.append("  script globali avviati: " + ", ".join(dati._it(s) for s in esito["script_creati"]))  # non tradurre
    if esito.get("recuperi_seconda_passata"):
        righe.append(f"  ATTENZIONE: {esito['recuperi_seconda_passata']} oggetti creati alla seconda passata")  # non tradurre
    if errori:
        righe.append(f"{len(errori)} fasi in errore:")  # non tradurre
        righe += [f"  {e['fase']}: {e['errore']}" for e in errori]
    else:
        righe.append("Nessun errore.")  # non tradurre
    if not esito.get("creati") and not esito.get("script_creati"):
        righe.append("Nulla da creare: il mondo e' allineato al codice.")  # non tradurre
    return {
        "ok": not errori, "testo": "\n".join(righe), "fasi": fasi, "errori": errori,
        "oggetti_prima": esito.get("oggetti_prima"), "oggetti_dopo": esito.get("oggetti_dopo"),
        "creati": esito.get("creati"),
        "script_creati": [dati._it(s) for s in esito.get("script_creati", [])],
    }


# ------------------------------------------------------------------- canali


def _canale(corpo):
    try:
        return dati.trova_canale(_stringa(corpo, "canale"))
    except dati.NonTrovato as err:
        raise Errore(str(err), 404)


def canale_silenzia(corpo, attivo=True):
    canale = _canale(corpo)
    account = _account(corpo)
    ids = list(canale.attributes.get("regia_silenziati", default=None) or [])
    if attivo:
        if account.id in ids:
            raise Errore(f"{account.key} e' gia' silenziato su {canale.key}", 409)  # non tradurre
        ids.append(account.id)
    else:
        if account.id not in ids:
            raise Errore(f"{account.key} non e' silenziato su {canale.key}", 409)  # non tradurre
        ids.remove(account.id)
    canale.attributes.add("regia_silenziati", ids)
    if attivo:
        account.msg(T("|rL'amministrazione ti ha tolto la parola sul canale {canale}.|n",
                      "|rThe administration has silenced you on the {canale} channel.|n").format(canale=canale.key))
        return {"ok": True, "testo": f"{account.key} silenziato su {canale.key}"}  # non tradurre
    account.msg(T("|gPuoi di nuovo scrivere sul canale {canale}.|n",
                  "|gYou can write on the {canale} channel again.|n").format(canale=canale.key))
    return {"ok": True, "testo": f"{account.key} riabilitato su {canale.key}"}  # non tradurre


def silenziato_su_canale(canale, mittenti):
    """True se uno dei mittenti (personaggi o account) e' silenziato
    dall'amministrazione sul canale. Usato da typeclasses/channels.py."""
    ids = canale.attributes.get("regia_silenziati", default=None)
    if not ids:
        return False
    for mittente in mittenti or []:
        account = mittente if not hasattr(mittente, "location") else getattr(mittente, "account", None)
        if account is not None and getattr(account, "id", None) in ids:
            return True
    return False


def canale_annuncio(corpo):
    canale = _canale(corpo)
    testo = _stringa(corpo, "testo").strip()
    canale.msg(f"Regia: {testo}")  # non tradurre (nome del mittente)
    return {"ok": True, "testo": f"messaggio inviato su {canale.key}"}  # non tradurre


# ------------------------------------------------------------------ comando

# Comandi rifiutati: eseguono codice arbitrario, spengono o azzerano il
# server, o aprono editor e menu che senza un vero client resterebbero
# appesi. Si confronta la chiave del comando trovato (e i suoi alias),
# non solo la parola scritta, cosi' gli alias italiani non li aggirano.
COMANDI_RIFIUTATI = {
    "py", "!", "batchcode", "batchcommand", "batchcommands", "shutdown", "reset", "reload",
    "charcreate", "chardelete", "olc", "quit", "ic", "ooc", "puppet", "unpuppet",
    # Audit del 15 dicembre 2026 (REG-1): FORCE fa eseguire un altro comando
    # (e i nick, che Evennia applica proprio in execute_cmd) senza passare da
    # questo filtro: "force me = py ..." eseguiva codice, "force me = @reload"
    # ricaricava il server. SERVICE fermava l'API stessa della regia.
    "force", "service", "services",
}

# Audit del 15 dicembre 2026 (REG-2): i comandi che portano una password
# nel testo la lasciavano in chiaro nel registro del pannello, negli eventi
# e nel server.log. Dalla console si rifiutano: per le password c'e'
# l'azione `password`, che la oscura.
COMANDI_CON_PASSWORD = {"userpassword", "password", "newpassword"}


def oscura_comando(testo):
    """Il testo di un comando da scrivere nei registri: per i comandi con
    una password resta solo il nome."""
    testo = str(testo or "")
    primo = testo.split()[0].lower() if testo.split() else ""
    if primo.split("/")[0].lstrip("@") in COMANDI_CON_PASSWORD:
        return primo + " ***"
    return testo


# SPAWN e' utile dalla console, ma la chiave "exec" di un prototipo esegue
# codice Python, e il superutente #1 la puo' usare (REG-1).
COMANDI_SENZA_EXEC = {"spawn", "olc"}


def _nomi_comando(cmd):
    nomi = {str(cmd.key).lower()}
    nomi |= {str(a).lower() for a in (getattr(cmd, "aliases", None) or [])}
    return {n.lstrip("@") for n in nomi} | nomi


def _ripulisci_interattivi(*entita):
    """Chiude menu, editor e richieste di conferma rimasti aperti: senza
    un client nessuno potrebbe rispondere."""
    chiusi = []
    for e in entita:
        if e is None:
            continue
        menu = e.ndb._evmenu
        if menu:
            try:
                menu.close_menu()
            except Exception:
                pass
            chiusi.append("menu")
        editor = e.ndb._eveditor
        if editor:
            try:
                editor.quit()
            except Exception:
                pass
            chiusi.append("editor")
        if e.ndb._getinput:
            try:
                del e.ndb._getinput
            except Exception:
                pass
            chiusi.append("richiesta di conferma")  # non tradurre
        for chiave in ("input_cmdset", "menu_cmdset", "editorcmdset"):
            try:
                if e.cmdset.has(chiave):
                    e.cmdset.remove(chiave)
            except Exception:
                pass
    return chiusi


def _evmore_tutto(caller, text="", always_page=False, session=None, justify=False,
                  justify_kwargs=None, exit_on_lastpage=False, exit_cmd=None, **kwargs):
    """Al posto di evmore.msg durante un comando del pannello: tutto il
    testo subito, senza pagine."""
    if isinstance(text, (list, tuple)):
        text = "\n".join(str(t) for t in text)
    caller.msg(text=text)


def comando(corpo):
    """Esegue un comando di gioco come l'account superutente #1 e ne
    cattura l'uscita (senza codici di colore). Se #1 ha un personaggio,
    il comando parte da quello (comandi del personaggio e dell'account
    insieme); altrimenti dal solo account.

    Ritorna un Deferred: il servizio aspetta che il comando finisca."""
    from evennia.accounts.models import AccountDB
    from evennia.commands import cmdhandler
    from evennia.utils import evmore
    from evennia.utils.ansi import parse_ansi
    from twisted.internet import defer

    evmore_msg_originale = evmore.msg

    testo = _stringa(corpo, "testo").strip()
    if "\n" in testo or "\r" in testo:
        raise Errore("un comando alla volta, su una sola riga")  # non tradurre
    primo = testo.split()[0].lower()
    base = primo.split("/")[0]
    if base.lstrip("@") in COMANDI_RIFIUTATI or base in COMANDI_RIFIUTATI or base.startswith("!"):
        raise Errore(f"comando rifiutato dal pannello: {base}", 403)  # non tradurre
    if base.lstrip("@") in COMANDI_SENZA_EXEC and "exec" in testo.lower():
        raise Errore("comando rifiutato dal pannello: la chiave 'exec' esegue codice", 403)  # non tradurre
    if base.lstrip("@") in COMANDI_CON_PASSWORD:
        raise Errore("comando rifiutato dal pannello: per le password usa l'azione Password della scheda account", 403)  # non tradurre
    if "/edit" in primo:
        raise Errore("comando rifiutato dal pannello: apre un editor", 403)  # non tradurre

    account = AccountDB.objects.filter(id=1).first()
    if account is None:
        raise Errore("account #1 non trovato", 500)  # non tradurre

    personaggio = None
    for s in evennia.SESSION_HANDLER.sessions_from_account(account):
        if getattr(s, "puppet", None) is not None:
            personaggio = s.puppet
            break
    if personaggio is None:
        personaggio = account.db._last_puppet
    if personaggio is None:
        try:
            personaggi = account.characters.all()
            personaggio = personaggi[0] if personaggi else None
        except Exception:
            personaggio = None

    uscita = []

    def cattura(text=None, *args, **kwargs):
        if text is None:
            text = kwargs.get("text")
        if isinstance(text, (tuple, list)):
            text = text[0] if text else None
        if text is None:
            return
        uscita.append(parse_ansi(dati._it(text), strip_ansi=True))

    chiamante = personaggio or account
    bersagli = [account] + ([personaggio] if personaggio is not None else [])
    for b in bersagli:
        b.msg = cattura
    # Un personaggio non giocato non ha l'account (db_account vuoto): senza,
    # i permessi e i controlli da superutente non varrebbero. Glielo si
    # da' solo in memoria, per la durata del comando, e lo si toglie dopo
    # (anche dal database, se nel frattempo qualcosa lo avesse salvato).
    # Allo stesso modo, un personaggio non giocato e' fuori dal mondo
    # (location vuota, la stanza e' in prelogout_location): per la durata
    # del comando lo si rimette "in memoria" nella sua stanza, senza
    # aggiungerlo al contenuto della stanza (nessuno lo vede comparire).
    account_prima = None
    luogo_temporaneo = None
    if personaggio is not None:
        personaggio.get_cmdset_providers = lambda: {"object": personaggio, "account": account}
        account_prima = personaggio.db_account
        if account_prima is None:
            personaggio.db_account = account
        if personaggio.db_location is None:
            luogo_temporaneo = personaggio.attributes.get("prelogout_location")
            if luogo_temporaneo is not None:
                personaggio.db_location = luogo_temporaneo

    def ripristina():
        for b in bersagli:
            b.__dict__.pop("msg", None)
        if personaggio is not None:
            personaggio.__dict__.pop("get_cmdset_providers", None)
            from evennia.objects.models import ObjectDB

            if account_prima is None:
                personaggio.db_account = None
                ObjectDB.objects.filter(id=personaggio.id).update(db_account=None)
            if luogo_temporaneo is not None:
                attuale = personaggio.db_location
                if attuale is not None and attuale != luogo_temporaneo:
                    # il comando lo ha spostato davvero (e quindi aggiunto al
                    # contenuto della stanza): lo si toglie di nuovo, ed
                    # entrera' li' al prossimo accesso
                    personaggio.attributes.add("prelogout_location", attuale)
                    try:
                        attuale.contents_cache.remove(personaggio)
                    except Exception:
                        pass
                personaggio.db_location = None
                ObjectDB.objects.filter(id=personaggio.id).update(db_location=None)

    callertype = "object" if personaggio is not None else "account"

    @defer.inlineCallbacks
    def esegui():
        try:
            # Si trova il comando come farebbe Evennia (stessi cmdset, stesso
            # parser) prima di eseguirlo: cmdhandler(_testing=True) non
            # restituisce il comando trovato.
            _fornitori, elenco, _errori, chi, _a = cmdhandler.generate_cmdset_providers(chiamante)
            cmdset = yield cmdhandler.get_and_merge_cmdsets(chi, elenco, callertype, testo)
            corrispondenze = cmdhandler._COMMAND_PARSER(testo, cmdset, chi) if cmdset else []
            cmd = corrispondenze[0][2] if len(corrispondenze) == 1 else None
            if cmd is not None:
                nomi = _nomi_comando(cmd)
                if nomi & COMANDI_RIFIUTATI:
                    raise Errore(f"comando rifiutato dal pannello: {cmd.key}", 403)  # non tradurre
                if {n.lstrip("@") for n in nomi} & COMANDI_CON_PASSWORD:
                    raise Errore("comando rifiutato dal pannello: per le password usa l'azione Password della scheda account", 403)  # non tradurre
                if {n.lstrip("@") for n in nomi} & COMANDI_SENZA_EXEC and "exec" in testo.lower():
                    raise Errore("comando rifiutato dal pannello: la chiave 'exec' esegue codice", 403)  # non tradurre
                if inspect.isgeneratorfunction(type(cmd).func):
                    raise Errore(f"comando rifiutato dal pannello: {cmd.key} chiede conferme interattive", 403)  # non tradurre
                if "menu" in type(cmd).__module__.lower() or "edit" in type(cmd).__name__.lower():
                    raise Errore(f"comando rifiutato dal pannello: {cmd.key} apre un menu o un editor", 403)  # non tradurre
            # Le uscite lunghe (HELP, liste) passano di solito da EvMore, che a
            # pagine e senza una sessione non manda nulla: durante il comando
            # si manda tutto il testo in un colpo solo.
            evmore.msg = _evmore_tutto
            yield cmdhandler.cmdhandler(chiamante, testo, callertype=callertype)
        finally:
            evmore.msg = evmore_msg_originale
            chiusi = _ripulisci_interattivi(*bersagli)
            ripristina()
        nota = f"\n(chiuso: {', '.join(chiusi)})" if chiusi else ""  # non tradurre
        righe = []
        for u in uscita:   # gli errori arrivano sia al personaggio sia all'account
            if u is not None and (not righe or righe[-1] != u):
                righe.append(u)
        uscita_testo = "\n".join(righe).rstrip() + nota
        return {"ok": True, "testo": f"eseguito: {oscura_comando(testo)}", "uscita": uscita_testo,  # non tradurre
                "come": chiamante.key}

    return esegui()


# ------------------------------------------------------------------ tabella

AZIONI = {
    "annuncio": annuncio,
    "messaggio": messaggio,
    "espelli": espelli,
    "congela": lambda c: congela(c, True),
    "scongela": lambda c: congela(c, False),
    "banna": banna,
    "sbanna": sbanna,
    "teletrasporta": teletrasporta,
    "ristora": ristora,
    "wizlock": wizlock,
    "permesso": permesso,
    "password": password,
    "lingua": lingua,
    "riarma_script": riarma_script,
    "regolazione": regolazione,
    "ripristina_regolazione": ripristina_regolazione,
    "costruisci_mondo": costruisci_mondo,
    "comando": comando,
    "canale_silenzia": lambda c: canale_silenzia(c, True),
    "canale_riabilita": lambda c: canale_silenzia(c, False),
    "canale_annuncio": canale_annuncio,
}

# campi da non scrivere nel registro (segreti)
_CAMPI_SEGRETI = {"nuova"}


def registra_azione(corpo, esito=None, errore=None):
    tipo = corpo.get("tipo")
    dati_evento = {k: v for k, v in corpo.items() if k not in _CAMPI_SEGRETI and k != "tipo"}
    if tipo == "comando" and "testo" in dati_evento:
        dati_evento["testo"] = oscura_comando(dati_evento["testo"])
    if errore is not None:
        testo = f"Regia: {tipo} non riuscita: {errore}"  # non tradurre
        dati_evento["esito"] = "errore"  # non tradurre
    else:
        testo = f"Regia: {tipo}: {(esito or {}).get('testo', 'fatto')}"  # non tradurre
        dati_evento["esito"] = "ok"
    dati_evento["azione"] = tipo
    try:
        eventi.registra("admin", testo[:500], **dati_evento)
    except Exception:
        pass
