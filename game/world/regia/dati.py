"""
Le letture della regia: tutto cio' che l'API restituisce con GET.

Gira nel filo del reattore, come i comandi di gioco: legge gli oggetti
dalla cache di Evennia, senza fili a parte. I nomi (razze, professioni,
aree, skill) sono in italiano: il pannello e' dell'amministratore.

Il formato di ogni risposta e' quello di regia/PROGETTO.md; /mondo e'
esattamente quello di regia/tests/dati/mondo.json.
"""

import os
import re
import time

import evennia
from django.conf import settings

from world.regia import eventi

AVVIATO = [time.time()]   # aggiornato da servizio.avvia()
_cache_commit = {}


class NonTrovato(Exception):
    pass


# ------------------------------------------------------------------ utilita'


def _ts(data):
    if data is None:
        return None
    try:
        return int(data.timestamp())
    except Exception:
        return None


def _it(valore):
    """Un Testo (o qualunque cosa) in italiano, come str normale."""
    if valore is None:
        return None
    per = getattr(valore, "per", None)
    if callable(per):
        return per("it")
    return str(valore)


def _intero(valore, predefinito=0):
    """Un intero da un campo JSON o da un parametro dell'indirizzo.

    Audit del 15 dicembre 2026 (REG-11): con int() valevano anche true
    (= 1, l'admin), 1.9 (= 1), la cifra araba "١" e "Infinity" (errore
    interno). Ora solo interi veri o testi di sole cifre ASCII; tutto il
    resto da' il predefinito."""
    if isinstance(valore, bool):
        return predefinito
    if isinstance(valore, int):
        return valore
    if isinstance(valore, str):
        testo = valore.strip()
        cifre = testo[1:] if testo[:1] == "-" else testo
        if cifre.isascii() and cifre.isdigit() and len(cifre) <= 18:
            return int(testo)
    return predefinito


def _account_model():
    from evennia.accounts.models import AccountDB

    return AccountDB


def _personaggi():
    from typeclasses.characters import Character

    return list(Character.objects.all_family())


def _npc():
    from typeclasses.npcs import NPC

    return list(NPC.objects.all_family())


def _stanze():
    from typeclasses.rooms import Room

    return Room.objects.all_family()


def _uscite():
    from typeclasses.exits import Exit

    return Exit.objects.all_family()


def e_personaggio(obj):
    try:
        return obj.is_typeclass("typeclasses.characters.Character", exact=False)
    except Exception:
        return False


def e_npc(obj):
    try:
        return obj.is_typeclass("typeclasses.npcs.NPC", exact=False)
    except Exception:
        return False


def e_mostro(obj):
    return e_npc(obj) and bool(obj.attributes.get("bestiario_chiave"))


def ruolo_npc(npc):
    from typeclasses.npcs import NPC

    for ruolo in NPC.RUOLI_INTOCCABILI:
        if npc.attributes.get(ruolo):
            return {"is_practice_trainer": "istruttore"}.get(ruolo, ruolo)
    if npc.attributes.get("protetto"):
        return "guardia"
    return "ambientazione"


def area_di(stanza):
    """La chiave dell'area (dai tag, come world.gmcp) o None."""
    from world.gmcp import AREE, area_del_tag

    try:
        for tag in stanza.tags.all(return_objs=True):
            if tag.db_category in AREE:
                return area_del_tag(tag.db_key, tag.db_category)
    except Exception:
        pass
    return None


def account_di_personaggi():
    """{id personaggio: account} per tutti i personaggi che hanno un
    account. Un personaggio non giocato non ha db_account: l'account si
    ricava dall'elenco dei personaggi giocabili di ciascun account."""
    mappa = {}
    for account in _account_model().objects.all():
        try:
            for personaggio in account.characters.all():
                if personaggio is not None:
                    mappa[personaggio.id] = account
        except Exception:
            continue
    return mappa


def lingua(entita):
    from world.lingua import lingua_di

    return lingua_di(entita)


def stanza_di(personaggio):
    """La stanza dove si trova; per chi non e' collegato (Evennia lo
    toglie dal mondo) quella dove si e' scollegato."""
    stanza = personaggio.location
    if stanza is None:
        stanza = personaggio.attributes.get("prelogout_location")
    return stanza


def _nome_razza(race_id):
    if not race_id:
        return None
    from world.races import nome_razza

    return _it(nome_razza(race_id))


def _nome_professione(prof_id, genere="m"):
    if not prof_id:
        return None
    from world.professions_avanzate import PROFESSIONI_AVANZATE, nome_professione_avanzata
    from world.professions_newbie import nome_professione

    if prof_id in PROFESSIONI_AVANZATE:
        return _it(nome_professione_avanzata(prof_id))
    return _it(nome_professione(prof_id, genere or "m"))


