"""
REST/SLEEP/STAND/WAKE (Fase K, quattordicesima tornata): sistema di
posizione del personaggio, confermato dalla fonte come meccanica
reale (helps/rest.txt), non semplice colore:

    "These commands allow a player to change the position of their
    character. REST and SLEEP result in increased regeneration rates
    for hit points, mana, and movement points, but the character is
    also more vulnerable to attack in these positions. In addition,
    if a character goes to SLEEP, they will be unaware of many
    actions that are occurring in the room around them. STAND and
    WAKE bring the character back to a default, upright position.
    WAKE can also be used to awaken other sleeping characters, but
    characters who are put to SLEEP by magical means may find it
    much more difficult to wake up. The STAND command can also be
    used to stop performing other actions, such as searching a room,
    picking a lock, debating, etc."

Scoperta durante questa tornata: il comando REST gia' presente in
commands/cthulhu_inn.py (affitta una stanza in albergo, ripristino
istantaneo a pagamento) occupava il nome "rest" senza che questa
pagina fosse mai stata controllata - e' stato rinominato in ALLOGGIA
(vedi commands/cthulhu_inn.py) per lasciare il vero REST della fonte
libero di essere costruito qui.

Nessuna cifra esatta e' data dalla fonte per il moltiplicatore di
rigenerazione o per la vulnerabilita' aggiuntiva: le costanti qui
sotto sono una scelta di design esplicita, facile da ritarare.
"""

import random

from world.lingua import N, T

IN_PIEDI = "in_piedi"
RIPOSO = "riposo"
DORMENDO = "dormendo"

# world/posizione.py e' anche l'unico posto che conosce i tag delle 4
# stanze albergo (usati sia da commands/cthulhu_inn.py per ALLOGGIA sia
# da questo modulo per popolare gli albergatori NPC).
ALBERGHI_TAGS = (
    ("building_dombrowski_boarding", "arkham_building"),
    ("building_grand_hotel", "arkham_building"),
    ("building_miskatonic_hotel", "arkham_building"),
    ("cairo_shop_anubis_hotel", "cairo_room"),
)

# helps/rest.txt non da' numeri: +15/+30 alla probabilita' di essere
# colpiti sono una scelta di design esplicita.
BONUS_VULNERABILITA = {
    IN_PIEDI: 0,
    RIPOSO: 15,
    DORMENDO: 30,
}

# moltiplicatore sul tick base di rigenerazione (world/posizione.py:
# applica_tick_rigenerazione) - scelta di design esplicita.
MOLTIPLICATORE_REGEN = {
    IN_PIEDI: 1,
    RIPOSO: 3,
    DORMENDO: 6,
}

REGEN_BASE_HP = 1
REGEN_BASE_MANA = 1
REGEN_BASE_MOVE = 1

# probabilita' di FALLIRE il tentativo di svegliare qualcuno addormentato
# per via magica (Sonno/Sonno Incantato/Maledetto) invece che di suo
# volere - "may find it much more difficult to wake up", nessuna cifra
# esatta data dalla fonte.
PROBABILITA_FALLIMENTO_WAKE_MAGICO = 0.5


def _posizione(personaggio):
    return personaggio.db.posizione or IN_PIEDI


def bonus_vulnerabilita_posizione(difensore):
    """Bonus alla probabilita' di essere colpiti, in base alla propria
    posizione (usato da typeclasses/living.py:calcola_hit_chance)."""
    if not getattr(difensore, "db", None):
        return 0
    return BONUS_VULNERABILITA.get(_posizione(difensore), 0)


def moltiplicatore_regen(personaggio):
    return MOLTIPLICATORE_REGEN.get(_posizione(personaggio), 1)


def applica_tick_rigenerazione(personaggio):
    """Rigenera HP/Mana/Movimento in base alla posizione attuale. Da
    chiamare periodicamente (vedi typeclasses/scripts.py:
    RigenerazioneScript) su ogni Character vivo."""
    moltiplicatore = moltiplicatore_regen(personaggio)
    from world.sopravvivenza import blocca_rigenerazione_hp

    hp_max = personaggio.db.hp_max or 0
    # Audit del 15 dicembre 2026 (CMB-20): con fame o sete critiche gli HP
    # non si rigenerano, altrimenti il danno da digiuno non uccideva mai.
    if hp_max and (personaggio.db.hp or 0) < hp_max and not blocca_rigenerazione_hp(personaggio):
        personaggio.db.hp = min(hp_max, (personaggio.db.hp or 0) + REGEN_BASE_HP * moltiplicatore)

    mana_max = personaggio.db.mana_max or 0
    if mana_max and (personaggio.db.mana or 0) < mana_max:
        personaggio.db.mana = min(mana_max, (personaggio.db.mana or 0) + REGEN_BASE_MANA * moltiplicatore)

    move_max = personaggio.db.move_max or 0
    if move_max and (personaggio.db.move or 0) < move_max:
        personaggio.db.move = min(move_max, (personaggio.db.move or 0) + REGEN_BASE_MOVE * moltiplicatore)

    if personaggio.db.sottorazza:
        # Fase K, ventiseiesima tornata: il pool lumen dei Were non si
        # ricaricava mai (gap trovato dall'audit sottorazze).
        from world.sottorazze import tenta_ricarica_lumen
        tenta_ricarica_lumen(personaggio)


