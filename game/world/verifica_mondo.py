"""Controlli di coerenza del mondo: COSTRUISCIMONDO/VERIFICA.

Audit del 15 dicembre 2026 (ECO-20): i controlli usati dai revisori
(stanze senza inglese, uscite senza ritorno, PNG senza stanza, voci di
negozio incomplete) hanno trovato cinque difetti in pochi minuti, ma
stavano fuori dal progetto. Qui girano sul database vivo, in sola lettura:
non cambiano niente, dicono solo che cosa non torna.

verifica() restituisce una lista di (categoria, descrizione), vuota se il
mondo e' coerente."""

ROOM = "typeclasses.rooms.Room"
EXIT = "typeclasses.exits.Exit"
NPC = "typeclasses.npcs.NPC"

# Nomi propri, uguali nelle due lingue: non serve un nome inglese
USCITE_SENZA_INGLESE_AMMESSE = {"cairo", "arkham"}
STANZE_ESCLUSE = {"Limbo"}

CATEGORIE = {
    "stanza": ("Stanze", "Rooms"),
    "uscita": ("Uscite", "Exits"),
    "png": ("PNG", "NPCs"),
    "negozio": ("Negozi", "Shops"),
}


def _attributi(ids, chiave):
    """{id oggetto: valore} dell'attributo `chiave` per gli oggetti dati,
    con una sola interrogazione."""
    from evennia.typeclasses.attributes import Attribute

    valori = {}
    for att in Attribute.objects.filter(objectdb__id__in=ids, db_key=chiave).prefetch_related("objectdb_set"):
        for obj in att.objectdb_set.all():
            valori[obj.id] = att.value
    return valori


def verifica():
    from evennia.objects.models import ObjectDB

    from world.lingua import T

    problemi = []
    stanze = list(ObjectDB.objects.filter(db_typeclass_path=ROOM).exclude(db_key__in=STANZE_ESCLUSE))
    uscite = list(ObjectDB.objects.filter(db_typeclass_path=EXIT))
    png = list(ObjectDB.objects.filter(db_typeclass_path=NPC))
    id_stanze = [s.id for s in stanze]

    # Stanze: descrizione e inglese
    desc = _attributi(id_stanze, "desc")
    nome_en = _attributi(id_stanze, "nome_en")
    desc_en = _attributi(id_stanze, "desc_en")
    for s in stanze:
        if not desc.get(s.id):
            problemi.append(("stanza", T("{chi}: senza descrizione",
                                       "{chi}: no description").format(chi=f"{s.dbref} {s.key}")))
        if not nome_en.get(s.id):
            problemi.append(("stanza", T("{chi}: senza nome inglese",
                                       "{chi}: no English name").format(chi=f"{s.dbref} {s.key}")))
        if desc.get(s.id) and not desc_en.get(s.id):
            problemi.append(("stanza", T("{chi}: senza descrizione inglese",
                                       "{chi}: no English description").format(chi=f"{s.dbref} {s.key}")))

    # Uscite: destinazione, ritorno, inglese
    coppie = {(u.db_location_id, u.db_destination_id) for u in uscite}
    nome_en_uscite = _attributi([u.id for u in uscite], "nome_en")
    for u in uscite:
        dove = f"{u.dbref} {u.db_location.key if u.db_location else '?'} --{u.key}-->"
        if not u.db_location_id:
            problemi.append(("uscita", T("{dove}: senza stanza d'origine",
                                       "{dove}: no origin room").format(dove=dove)))
            continue
        if not u.db_destination_id:
            problemi.append(("uscita", T("{dove}: senza destinazione",
                                       "{dove}: no destination").format(dove=dove)))
            continue
        if (u.db_destination_id, u.db_location_id) not in coppie:
            problemi.append(("uscita", T("{dove} {arrivo}: senza uscita di ritorno",
                                       "{dove} {arrivo}: no return exit").format(dove=dove, arrivo=u.db_destination.key)))
        if not nome_en_uscite.get(u.id) and u.key.lower() not in USCITE_SENZA_INGLESE_AMMESSE:
            problemi.append(("uscita", T("{dove}: senza nome inglese",
                                       "{dove}: no English name").format(dove=dove)))

    # PNG: stanza, punti ferita, livello, descrizione inglese
    id_png = [p.id for p in png]
    hp = _attributi(id_png, "hp")
    livello = _attributi(id_png, "livello")
    desc_png = _attributi(id_png, "desc")
    desc_en_png = _attributi(id_png, "desc_en")
    for p in png:
        chi = f"{p.dbref} {p.key}"
        if not p.db_location_id:
            problemi.append(("png", T("{chi}: senza stanza",
                                       "{chi}: no room").format(chi=chi)))
        if (hp.get(p.id) or 0) <= 0:
            problemi.append(("png", T("{chi}: punti ferita {v}",
                                       "{chi}: hit points {v}").format(chi=chi, v=hp.get(p.id))))
        if not isinstance(livello.get(p.id), int) or livello.get(p.id) < 1:
            problemi.append(("png", T("{chi}: livello {v!r}",
                                       "{chi}: level {v!r}").format(chi=chi, v=livello.get(p.id))))
        if desc_png.get(p.id) and not desc_en_png.get(p.id):
            problemi.append(("png", T("{chi}: senza descrizione inglese",
                                       "{chi}: no English description").format(chi=chi)))

    # Negozi: prezzi e testi delle voci
    from evennia.typeclasses.attributes import Attribute

    for att in Attribute.objects.filter(db_key="negozio", objectdb__isnull=False).prefetch_related("objectdb_set"):
        for venditore in att.objectdb_set.all():
            voci = att.value or []
            if not voci:
                problemi.append(("negozio", T("{chi}: senza merce",
                                       "{chi}: no goods").format(chi=f"{venditore.dbref} {venditore.key}")))
            viste = set()
            for voce in voci:
                chiave = str(voce.get("chiave") or "?")
                dove = f"{venditore.key}, {chiave}"
                prezzo = voce.get("prezzo")
                if not isinstance(prezzo, int) or isinstance(prezzo, bool) or prezzo <= 0:
                    problemi.append(("negozio", T("{dove}: prezzo {v!r}",
                                       "{dove}: price {v!r}").format(dove=dove, v=prezzo)))
                for campo in ("chiave", "nome", "descrizione", "nome_en", "descrizione_en"):
                    if not voce.get(campo):
                        problemi.append(("negozio", T("{dove}: manca {v}",
                                       "{dove}: missing {v}").format(dove=dove, v=campo)))
                if chiave.lower() in viste:
                    problemi.append(("negozio", T("{dove}: chiave doppia",
                                       "{dove}: duplicate key").format(dove=dove)))
                viste.add(chiave.lower())
    return problemi


def riepilogo(problemi, massimo_per_categoria=15):
    """Le righe da mostrare a chi ha lanciato la verifica."""
    from world.lingua import T

    if not problemi:
        return [T("Nessun problema: il mondo e' coerente.", "No problems: the world is consistent.")]
    righe = [T("|y{n} problemi trovati.|n", "|y{n} problems found.|n").format(n=len(problemi))]
    for categoria, (it, en) in CATEGORIE.items():
        voci = [testo for cat, testo in problemi if cat == categoria]
        if not voci:
            continue
        righe.append(T("|w{nome}|n: {n}", "|w{nome}|n: {n}").format(nome=T(it, en), n=len(voci)))
        righe.extend(f"  {v}" for v in voci[:massimo_per_categoria])
        if len(voci) > massimo_per_categoria:
            righe.append(T("  ... e altri {n}", "  ... and {n} more").format(n=len(voci) - massimo_per_categoria))
    return righe
