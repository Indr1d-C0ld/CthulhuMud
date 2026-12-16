"""
FOLLOW/GROUP (Fase K, tredicesima tornata). Confermato dalla fonte
(helps/follow.txt, unica pagina condivisa da FOLLOW/GROUP/NOFOLLOW):

    "The FOLLOW command will force your character to tag along behind
    another character, following them from room to room. To stop
    following someone else, simply FOLLOW yourself. The GROUP command
    forms a single fighting group with a player who is following you.
    Characters who fight in a group fight combine their various
    strengths into a more powerful fighting force, share the experience
    from killing, and may communicate with each other with the GTELL
    command. The SPLIT command divides up any money that is taken from
    dead monsters amongst your group, but you can set this action to
    occur automatically with the AUTOSPLIT option. If one member of the
    group is attacked, all the members of the group will automatically
    join the fight (assuming that the characters have the AUTOASSIST
    option toggled). The GROUP command will also boot a character out of
    your group, or they can leave voluntarily by using the FOLLOW
    command. The GROUP command by itself will display the basic
    statistics of everyone currently in your group. In addition, the
    NOFOLLOW command will stop someone who currently follows you from
    following you and prevent you from getting new followers. Typing it
    again will toggle the setting back to allow you to have followers."

Modello dati (tutto su typeclasses.characters.Character):
- db.seguendo: chi sto seguendo (FOLLOW), None se nessuno.
- db.seguaci_giocatori: chi mi segue.
- db.leader_gruppo: il leader del MIO gruppo se sono un membro (non il
  leader stesso). None se non sono in un gruppo, o se sono io il leader.
- db.membri_gruppo: (solo se sono leader) la lista degli altri membri.
- db.non_accetta_seguaci: NOFOLLOW senza argomento (toggle).
- db.autoassist / db.autosplit: le due opzioni AUTO citate dalla fonte
  (helps/auto.txt) specificamente per il gruppo.

Semplificazione dichiarata: SPLIT/AUTOSPLIT nella fonte dividono "il
denaro preso dai mostri morti" - ma questo porting non ha mai
implementato un drop di oro automatico dall'uccisione di un mostro
(l'oro arriva solo da taglie/missioni, vedi world/pk.py): costruire
quel sistema sarebbe andato ben oltre lo scope di FOLLOW/GROUP. SPLIT
qui divide semplicemente l'oro attualmente posseduto dal chiamante tra
i membri del gruppo presenti - AUTOSPLIT resta un interruttore pronto
per quando (e se) un sistema di bottino in oro verra' costruito.
"Combinano le proprie forze in una forza da combattimento piu'
potente" non ha una formula nella fonte: qui e' un piccolo bonus a
colpire per ogni altro membro del gruppo vivo presente nella stanza
(world/gruppo.py:bonus_gruppo_colpire), scelta di design dichiarata.
"""

from world.lingua import N, T


def _leader_di(personaggio):
    """Ritorna il leader del gruppo di personaggio (se stesso, se e'
    lui il leader), o None se non e' in nessun gruppo."""
    if personaggio.db.membri_gruppo:
        return personaggio
    if personaggio.db.leader_gruppo and personaggio.db.leader_gruppo.pk:
        return personaggio.db.leader_gruppo
    return None


def membri_gruppo(personaggio):
    """Lista completa del gruppo di personaggio (leader incluso),
    lista vuota se non e' in nessun gruppo."""
    leader = _leader_di(personaggio)
    if not leader:
        return []
    # un membro cancellato diventa None: vedi sposta_seguaci_giocatori.
    membri = [m for m in (leader.db.membri_gruppo or []) if m is not None and m.pk]
    return [leader] + membri


def bonus_gruppo_colpire(personaggio):
    """+2 a colpire per ogni altro membro del gruppo vivo presente
    nella stessa stanza - vedi nota di modulo su "una forza da
    combattimento piu' potente" (nessuna formula nella fonte)."""
    gruppo = membri_gruppo(personaggio)
    if not gruppo:
        return 0
    alleati_presenti = [
        m for m in gruppo
        if m is not personaggio and m.location == personaggio.location and getattr(m, "vivo", False)
    ]
    return 2 * len(alleati_presenti)