def _in_combattimento(personaggio):
    return bool(getattr(personaggio, "in_combattimento", False))


# Audit del 15 dicembre 2026 (CMB-15): SLEEP e REST non limitavano nulla,
# si dormiva camminando, parlando e combattendo, con la rigenerazione
# sestuplicata. Chi dorme puo' usare solo i comandi qui sotto (chiavi dei
# comandi del personaggio, alias compresi), piu' tutti i comandi fuori dal
# personaggio (OOC, QUIT, PAGE, canali, opzioni). Lo staff (Builder) non e'
# toccato. Il movimento e' rifiutato in Character.at_pre_move.
# Decisione dell'utente del 17 dicembre 2026: gli stessi limiti valgono per
# chi e' addormentato da un incantesimo (sonno_che_limita), che pero' non
# si sveglia da solo con WAKE o STAND.
COMANDI_PERMESSI_NEL_SONNO = frozenset({
    "wake", "stand", "sleep", "rest", "look", "score", "help", "who", "quit",
    "inventory", "equipment", "affects", "experience", "skills", "spells",
    "time", "nick", "lineage", "tell", "reply", "language", "commands",
    # revisione della tornata 3: DREAM si fa proprio dormendo (SLEEP, poi DREAM).
    # Audit del 15 dicembre 2026 (LIN-13): la chiave del prontuario e' tornata
    # "commands" ("comandi" e' un alias, e qui contano le chiavi).
    "dream",
})


def dorme(personaggio):
    """Vero se il personaggio dorme per sua scelta (SLEEP)."""
    return _posizione(personaggio) == DORMENDO if getattr(personaggio, "db", None) else False


def addormentato_magicamente(personaggio):
    """Vero se un incantesimo (Sonno, Sonno Incantato, Sonno Maledetto) ha
    addormentato il personaggio: db.stati["addormentato"], che scade da
    solo (world/effetti.py:applica_stato)."""
    if not getattr(personaggio, "db", None):
        return False
    return bool((personaggio.db.stati or {}).get("addormentato"))


def sonno_che_limita(personaggio):
    """Audit del 15 dicembre 2026 (CMB-15), decisione dell'utente del 17
    dicembre: il sonno magico limita i comandi come quello di SLEEP. Ritorna
    il messaggio da dare a chi prova un comando vietato, o None se il
    personaggio non dorme."""
    if addormentato_magicamente(personaggio):
        return MESSAGGIO_SONNO_MAGICO
    if dorme(personaggio):
        return MESSAGGIO_SONNO
    return None


def comando_permesso_nel_sonno(personaggio, testo):
    """Vero se `testo` (una riga scritta dal giocatore) si puo' eseguire
    mentre `personaggio` dorme. Si cercano i comandi del personaggio (non
    quelli dell'account, che restano sempre liberi): se la prima parola e'
    la chiave o un alias di un comando del personaggio che non e' fra i
    COMANDI_PERMESSI_NEL_SONNO, il comando e' rifiutato."""
    from django.conf import settings

    testo = (testo or "").strip()
    if not testo:
        return True
    try:
        # i nick (alias personali e dei canali) si espandono come fa Evennia
        testo = personaggio.nicks.nickreplace(
            testo, categories=("inputline", "channel"), include_account=True)
    except Exception:
        pass
    parola = testo.split(None, 1)[0].lower()
    prefissi = getattr(settings, "CMD_IGNORE_PREFIXES", "") or ""
    if len(parola) > 1 and parola[0] in prefissi:
        parola = parola[1:]
    # le uscite della stanza (il passo e' rifiutato anche da at_pre_move,
    # ma cosi' il giocatore riceve un messaggio solo)
    for uscita in (personaggio.location.exits if personaggio.location else []):
        if parola in {uscita.key.lower()} | {a.lower() for a in uscita.aliases.all()}:
            return False
    try:
        comandi = personaggio.cmdset.current.commands if personaggio.cmdset.current else []
    except Exception:
        return True
    for comando in comandi:
        nomi = {comando.key.lower()} | {a.lower() for a in (comando.aliases or [])}
        if parola in nomi:
            return comando.key.lower() in COMANDI_PERMESSI_NEL_SONNO
    return True