def _livello(personaggio):
    try:
        return personaggio.livello_personaggio()
    except Exception:
        return 0


def _commit():
    """L'hash corto del commit del gioco, letto dalla cartella .git (senza
    lanciare git). None se il gioco non e' in un repository."""
    if "valore" in _cache_commit:
        return _cache_commit["valore"]
    valore = None
    try:
        cartella = os.path.abspath(settings.GAME_DIR)
        while True:
            git = os.path.join(cartella, ".git")
            if os.path.exists(git):
                break
            superiore = os.path.dirname(cartella)
            if superiore == cartella:
                git = None
                break
            cartella = superiore
        if git:
            if os.path.isfile(git):   # worktree: "gitdir: <percorso>"
                with open(git) as f:
                    git = f.read().split(":", 1)[1].strip()
                if not os.path.isabs(git):
                    git = os.path.join(cartella, git)
            with open(os.path.join(git, "HEAD")) as f:
                testa = f.read().strip()
            if testa.startswith("ref:"):
                ref = testa[4:].strip()
                hash_ = None
                comune = git
                if os.path.exists(os.path.join(git, "commondir")):
                    with open(os.path.join(git, "commondir")) as f:
                        comune = os.path.normpath(os.path.join(git, f.read().strip()))
                for base in (git, comune):
                    percorso = os.path.join(base, ref)
                    if os.path.exists(percorso):
                        with open(percorso) as f:
                            hash_ = f.read().strip()
                        break
                if not hash_:
                    for base in (git, comune):
                        packed = os.path.join(base, "packed-refs")
                        if os.path.exists(packed):
                            with open(packed) as f:
                                for riga in f:
                                    if riga.strip().endswith(" " + ref):
                                        hash_ = riga.split()[0]
                                        break
                        if hash_:
                            break
                testa = hash_
            if testa and re.fullmatch(r"[0-9a-f]{40}", testa):
                valore = testa[:7]
    except Exception:
        valore = None
    _cache_commit["valore"] = valore
    return valore


# -------------------------------------------------------------------- stato


def _script_globali():
    from evennia.scripts.models import ScriptDB

    risultato = []
    for script in ScriptDB.objects.filter(db_obj__isnull=True, db_account__isnull=True).order_by("db_key"):
        try:
            prossimo = script.time_until_next_repeat()
        except Exception:
            prossimo = None
        try:
            # None = ripetizioni illimitate
            ripetizioni = script.remaining_repeats() if (script.db_repeats or 0) > 0 else None
        except Exception:
            ripetizioni = None
        risultato.append({
            "chiave": script.key,
            "tipo": script.typeclass_path.split(".")[-1],
            "intervallo": script.interval,
            "prossimo_s": prossimo,
            # is_active e' inaffidabile in questo progetto (vedi
            # server/conf/at_server_startstop.py): fa fede il timer
            "attivo": prossimo is not None,
            "ripetizioni": ripetizioni,
        })
    return risultato


def stato():
    from evennia.objects.models import ObjectDB
    from evennia.server.models import ServerConfig

    sessioni = evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True)
    connessi_lingue = {"it": 0, "en": 0}
    for sessione in sessioni:
        if sessione.logged_in:
            connessi_lingue[lingua(sessione)] = connessi_lingue.get(lingua(sessione), 0) + 1

    lingue = {"it": 0, "en": 0}
    accounts = list(_account_model().objects.all())
    for account in accounts:
        lin = account.attributes.get("lingua", default=None) or "it"
        lingue[lin] = lingue.get(lin, 0) + 1

    npc_tutti = _npc()
    mostri = sum(1 for n in npc_tutti if n.attributes.get("bestiario_chiave"))

    ora_di_gioco = None
    try:
        from datetime import datetime

        from evennia.utils import gametime

        momento = datetime.fromtimestamp(gametime.gametime(absolute=True))
        ora_di_gioco = f"{momento.hour:02d}:{momento.minute:02d}"
    except Exception:
        pass
    luna = None
    try:
        from world.sottorazze import fase_lunare

        luna = _it(fase_lunare())
    except Exception:
        pass
    tempo = None
    try:
        from world import meteo

        tempo = ", ".join(f"{_it(nome)} {_it(meteo.NOMI[meteo.tempo(area)])}" for area, nome in meteo.NOMI_AREE.items())
    except Exception:
        pass
    invasione_in_breve = None
    try:
        from world import invasione

        invasione_in_breve = invasione.in_breve()
    except Exception:
        pass

    return {
        "avviato": int(AVVIATO[0]),
        "ora": int(time.time()),
        "versione_evennia": getattr(evennia, "__version__", None),
        "commit": _commit(),
        "wizlock": bool(ServerConfig.objects.conf("wizlock", default=False)),
        "newlock": bool(ServerConfig.objects.conf("newlock", default=False)),
        "sessioni": len(sessioni),
        "account": len(accounts),
        "personaggi": len(_personaggi()),
        "stanze": _stanze().count(),
        "uscite": _uscite().count(),
        "npc": len(npc_tutti) - mostri,
        "mostri_vivi": mostri,
        "oggetti": ObjectDB.objects.count(),
        "lingue": lingue,
        "connessi_lingue": connessi_lingue,
        "script": _script_globali(),
        "ora_di_gioco": ora_di_gioco,
        "luna": luna,
        "meteo": tempo,
        "invasione": invasione_in_breve,
    }