def _segue_a_piedi(seguace, sorgente, destinazione):
    """Audit del 15 dicembre 2026 (CMB-10): FOLLOW portava i seguaci
    ovunque andasse il capo (morte, richiamo, sogno, teletrasporto, GOTO
    dello staff), anche se erano altrove, in combattimento o addormentati,
    e rimetteva nel mondo i personaggi scollegati come corpi inerti. Si
    segue solo chi cammina: il seguace dev'essere nella stanza di partenza,
    collegato, libero e sveglio, e fra le due stanze ci dev'essere
    un'uscita aperta (lo stesso criterio geografico dell'inseguimento dei
    mostri, typeclasses/rooms.py:at_object_leave)."""
    if sorgente is None or destinazione is None or seguace.location != sorgente:
        return False
    try:
        if not seguace.sessions.count():
            return False
    except Exception:
        return False
    if getattr(seguace, "in_combattimento", False) or seguace.db.frozen:
        return False
    from world.posizione import IN_PIEDI
    if (seguace.db.posizione or IN_PIEDI) != IN_PIEDI or (seguace.db.stati or {}).get("addormentato"):
        return False
    return any(
        uscita.destination == destinazione and not uscita.db.chiusa
        for uscita in sorgente.exits
    )


def sposta_seguaci_giocatori(personaggio, sorgente=None):
    """Da chiamare quando personaggio cambia stanza: chi lo segue con
    FOLLOW lo segue automaticamente.

    Il controllo "s is not None" non e' pignoleria: quando un oggetto
    referenziato in un attributo viene cancellato, Evennia restituisce
    None al suo posto, e il vecchio `s.pk` sollevava AttributeError.
    Siccome questa funzione e' chiamata da at_post_move, l'eccezione
    faceva fallire l'intero aggancio post-spostamento - il giocatore
    vedeva "Spostamento non riuscito (at_post_move)" a ogni singolo
    passo, per sempre, finche' qualcuno non ripuliva l'attributo a mano.
    """
    seguaci = [s for s in (personaggio.db.seguaci_giocatori or []) if s is not None and s.pk]
    for seguace in seguaci:
        if seguace.location != personaggio.location and _segue_a_piedi(
                seguace, sorgente, personaggio.location):
            seguace.msg(T("Segui {nome}.", "You follow {nome}.").format(nome=N(personaggio)))
            seguace.move_to(personaggio.location, quiet=True, move_type="follow")
    if seguaci != (personaggio.db.seguaci_giocatori or []):
        personaggio.db.seguaci_giocatori = seguaci


def tenta_follow(personaggio, testo):
    """FOLLOW <bersaglio> / FOLLOW se stesso (per smettere). Ritorna
    (ok, messaggio)."""
    if not testo:
        return False, T("Uso: follow <personaggio>", "Usage: follow <character>")
    testo = testo.strip().lower()
    if testo in ("me", "self", personaggio.key.lower()):
        vecchio = personaggio.db.seguendo
        if not vecchio or not vecchio.pk:
            return False, T("Non stai seguendo nessuno.", "You are not following anyone.")
        seguaci = [s for s in (vecchio.db.seguaci_giocatori or []) if s is not personaggio]
        vecchio.db.seguaci_giocatori = seguaci
        personaggio.db.seguendo = None
        return True, T("Smetti di seguire {nome}.", "You stop following {nome}.").format(nome=N(vecchio))

    bersaglio = personaggio.search(testo)
    if not bersaglio:
        return False, None
    if bersaglio is personaggio:
        return False, T("Non puoi seguire te stesso/a.", "You can't follow yourself.")
    if not hasattr(bersaglio, "db") or not hasattr(bersaglio, "livello_per_equip"):
        return False, T("Non puoi seguire {nome}.", "You can't follow {nome}.").format(nome=N(bersaglio))
    if bersaglio.db.non_accetta_seguaci:
        return False, T("{nome} non accetta nuovi seguaci al momento.",
                        "{nome} is not accepting new followers right now.").format(nome=N(bersaglio))

    vecchio = personaggio.db.seguendo
    if vecchio and vecchio.pk:
        vecchio.db.seguaci_giocatori = [s for s in (vecchio.db.seguaci_giocatori or []) if s is not personaggio]

    seguaci = bersaglio.db.seguaci_giocatori or []
    if personaggio not in seguaci:
        seguaci.append(personaggio)
    bersaglio.db.seguaci_giocatori = seguaci
    personaggio.db.seguendo = bersaglio
    return True, T("Ora segui {nome}.", "You now follow {nome}.").format(nome=N(bersaglio))