MESSAGGIO_SONNO = T("Stai dormendo: prima svegliati (WAKE o STAND).",
                    "You are asleep: wake up first (WAKE or STAND).")
# Audit del 15 dicembre 2026 (CMB-15): dal sonno magico non ci si sveglia da
# soli; passa alla scadenza, o qualcuno ci sveglia con WAKE <nome>.
MESSAGGIO_SONNO_MAGICO = T("Sei immerso/a in un sonno magico: non puoi farlo finche' non ti risvegli "
                           "(passera' da solo, o qualcuno puo' svegliarti con WAKE).",
                           "You are in a magical sleep: you can't do that until you wake up "
                           "(it will pass on its own, or someone can wake you with WAKE).")


def _rifiuto_sonno_magico(personaggio):
    """Audit del 15 dicembre 2026 (CMB-15): REST, SLEEP, STAND e WAKE senza
    bersaglio non svegliano ne' cambiano posizione a chi dorme per magia."""
    if addormentato_magicamente(personaggio):
        return False, T("Il tuo sonno non e' naturale: non riesci a svegliarti da solo/a.",
                        "Your sleep is not natural: you cannot wake yourself up.")
    return None


def tenta_rest(personaggio):
    rifiuto = _rifiuto_sonno_magico(personaggio)
    if rifiuto:
        return rifiuto
    posizione = _posizione(personaggio)
    if _in_combattimento(personaggio):
        # Audit del 15 dicembre 2026 (CMB-15)
        return False, T("Non puoi riposare mentre combatti!", "You can't rest while fighting!")
    if posizione == RIPOSO:
        return False, T("Ti stai gia' riposando.", "You are already resting.")
    personaggio.db.posizione = RIPOSO
    if personaggio.location:
        personaggio.location.msg_contents(
            T("{chi} si siede a riposare.", "{chi} sits down to rest."),
            mapping={"chi": personaggio}, exclude=personaggio
        )
    return True, T("Ti siedi a riposare. Recuperi le forze piu' in fretta, ma sei piu' vulnerabile.",
                   "You sit down to rest. You recover your strength faster, but you are more vulnerable.")


def tenta_sleep(personaggio):
    rifiuto = _rifiuto_sonno_magico(personaggio)
    if rifiuto:
        return rifiuto
    posizione = _posizione(personaggio)
    if _in_combattimento(personaggio):
        # Audit del 15 dicembre 2026 (CMB-15)
        return False, T("Non puoi dormire mentre combatti!", "You can't sleep while fighting!")
    if posizione == DORMENDO:
        return False, T("Stai gia' dormendo.", "You are already asleep.")
    personaggio.db.posizione = DORMENDO
    if personaggio.location:
        personaggio.location.msg_contents(
            T("{chi} si addormenta.", "{chi} falls asleep."),
            mapping={"chi": personaggio}, exclude=personaggio
        )
    return True, T("Ti addormenti. Recuperi le forze molto piu' in fretta, ma non ti accorgerai di quasi nulla "
                   "intorno a te, e sei piu' vulnerabile.",
                   "You fall asleep. You recover your strength much faster, but you will notice almost nothing "
                   "around you, and you are more vulnerable.")


def tenta_stand(personaggio):
    rifiuto = _rifiuto_sonno_magico(personaggio)
    if rifiuto:
        return rifiuto
    if personaggio.db.incantesimo_in_corso:
        # helps/spell_casting.txt: "You can stop casting a spell by
        # using the STAND command" - vale anche se sei gia' in piedi.
        from world.magic import interrompi_lancio
        interrompi_lancio(personaggio, None)
        return True, T("Interrompi il lancio dell'incantesimo.", "You stop casting your spell.")
    posizione = _posizione(personaggio)
    if posizione == IN_PIEDI:
        return False, T("Sei gia' in piedi.", "You are already standing.")
    personaggio.db.posizione = IN_PIEDI
    if posizione == DORMENDO:
        verbo = T("ti svegli e ti alzi in piedi", "wakes up and gets to their feet")
    else:
        verbo = T("ti alzi in piedi", "gets to their feet")
    if personaggio.location:
        personaggio.location.msg_contents(
            T("{chi} {verbo}.", "{chi} {verbo}."),
            mapping={"chi": personaggio, "verbo": verbo}, exclude=personaggio
        )
    return True, T("Ti alzi in piedi.", "You get to your feet.")