# ----------------------------------------------------------------- sessioni


def _indirizzo(sessione):
    indirizzo = getattr(sessione, "address", None)
    if isinstance(indirizzo, (tuple, list)):
        indirizzo = indirizzo[0] if indirizzo else None
    return str(indirizzo) if indirizzo else None


def sessioni():
    adesso = time.time()
    risultato = []
    for s in evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True):
        account = s.account if s.logged_in else None
        puppet = getattr(s, "puppet", None)
        stanza = puppet.location if puppet else None
        flags = getattr(s, "protocol_flags", None) or {}
        risultato.append({
            "sessid": s.sessid,
            "account": account.key if account else None,
            "account_id": account.id if account else None,
            "personaggio": puppet.key if puppet else None,
            "personaggio_id": puppet.id if puppet else None,
            "stanza_id": stanza.id if stanza else None,
            "stanza": stanza.key if stanza else None,
            "area": area_di(stanza) if stanza else None,
            "protocollo": getattr(s, "protocol_key", None),
            "client": flags.get("CLIENTNAME") or None,
            "indirizzo": _indirizzo(s),
            "lingua": lingua(s),
            "connesso_da": int(getattr(s, "conn_time", 0) or 0) or None,
            "inattivo_s": int(adesso - (getattr(s, "cmd_last_visible", None) or adesso)),
            "autenticato": bool(s.logged_in),
        })
    return risultato


# ------------------------------------------------------------------ account


def nomi_banditi():
    """I nomi (minuscoli) banditi con BAN."""
    from world import ban as bandi

    return {bandi.campi(b)[0] for b in bandi.lista() if b and bandi.campi(b)[0]}


def _voce_account(account, banditi, connessi):
    try:
        personaggi = [{"id": p.id, "nome": p.key} for p in account.characters.all() if p]
    except Exception:
        personaggi = []
    return {
        "id": account.id,
        "nome": account.key,
        "email": account.email or None,
        "creato": _ts(account.date_joined),
        "ultimo_accesso": _ts(account.last_login),
        "lingua": account.attributes.get("lingua", default=None) or "it",
        "permessi": list(account.permissions.all()),
        "superuser": bool(account.is_superuser),
        "bannato": account.key.lower() in banditi,
        "connesso": account.id in connessi,
        "personaggi": personaggi,
    }


def _connessi():
    return {s.account.id for s in evennia.SESSION_HANDLER.get_sessions() if s.account}


def elenco_account():
    banditi, connessi = nomi_banditi(), _connessi()
    return [_voce_account(a, banditi, connessi) for a in _account_model().objects.all().order_by("id")]


def trova_account(account_id):
    account = _account_model().objects.filter(id=_intero(account_id, -1)).first()
    if not account:
        raise NonTrovato(f"account {account_id} non trovato")  # non tradurre
    return account


def scheda_account(account_id):
    account = trova_account(account_id)
    voce = _voce_account(account, nomi_banditi(), _connessi())
    indirizzi = eventi.indirizzi_recenti(account.id)
    attuali = [_indirizzo(s) for s in evennia.SESSION_HANDLER.sessions_from_account(account)]
    for indirizzo in attuali:
        if indirizzo and indirizzo not in [i["indirizzo"] for i in indirizzi]:
            indirizzi.insert(0, {"indirizzo": indirizzo, "ts": int(time.time())})
    voce["indirizzi_recenti"] = indirizzi
    voce["sessioni"] = [s.sessid for s in evennia.SESSION_HANDLER.sessions_from_account(account)]
    return voce


# --------------------------------------------------------------- personaggi


def _voce_personaggio(p, account):
    db = p.db
    stanza = stanza_di(p)
    return {
        "id": p.id,
        "nome": p.key,
        "account": account.key if account else None,
        "account_id": account.id if account else None,
        "connesso": bool(p.sessions.count()),
        "stanza_id": stanza.id if stanza else None,
        "stanza": stanza.key if stanza else None,
        "livello": _livello(p),
        "razza": _nome_razza(db.race),
        "professione": _nome_professione(db.active_profession, db.genere),
        "hp": db.hp, "hp_max": db.hp_max,
        "mana": db.mana, "mana_max": db.mana_max,
        "mv": db.move, "mv_max": db.move_max,
        "sanita": db.sanity, "sanita_max": db.sanity_max,
        "xp": db.xp or 0,
        "oro": db.gold or 0,
        "banca": db.banca or 0,
        "remort": db.remort_count or 0,
        "allineamento": db.alignment or 0,
        "congelato": bool(db.frozen),
        "in_combattimento": db.combat_target is not None,
        "lingua": lingua(account) if account else lingua(p),
    }