def tenta_nofollow(personaggio, testo):
    """NOFOLLOW (da solo, toggle) / NOFOLLOW <seguace> (lo scaccia
    senza attivare il toggle). Ritorna (ok, messaggio)."""
    testo = (testo or "").strip()
    if not testo:
        personaggio.db.non_accetta_seguaci = not personaggio.db.non_accetta_seguaci
        if personaggio.db.non_accetta_seguaci:
            for seguace in list(personaggio.db.seguaci_giocatori or []):
                seguace.db.seguendo = None
                seguace.msg(T("{nome} non accetta piu' seguaci: smetti di seguirlo/a.",
                              "{nome} no longer accepts followers: you stop following.").format(
                    nome=N(personaggio)))
            personaggio.db.seguaci_giocatori = []
            return True, T("Non accetti piu' nuovi seguaci (i seguaci attuali sono stati congedati).",
                           "You no longer accept new followers (your current followers were dismissed).")
        return True, T("Torni ad accettare seguaci.", "You accept followers again.")

    bersaglio = personaggio.search(testo)
    if not bersaglio:
        return False, None
    seguaci = personaggio.db.seguaci_giocatori or []
    if bersaglio not in seguaci:
        return False, T("{nome} non ti sta seguendo.", "{nome} is not following you.").format(nome=N(bersaglio))
    personaggio.db.seguaci_giocatori = [s for s in seguaci if s is not bersaglio]
    bersaglio.db.seguendo = None
    bersaglio.msg(T("{nome} ti allontana: smetti di seguirlo/a.",
                    "{nome} sends you away: you stop following.").format(nome=N(personaggio)))
    return True, T("Allontani {nome}.", "You send {nome} away.").format(nome=N(bersaglio))


def _rimuovi_dal_gruppo(membro):
    leader = membro.db.leader_gruppo
    if leader and leader.pk:
        leader.db.membri_gruppo = [m for m in (leader.db.membri_gruppo or []) if m is not membro]
    membro.db.leader_gruppo = None


def tenta_group(personaggio, testo):
    """GROUP (mostra) / GROUP <bersaglio> (aggiunge se ti sta seguendo,
    espelle se e' gia' nel gruppo). Ritorna (ok, messaggio)."""
    testo = (testo or "").strip()
    if not testo:
        gruppo = membri_gruppo(personaggio)
        if not gruppo:
            return True, T("Non fai parte di nessun gruppo.", "You are not in any group.")
        righe = [T("Il tuo gruppo:", "Your group:")]
        for membro in gruppo:
            righe.append(f"  {membro.key} - HP {membro.db.hp}/{membro.db.hp_max}, Mana {membro.db.mana}/{membro.db.mana_max}")  # non tradurre: uguale nelle due lingue
        return True, "\n".join(righe)

    bersaglio = personaggio.search(testo)
    if not bersaglio:
        return False, None

    # sono io il leader? (o lo divento ora, se ho gia' qualcuno che mi segue)
    leader = personaggio if not personaggio.db.leader_gruppo else None
    if not leader:
        return False, T("Solo il leader di un gruppo puo' aggiungere o espellere membri.",
                        "Only the leader of a group can add or remove members.")

    if bersaglio.db.leader_gruppo is personaggio:
        _rimuovi_dal_gruppo(bersaglio)
        bersaglio.msg(T("{nome} ti espelle dal gruppo.", "{nome} removes you from the group.").format(
            nome=N(personaggio)))
        return True, T("Espelli {nome} dal gruppo.", "You remove {nome} from the group.").format(
            nome=N(bersaglio))

    if bersaglio not in (personaggio.db.seguaci_giocatori or []):
        return False, T("{nome} deve prima seguirti (FOLLOW) per unirsi al tuo gruppo.",
                        "{nome} must follow you first (FOLLOW) to join your group.").format(nome=N(bersaglio))
    if bersaglio.db.leader_gruppo:
        return False, T("{nome} fa gia' parte di un altro gruppo.",
                        "{nome} is already in another group.").format(nome=N(bersaglio))

    membri = personaggio.db.membri_gruppo or []
    membri.append(bersaglio)
    personaggio.db.membri_gruppo = membri
    bersaglio.db.leader_gruppo = personaggio
    bersaglio.msg(T("{nome} ti aggiunge al gruppo.", "{nome} adds you to the group.").format(
        nome=N(personaggio)))
    return True, T("{nome} si unisce al tuo gruppo.", "{nome} joins your group.").format(nome=N(bersaglio))