def tenta_wake(personaggio, testo):
    """WAKE senza bersaglio: alzati (come STAND). WAKE <bersaglio>: prova
    a svegliare qualcun altro - se e' addormentato per via magica
    (db.stati['addormentato'], vedi world/effetti.py), la fonte dice che
    e' "molto piu' difficile" svegliarlo: qui un tiro a probabilita'
    fissa (vedi PROBABILITA_FALLIMENTO_WAKE_MAGICO)."""
    testo = (testo or "").strip()
    if not testo:
        ok, messaggio = tenta_stand(personaggio)
        return messaggio

    bersaglio = personaggio.search(testo)
    if not bersaglio:
        return ""
    if bersaglio is personaggio:
        ok, messaggio = tenta_stand(personaggio)
        return messaggio
    if not getattr(bersaglio, "db", None):
        return T("Non puoi svegliare {nome}.", "You cannot wake {nome}.").format(nome=N(bersaglio))
    from world import indagini
    testo_del_caso = indagini.scuoti(personaggio, bersaglio)
    if testo_del_caso:
        return testo_del_caso

    addormentato_magicamente = bool((bersaglio.db.stati or {}).get("addormentato"))
    if _posizione(bersaglio) != DORMENDO and not addormentato_magicamente:
        return T("{nome} non sta dormendo.", "{nome} is not asleep.").format(nome=N(bersaglio))

    if addormentato_magicamente and random.random() < PROBABILITA_FALLIMENTO_WAKE_MAGICO:
        personaggio.msg(T("Provi a svegliare {nome}, ma non si muove: il suo sonno non e' naturale.",
                          "You try to wake {nome}, but they do not stir: their sleep is not natural.").format(
            nome=N(bersaglio)))
        return ""

    bersaglio.db.posizione = IN_PIEDI
    if addormentato_magicamente:
        # Audit del 15 dicembre 2026 (CMB-15): con lo stato si toglie anche
        # lo script della scadenza, che altrimenti annunciava piu' tardi un
        # secondo risveglio
        from world.effetti import rimuovi_stato
        rimuovi_stato(bersaglio, "addormentato")

    # Fase K, ventiseiesima tornata: bug reale trovato dall'audit
    # Dreamlands - WAKE su un ALTRO personaggio non lo riportava mai dal
    # sogno al mondo reale, solo in piedi sul posto. Vedi world/dreamlands.py.
    from world.dreamlands import in_dreamlands, sveglia_da_sogno
    if in_dreamlands(bersaglio.location) and _in_combattimento(bersaglio):
        # Audit del 15 dicembre 2026 (CMB-9): svegliare dal sogno chi sta
        # combattendo era una fuga gratuita (e un richiamo).
        bersaglio.db.posizione = IN_PIEDI
        return T("{nome} e' nel pieno di uno scontro: non puoi strapparlo/a dal sogno adesso.",
                 "{nome} is in the middle of a fight: you can't pull them out of the dream now.").format(
            nome=N(bersaglio))
    if in_dreamlands(bersaglio.location):
        sveglia_da_sogno(bersaglio, None)
        bersaglio.msg(T("{nome} ti scuote finche' non ti svegli di soprassalto, riportandoti dal sogno.",
                        "{nome} shakes you until you wake with a start, pulling you back from the dream.").format(
            nome=N(personaggio)))
        if bersaglio.location:
            bersaglio.location.msg_contents(T("{chi} riemerge da un sogno.", "{chi} emerges from a dream."),
                                            mapping={"chi": bersaglio}, exclude=[bersaglio])
        return T("Svegli {nome}, che riemerge dal sogno.",
                 "You wake {nome}, who emerges from the dream.").format(nome=N(bersaglio))

    bersaglio.msg(T("{nome} ti scuote finche' non ti svegli di soprassalto.",
                    "{nome} shakes you until you wake with a start.").format(nome=N(personaggio)))
    if bersaglio.location:
        bersaglio.location.msg_contents(
            T("{chi} si sveglia di soprassalto.", "{chi} wakes with a start."),
            mapping={"chi": bersaglio}, exclude=[personaggio, bersaglio]
        )
    return T("Svegli {nome}.", "You wake {nome}.").format(nome=N(bersaglio))


def avvia_rigenerazione():
    """Crea lo script globale del tick di rigenerazione se non e' gia'
    in esecuzione (idempotente, come avvia_sopravvivenza in
    world/sopravvivenza.py)."""
    from evennia.scripts.models import ScriptDB

    esistente = ScriptDB.objects.filter(db_key="rigenerazione")
    if esistente:
        return esistente[0]
    from evennia.utils import create
    return create.create_script("typeclasses.scripts.RigenerazioneScript")