def elenco_personaggi():
    mappa = account_di_personaggi()
    return [_voce_personaggio(p, mappa.get(p.id) or p.account)
            for p in sorted(_personaggi(), key=lambda p: p.id)]


def trova_personaggio(personaggio_id):
    from evennia.objects.models import ObjectDB

    obj = ObjectDB.objects.filter(id=_intero(personaggio_id, -1)).first()
    if not obj or not e_personaggio(obj):
        raise NonTrovato(f"personaggio {personaggio_id} non trovato")  # non tradurre
    return obj


def scheda_personaggio(personaggio_id):
    from typeclasses.characters import ATTRIBUTI_BASE
    from world.skills import nome_skill
    from world.spells import SPELLS, nome_incantesimo

    p = trova_personaggio(personaggio_id)
    account = account_di_personaggi().get(p.id) or p.account
    voce = _voce_personaggio(p, account)
    db = p.db

    voce["attributi"] = {a: p.valore_attributo(a) for a in ATTRIBUTI_BASE}
    skills = db.skills or {}
    abilita = [{"id": skill_id, "nome": _it(nome_skill(skill_id)), "valore": valore}
               for skill_id, valore in sorted(skills.items())]
    # un incantesimo si conosce se si ha la skill che richiede (world/magic.py)
    incantesimi = [{"id": spell_id, "nome": _it(nome_incantesimo(spell_id)),
                    "valore": skills.get(voce.get("skill_richiesta"))}
                   for spell_id, voce in sorted(SPELLS.items()) if voce.get("skill_richiesta") in skills]
    voce["abilita"] = abilita
    voce["incantesimi"] = incantesimi

    equip = db.equip or {}
    indossati = {o.id for o in equip.values() if o is not None}
    voce["equipaggiamento"] = {slot: (o.key if o is not None else None) for slot, o in equip.items()}
    voce["inventario"] = [{"id": o.id, "nome": o.key} for o in p.contents if o.id not in indossati]

    effetti = [{"id": k, "valore": v if isinstance(v, (bool, int, float, str)) else str(v)}
               for k, v in (db.stati or {}).items()]
    voce["effetti"] = effetti
    voce["seguaci"] = [{"id": getattr(s, "id", None), "nome": getattr(s, "key", str(s))}
                       for s in (db.seguaci or []) if s is not None]
    voce["seguaci"] += [{"id": getattr(s, "id", None), "nome": getattr(s, "key", str(s))}
                        for s in (db.seguaci_giocatori or []) if s is not None]
    try:
        from world.societies import nome_societa

        voce["clan"] = [{"id": sid, "nome": _it(nome_societa(sid)), "rango": rango}
                        for sid, rango in (db.societa_ranghi or {}).items()]
    except Exception:
        voce["clan"] = []
    divinita = None
    if db.divinita:
        try:
            from world.worship import nome_divinita

            divinita = {"id": db.divinita, "nome": _it(nome_divinita(db.divinita)), "pieta": db.pieta or 0}
        except Exception:
            divinita = {"id": db.divinita, "nome": db.divinita, "pieta": db.pieta or 0}
    voce["divinita"] = divinita
    voce["creato"] = _ts(p.date_created)
    voce["fama"] = db.fame or 0
    voce["practices"] = db.practices or 0
    voce["trains"] = db.trains or 0
    voce["professioni"] = dict(db.professions or {})
    voce["sottorazza"] = db.sottorazza
    voce["criminale"] = bool(db.criminale)
    voce["taglia"] = db.taglia_oro or 0
    voce["mostri_uccisi"] = db.mostri_uccisi or 0
    voce["omicidi_pk"] = db.omicidi_pk or 0
    return voce


# -------------------------------------------------------------------- mondo

_cache_mondo = {"firma": None, "dati": None}


def _firma_mondo():
    from evennia.objects.models import ObjectDB

    return (_stanze().count(), ObjectDB.objects.filter(db_destination__isnull=False).count())


def _uscite_di(stanza_id):
    from evennia.objects.models import ObjectDB

    uscite = []
    for e in ObjectDB.objects.filter(db_location_id=stanza_id, db_destination__isnull=False).order_by("id"):
        uscite.append({
            "id": e.id,
            "nome": e.db_key,
            "nome_en": e.attributes.get("nome_en"),
            "alias": list(e.aliases.all()),
            "verso": e.db_destination_id,
            "chiusa": bool(e.attributes.get("chiusa")),
        })
    return uscite