def gtell(personaggio, testo):
    """GTELL <messaggio>: comunica con tutto il gruppo. Ritorna
    (ok, messaggio)."""
    if not testo:
        return False, T("Uso: gtell <messaggio>", "Usage: gtell <message>")
    gruppo = membri_gruppo(personaggio)
    if not gruppo:
        return False, T("Non fai parte di nessun gruppo.", "You are not in any group.")
    for membro in gruppo:
        if membro is not personaggio:
            # cio' che scrive il giocatore (testo) non si traduce
            membro.msg(T("|c[gruppo] {nome}:|n {testo}", "|c[group] {nome}:|n {testo}").format(
                nome=personaggio.key, testo=testo))
    return True, T("|c[gruppo] tu:|n {testo}", "|c[group] you:|n {testo}").format(testo=testo)


def dividi_oro(personaggio):
    """SPLIT: divide l'oro attualmente posseduto dal chiamante tra i
    membri del gruppo presenti nella stessa stanza (chiamante incluso).
    Ritorna (ok, messaggio)."""
    gruppo = [m for m in membri_gruppo(personaggio) if m.location == personaggio.location]
    if len(gruppo) <= 1:
        return False, T("Non hai nessun compagno di gruppo qui con cui dividere l'oro.",
                        "You have no group mates here to split the gold with.")
    oro = personaggio.db.gold or 0
    if oro <= 0:
        return False, T("Non hai oro da dividere.", "You have no gold to split.")
    quota = oro // len(gruppo)
    if quota <= 0:
        return False, T("Hai troppo poco oro per dividerlo tra tutti.",
                        "You have too little gold to split among everyone.")
    personaggio.db.gold = oro - quota * (len(gruppo) - 1)
    for membro in gruppo:
        if membro is not personaggio:
            membro.db.gold = (membro.db.gold or 0) + quota
            membro.msg(T("{nome} divide il bottino: ricevi {quota} oro.",
                         "{nome} splits the loot: you receive {quota} gold.").format(
                nome=personaggio.key, quota=quota))
    return True, T("Dividi {quota} oro a testa tra i {n} membri del gruppo presenti.",
                   "You split {quota} gold each among the {n} group members present.").format(
        quota=quota, n=len(gruppo))


def condividi_xp_gruppo(uccisore, xp, vittima=None):
    """Se uccisore e' in un gruppo, l'XP viene divisa tra i membri
    presenti nella stessa stanza (uccisore incluso) invece di andare
    tutta a lui - confermato qualitativamente dalla fonte ("share the
    experience from killing"), formula di divisione non specificata:
    scelta di design esplicita (divisione equa).

    Audit del 15 dicembre 2026 (CMB-5): l'XP da dividere era quella di chi
    dava il colpo finale. Con un compagno di livello 0 a finire il mostro,
    un personaggio di livello 100 prendeva 997 XP invece di 95, e il
    compagno saliva di tre livelli senza rischi. Se si conosce la vittima,
    la base e' l'XP che ne ricaverebbe il membro piu' forte presente (la
    piu' bassa, world.esperienza.xp_da_uccisione), divisa fra tutti."""
    gruppo = [m for m in membri_gruppo(uccisore) if m.location == uccisore.location]
    if len(gruppo) <= 1:
        return {uccisore: xp}
    if vittima is not None:
        from world.esperienza import xp_da_uccisione
        xp = min([xp] + [xp_da_uccisione(m, vittima) for m in gruppo if m is not uccisore])
    quota = max(1, xp // len(gruppo))
    return {membro: quota for membro in gruppo}


def assist_automatico(vittima, attaccante):
    """Se vittima e' in un gruppo, i membri presenti con AUTOASSIST
    attivo si uniscono automaticamente al combattimento contro
    attaccante - confermato dalla fonte."""
    gruppo = membri_gruppo(vittima)
    for membro in gruppo:
        if (
            membro is not vittima
            and membro.location == vittima.location
            and membro.db.autoassist
            and getattr(membro, "vivo", False)
            and not membro.db.combat_target
        ):
            membro.location.msg_contents(
                T("{membro} si lancia in aiuto di {vittima}!", "{membro} rushes to {vittima}'s aid!"),
                mapping={"membro": membro, "vittima": vittima})
            membro.avvia_combattimento(attaccante)