def _a_pezzi(valori, quanti=900):
    """Le liste di id per le query `__in` a pezzi (limite di variabili di SQLite)."""
    valori = list(valori)
    for i in range(0, len(valori), quanti):
        yield valori[i:i + quanti]


def _attributi_di(oggetti, chiavi):
    """{id oggetto: {chiave: valore}} degli attributi normali (senza
    categoria) di molti oggetti, in poche query. `oggetti` e' un queryset
    di ObjectDB.

    Nessun filtro sulle colonne degli attributi nella query: con
    `db_key__in` o `db_category__isnull` SQLite sceglie un piano che costa
    da 130 a 190 ms sul mondo di prova, invece di 5. Si leggono chiave e
    categoria di tutti gli attributi, si scelgono qui, e poi si prendono i
    valori dei soli scelti, per id."""
    from evennia.typeclasses.attributes import Attribute
    from evennia.utils.dbserialize import from_pickle

    chiavi = set(chiavi)
    scelti = {}
    for oggetto_id, attr_id, chiave, categoria, tipo in Attribute.objects.filter(objectdb__in=oggetti).values_list(
            "objectdb__id", "id", "db_key", "db_category", "db_attrtype"):
        if chiave in chiavi and categoria is None and tipo is None:
            scelti[attr_id] = (oggetto_id, chiave)
    out = {}
    for pezzo in _a_pezzi(scelti):
        for attr_id, valore in Attribute.objects.filter(id__in=pezzo).values_list("id", "db_value"):
            oggetto_id, chiave = scelti[attr_id]
            out.setdefault(oggetto_id, {})[chiave] = from_pickle(valore)
    return out


def _tag_di(oggetti, tipo=None, categorie=None):
    """{id oggetto: [(chiave, categoria) dei tag]} con una query, nello
    stesso ordine del TagHandler di Evennia (che ordina per str(tag),
    "<Tag: chiave(category:...)>"). `tipo`: il db_tagtype (None per i tag
    normali, "alias" per gli alias); `categorie`: se data, solo quelle.
    Anche qui si filtra dopo la query, per la stessa ragione."""
    from evennia.typeclasses.tags import Tag

    def ordine(voce):
        chiave, categoria = voce
        return "<Tag: %s%s>" % (chiave, "(category:%s)" % categoria if categoria else "")  # non tradurre

    out = {}
    for oggetto_id, chiave, categoria, tipo_tag in Tag.objects.filter(objectdb__in=oggetti).values_list(
            "objectdb__id", "db_key", "db_category", "db_tagtype"):
        if tipo_tag == tipo and (categorie is None or categoria in categorie):
            out.setdefault(oggetto_id, []).append((chiave, categoria))
    for voci in out.values():
        voci.sort(key=ordine)
    return out


def mondo():
    """Dati statici del mondo per la mappa, nel formato di
    regia/tests/dati/mondo.json. In cache finche' non cambia il numero di
    stanze o di uscite.

    Audit del 15 dicembre 2026 (REG-7): prima si caricava ogni stanza,
    ogni uscita e ogni oggetto come typeclass, con le query dei loro
    attributi e alias una per una: dopo un reload la prima chiamata
    fermava il gioco per secondi. Ora sono poche query sulle tabelle,
    senza creare oggetti."""
    from evennia.objects.models import ObjectDB

    from world.gmcp import AREE, area_del_tag

    firma = _firma_mondo()
    if _cache_mondo["firma"] == firma and _cache_mondo["dati"] is not None:
        return _cache_mondo["dati"]

    stanze_qs = ObjectDB.objects.filter(id__in=_stanze().values("id"))
    uscite_qs = ObjectDB.objects.filter(db_location__in=stanze_qs, db_destination__isnull=False)
    attr_stanze = _attributi_di(stanze_qs, ("nome_en", "desc", "desc_en"))
    attr_uscite = _attributi_di(uscite_qs, ("nome_en", "chiusa"))
    aree = _tag_di(stanze_qs, tipo=None, categorie=set(AREE))
    alias = _tag_di(uscite_qs, tipo="alias")

    uscite_per_stanza = {}
    for uid, nome, dove, verso in uscite_qs.order_by("id").values_list(
            "id", "db_key", "db_location_id", "db_destination_id"):
        a = attr_uscite.get(uid, {})
        uscite_per_stanza.setdefault(dove, []).append({
            "id": uid,
            "nome": nome,
            "nome_en": a.get("nome_en"),
            "alias": [chiave for chiave, _cat in alias.get(uid, [])],
            "verso": verso,
            "chiusa": bool(a.get("chiusa")),
        })
    conteggi = {}
    for dove, percorso in ObjectDB.objects.filter(
            db_location__in=stanze_qs, db_destination__isnull=True).values_list("db_location_id", "db_typeclass_path"):
        c = conteggi.setdefault(dove, {"npc": 0, "oggetti": 0})
        if "npcs" in percorso:
            c["npc"] += 1
        if "objects" in percorso:
            c["oggetti"] += 1

    stanze = []
    for rid, nome in stanze_qs.order_by("id").values_list("id", "db_key"):
        a = attr_stanze.get(rid, {})
        c = conteggi.get(rid, {"npc": 0, "oggetti": 0})
        stanze.append({
            "id": rid,
            "nome": nome,
            "nome_en": a.get("nome_en"),
            "area": area_del_tag(*(aree.get(rid) or [(None, None)])[0]),
            "desc": (a.get("desc") or "")[:400],
            "desc_en": (a.get("desc_en") or "")[:400] or None,
            "uscite": uscite_per_stanza.get(rid, []),
            "npc": c["npc"],
            "oggetti": c["oggetti"],
        })
    aree_elenco = [{"id": k, "nome": v.per("it"), "nome_en": v.per("en")} for k, v in AREE.items()]
    dati = {"generato": int(time.time()), "aree": aree_elenco, "stanze": stanze}
    _cache_mondo["firma"], _cache_mondo["dati"] = firma, dati
    return dati


def trova_stanza(stanza_id):
    from evennia.objects.models import ObjectDB

    obj = ObjectDB.objects.filter(id=_intero(stanza_id, -1)).first()
    if not obj or not obj.is_typeclass("typeclasses.rooms.Room", exact=False):
        raise NonTrovato(f"stanza {stanza_id} non trovata")  # non tradurre
    return obj


def stanza(stanza_id):
    from world.illuminazione import stanza_buia

    r = trova_stanza(stanza_id)
    contenuto = []
    for o in r.contents:
        if o.destination:
            continue
        if e_personaggio(o):
            tipo = "giocatore"
        elif e_npc(o):
            tipo = "mostro" if o.attributes.get("bestiario_chiave") else "npc"
        else:
            tipo = "oggetto"
        voce = {"id": o.id, "nome": o.key, "tipo": tipo}
        if tipo in ("giocatore", "npc", "mostro"):
            voce["livello"] = _livello(o) if tipo == "giocatore" else o.attributes.get("livello")
            voce["hp"], voce["hp_max"] = o.attributes.get("hp"), o.attributes.get("hp_max")
        contenuto.append(voce)
    try:
        buio = bool(stanza_buia(r))
    except Exception:
        buio = False
    return {
        "id": r.id,
        "nome": r.db_key,
        "nome_en": r.attributes.get("nome_en"),
        "area": area_di(r),
        "desc": r.attributes.get("desc") or "",
        "desc_en": r.attributes.get("desc_en") or None,
        "uscite": _uscite_di(r.id),
        "contenuto": contenuto,
        "buio": buio,
    }


# ---------------------------------------------------------------- posizioni


def posizioni():
    adesso = time.time()
    giocatori, visti = [], set()
    for s in evennia.SESSION_HANDLER.get_sessions():
        p = getattr(s, "puppet", None)
        if p is None or p.id in visti:
            continue
        visti.add(p.id)
        stanza = p.location
        account = s.account
        giocatori.append({
            "personaggio_id": p.id,
            "nome": p.key,
            "account": account.key if account else None,
            "stanza_id": stanza.id if stanza else None,
            "lingua": lingua(s),
            "livello": _livello(p),
            "hp": p.db.hp, "hp_max": p.db.hp_max,
            "in_combattimento": p.db.combat_target is not None,
            "inattivo_s": int(adesso - (getattr(s, "cmd_last_visible", None) or adesso)),
        })
    # Audit del 15 dicembre 2026 (REG-7): i PNG si leggono dalle tabelle,
    # con poche query, invece di caricarli uno per uno come typeclass
    # (1,5 s di gioco fermo alla prima chiamata dopo un reload).
    from evennia.objects.models import ObjectDB
    from typeclasses.npcs import NPC

    png_qs = ObjectDB.objects.filter(id__in=NPC.objects.all_family().values("id"), db_location__isnull=False)
    chiavi = ("bestiario_chiave", "livello", "hp", "hp_max", "attacca_a_vista", "protetto") + tuple(NPC.RUOLI_INTOCCABILI)
    righe = list(png_qs.order_by("id").values_list("id", "db_key", "db_location_id"))
    attr = _attributi_di(png_qs, chiavi)
    mostri, npc = [], []
    for nid, nome, stanza_id in righe:
        a = attr.get(nid, {})
        if a.get("bestiario_chiave"):
            mostri.append({
                "id": nid, "nome": nome, "stanza_id": stanza_id,
                "livello": a.get("livello"),
                "hp": a.get("hp"), "hp_max": a.get("hp_max"),
                "aggressivo": bool(a.get("attacca_a_vista")),
                "specie": a.get("bestiario_chiave"),
            })
        else:
            ruolo = next((r for r in NPC.RUOLI_INTOCCABILI if a.get(r)), None)
            if ruolo:
                ruolo = {"is_practice_trainer": "istruttore"}.get(ruolo, ruolo)
            else:
                ruolo = "guardia" if a.get("protetto") else "ambientazione"
            npc.append({"id": nid, "nome": nome, "stanza_id": stanza_id, "ruolo": ruolo})
    return {"ora": int(adesso), "giocatori": giocatori, "mostri": mostri, "npc": npc}


# ---------------------------------------------------------------- eventi


def elenco_eventi(dopo=0, limite=100, tipo=None):
    limite = max(1, min(_intero(limite, 100), 5000))
    try:
        dopo = float(dopo or 0)
    except (TypeError, ValueError):
        dopo = 0
    return eventi.leggi(dopo=dopo, limite=limite, tipo=tipo or None)


# ------------------------------------------------------------- statistiche

_FASCE = ((1, 10), (11, 25), (26, 50), (51, 100), (101, 200), (201, None))


def _fascia(livello):
    """La fascia di livello ("1-10", "11-25", ..., "201+"); il livello 0
    finisce nella prima."""
    for basso, alto in _FASCE:
        if alto is None:
            return f"{basso}+"
        if livello <= alto:
            return f"{basso}-{alto}"
    return "1-10"


def _classifica(voci, chiave, quanti=10):
    ordinate = sorted(voci, key=lambda v: (-(v[chiave] or 0), v["nome"]))
    return [{"id": v["id"], "nome": v["nome"], "valore": v[chiave] or 0} for v in ordinate[:quanti]
            if v[chiave]]


def statistiche():
    adesso = time.time()
    settimana, mese = adesso - 7 * 86400, adesso - 30 * 86400

    accounts = list(_account_model().objects.all())
    per_lingua = {"it": 0, "en": 0}
    nuovi_7g = nuovi_30g = attivi_7g = 0
    for a in accounts:
        lin = a.attributes.get("lingua", default=None) or "it"
        per_lingua[lin] = per_lingua.get(lin, 0) + 1
        creato = _ts(a.date_joined) or 0
        if creato >= settimana:
            nuovi_7g += 1
        if creato >= mese:
            nuovi_30g += 1
        if (_ts(a.last_login) or 0) >= settimana:
            attivi_7g += 1

    morti = eventi.conta_per_campo("morte", "personaggio_id")
    personaggi = _personaggi()
    voci = []
    per_razza, per_professione, per_livello = {}, {}, {}
    remort = 0
    oro_tasca = oro_banca = 0
    for p in personaggi:
        db = p.db
        livello = _livello(p)
        razza = _nome_razza(db.race) or "nessuna"  # non tradurre
        prof = _nome_professione(db.active_profession, db.genere) or "nessuna"  # non tradurre
        per_razza[razza] = per_razza.get(razza, 0) + 1
        per_professione[prof] = per_professione.get(prof, 0) + 1
        fascia = _fascia(livello)
        per_livello[fascia] = per_livello.get(fascia, 0) + 1
        if db.remort_count:
            remort += 1
        oro_tasca += db.gold or 0
        oro_banca += db.banca or 0
        voci.append({
            "id": p.id, "nome": p.key, "livello": livello, "xp": db.xp or 0,
            "uccisioni": db.mostri_uccisi or 0, "morti": morti.get(p.id, 0),
            "oro": db.gold or 0, "banca": db.banca or 0,
            "totale": (db.gold or 0) + (db.banca or 0),
        })
    piu_ricchi = [{"id": v["id"], "nome": v["nome"], "oro": v["oro"], "banca": v["banca"],
                   "totale": v["totale"]}
                  for v in sorted(voci, key=lambda v: (-v["totale"], v["nome"]))[:10] if v["totale"]]

    per_specie = {}
    vivi = 0
    for n in _npc():
        specie = n.attributes.get("bestiario_chiave")
        if specie:
            vivi += 1
            per_specie[specie] = per_specie.get(specie, 0) + 1

    stanze_per_area = {}
    for r in _stanze():
        area = area_di(r) or "nessuna"  # non tradurre
        stanze_per_area[area] = stanze_per_area.get(area, 0) + 1

    return {
        "account": {"totale": len(accounts), "per_lingua": per_lingua, "nuovi_7g": nuovi_7g,
                    "nuovi_30g": nuovi_30g, "attivi_7g": attivi_7g},
        "personaggi": {"totale": len(personaggi), "per_razza": per_razza,
                       "per_professione": per_professione, "per_livello": per_livello,
                       "remort": remort},
        "economia": {"oro_in_tasca": oro_tasca, "oro_in_banca": oro_banca, "piu_ricchi": piu_ricchi},
        "classifiche": {
            "livello": _classifica(voci, "livello"),
            "xp": _classifica(voci, "xp"),
            "uccisioni": _classifica(voci, "uccisioni"),
            "morti": _classifica(voci, "morti"),
        },
        "eventi": {
            "morti_7g": eventi.conta("morte", settimana),
            "livelli_7g": eventi.conta("livello", settimana),
            "accessi_7g": eventi.conta("accesso", settimana),
            "uccisioni_mostri_7g": eventi.conta("uccisione", settimana),
            "pk_7g": eventi.conta("pk", settimana),
        },
        "mostri": {"vivi": vivi, "per_specie": per_specie},
        "mondo": {"stanze_per_area": stanze_per_area},
    }


# ------------------------------------------------------------------- canali


def trova_canale(nome):
    from evennia.comms.models import ChannelDB

    canale = ChannelDB.objects.filter(db_key__iexact=str(nome or "")).first()
    if not canale:
        raise NonTrovato(f"canale {nome} non trovato")  # non tradurre
    return canale


def _voci_account(elenco):
    voci = []
    for a in elenco or []:
        if a is None:
            continue
        voci.append({"id": getattr(a, "id", None), "nome": getattr(a, "key", str(a))})
    return voci


def silenziati(canale):
    """Gli account silenziati dall'amministrazione su questo canale
    (attributo regia_silenziati: lista di id di account)."""
    ids = list(canale.attributes.get("regia_silenziati", default=None) or [])
    if not ids:
        return []
    return list(_account_model().objects.filter(id__in=ids))


def canali():
    from evennia.comms.models import ChannelDB

    risultato = []
    for c in ChannelDB.objects.all().order_by("db_key"):
        try:
            iscritti = len(c.subscriptions.all())
        except Exception:
            iscritti = 0
        risultato.append({
            "nome": c.key,
            "alias": list(c.aliases.all()),
            "descrizione": c.attributes.get("desc") or "",
            "iscritti": iscritti,
            "silenziati": _voci_account(silenziati(c)),
            "banditi": _voci_account(getattr(c, "banlist", [])),
            "zittiti_da_se": _voci_account(getattr(c, "mutelist", [])),
        })
    return risultato


# "26-12-14 21:21:45 [-] testo" (logger.timeformat di Evennia: anno a due cifre,
# ora locale del processo, eventuale fuso attaccato ai secondi)
_RIGA_LOG = re.compile(r"^(\d{2,4}-\d\d-\d\d \d\d:\d\d:\d\d)\S* \[-\] ?(.*)$")


def storia_canale(nome, righe=50):
    import datetime

    canale = trova_canale(nome)
    righe = max(1, min(_intero(righe, 50), 2000))
    percorso = os.path.join(settings.LOG_DIR, canale.get_log_filename())
    if not os.path.exists(percorso):
        return []
    with open(percorso, "rb") as f:
        f.seek(0, os.SEEK_END)
        dimensione = f.tell()
        f.seek(max(0, dimensione - 400 * righe - 4096))
        testo = f.read().decode("utf-8", "replace")
    voci = []
    for riga in testo.splitlines():
        m = _RIGA_LOG.match(riga)
        if m:
            try:
                formato = "%Y-%m-%d %H:%M:%S" if len(m.group(1).split("-")[0]) == 4 else "%y-%m-%d %H:%M:%S"
                ts = int(datetime.datetime.strptime(m.group(1), formato).timestamp())
            except ValueError:
                ts = None
            voci.append({"ts": ts, "testo": m.group(2)})
        elif voci and riga.strip():
            voci[-1]["testo"] += "\n" + riga
    return voci[-righe:]


# --------------------------------------------------------------------- ban


def ban():
    from evennia.server.models import ServerConfig

    def epoch(data):
        try:
            return int(time.mktime(time.strptime(str(data))))
        except (TypeError, ValueError, OverflowError):
            return None

    accounts = {a.key.lower(): a for a in _account_model().objects.all()}
    per_account, per_indirizzo = [], []
    for indice, voce in enumerate(ServerConfig.objects.conf("server_bans") or [], start=1):
        try:
            nome, ip, _regex, data, motivo = (list(voce) + [""] * 5)[:5]
        except Exception:
            continue
        nome = str(nome or "").strip()
        if nome:
            account = accounts.get(nome.lower())
            per_account.append({"indice": indice, "nome": nome, "account_id": account.id if account else None,
                                "data": data, "ts": epoch(data), "motivo": motivo or ""})
        elif ip:
            per_indirizzo.append({"indice": indice, "indirizzo": ip, "data": data, "ts": epoch(data),
                                  "motivo": motivo or ""})
    return {"account": per_account, "indirizzi": per_indirizzo}
