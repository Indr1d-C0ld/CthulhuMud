"""
AFFECTS/RAFFECTS (Fase K, nona tornata): confermati dalla fonte
(helps/raffects.txt, pagina unica per entrambi i comandi). AFFECTS elenca
i modificatori temporanei attivi sul personaggio (incantesimi, veleno,
malattia, ecc.); RAFFECTS fa lo stesso per la stanza/area attuale (es.
no_morgue - vedi world/combat.py:_morte_personaggio). Fino a questa
tornata non esisteva alcun modo per il giocatore di vedere i propri
stati/buff attivi, nonostante il sistema (world/effetti.py, Fase K sesta
tornata) li gestisse gia' tutti con una scadenza reale.

Implementazione generica: legge direttamente gli Script di scadenza gia'
esistenti (StatoScadenzaScript/SottorazzaBuffExpireScript/
EffettoPeriodicoScript) invece di mantenere un registro parallelo -
qualunque nuovo incantesimo che li riusa appare automaticamente qui senza
bisogno di aggiungere nulla apposta.
"""

from evennia import Command

from world.lingua import T

# Audit del 15 dicembre 2026 (MAG-18): i due dizionari coprivano meno di
# meta' degli stati e dei campi in uso, e AFFECTS mostrava a chi gioca in
# inglese nomi italiani («Avvelenato») o id tecnici
# («riflesso_danno_temp»). Ora ci sono tutti: un test
# (tests/test_magia.py) li confronta con le chiavi passate ad applica_stato,
# applica_danno_periodico e applica_buff_temporaneo in tutto il gioco.
_NOMI_STATI = {
    "cieco": T("Accecato/a", "Blinded"),
    "muto": T("Ammutolito/a", "Silenced"),
    "addormentato": T("Addormentato/a", "Asleep"),
    "impaurito": T("Impaurito/a", "Frightened"),
    "vede_invisibile": T("Vede l'Invisibile", "Detect Invisible"),
    "assorbe_magia": T("Assorbimento Magico", "Absorb Magic"),
    "allucinato": T("Allucinato/a", "Hallucinating"),
    "vocalizzato": T("Vocalizzo", "Vocalize"),
    "attraversa_porte": T("Attraversa le Porte", "Pass Door"),
    "duello_magico": T("In Duello Magico", "In a Magical Duel"),
    "astrale": T("Corpo Astrale", "Astral Body"),
    "trance": T("Trance", "Trance"),
    "mortalizzato": T("Mortalizzato/a", "Mortalized"),
    "anima_protetta": T("Guardia dell'Anima", "Soul Guard"),
    "ascetismo": T("Ascetismo", "Asceticism"),
    "rilassato": T("Rilassato/a", "Relaxed"),
    "a_terra": T("A terra", "Knocked down"),
    "affaticato": T("Affaticato/a", "Fatigued"),
    "ammaliato": T("Ammaliato/a", "Charmed"),
    "avvelenato": T("Avvelenato/a", "Poisoned"),
    "furia": T("Furia", "Frenzy"),
    "invecchiato": T("Invecchiato/a", "Aged"),
    "malato": T("Malato/a", "Diseased"),
    "maledetto": T("Maledetto/a", "Cursed"),
    "obeso": T("Appesantito/a", "Bloated"),
    "paralizzato": T("Paralizzato/a", "Paralyzed"),
    "protetto_da_bene": T("Protezione dal Bene", "Protection from Good"),
    "protetto_da_male": T("Protezione dal Male", "Protection from Evil"),
    "punto_da_insetti": T("Punto/a dagli insetti", "Stung by insects"),
    "respira_in_acqua": T("Respira sott'acqua", "Water Breathing"),
    "sbilanciato": T("Sbilanciato/a", "Off balance"),
    "traccia_nascosta": T("Tracce nascoste", "Hidden Trail"),
    "ubriaco": T("Ubriaco/a", "Drunk"),
    "vede_al_buio": T("Vede al buio", "Infravision"),
    "vede_attraverso_maschere": T("Vera Vista", "True Sight"),
    "vera_invisibilita": T("Vera Invisibilita'", "True Invisibility"),
    "vola": T("Vola", "Flying"),
}

# Gli effetti periodici senza stato (Rigenerazione) e quelli sconosciuti
_NOME_RIGENERAZIONE = T("Rigenerazione", "Regeneration")

_NOMI_CAMPI = {
    "bonus_ca_temp": T("Classe Armatura", "Armor Class"),
    "bonus_danno_temp": T("Danno in Combattimento", "Combat Damage"),
    "bonus_colpire": T("Precisione", "Accuracy"),
    "riduzione_danno_temp": T("Resistenza al Danno Fisico", "Physical Damage Resistance"),
    "riduzione_danno_magico_temp": T("Resistenza al Danno Magico", "Magical Damage Resistance"),
    "mod_temp_str": T("Forza", "Strength"), "mod_temp_int": T("Intelligenza", "Intelligence"),
    "mod_temp_wis": T("Saggezza", "Wisdom"),
    "mod_temp_dex": T("Destrezza", "Dexterity"), "mod_temp_con": T("Costituzione", "Constitution"),
    "mod_temp_luck": T("Fortuna", "Luck"), "mod_temp_cha": T("Carisma", "Charisma"),
    "riduzione_danno_temp2": T("Resistenza al Danno Fisico (Parola)", "Physical Damage Resistance (Word)"),
    "riduzione_danno_magico_temp2": T("Resistenza al Danno Magico (Parola)", "Magical Damage Resistance (Word)"),
    "riflesso_danno_temp": T("Scudo di Riflesso", "Reflecting Shield"),
    "bonus_incantesimi": T("Potenza degli Incantesimi", "Spell Power"),
    "lich_empower_no_armi": T("Potere del Lich (niente armi)", "Lich Empower (no weapons)"),
    "classe_armatura_maesta": T("Maesta' (Classe Armatura)", "Majesty (Armor Class)"),
    "wimpy_soglia_ignorata_temp": T("Senza Ritirata", "No Retreat"),
    "forma_nebbia": T("Forma di Nebbia", "Mist Form"),
    "in_rabbia": T("Rabbia", "Rage"),
}

_NOMI_CAMPI_BOOL = {
    "invisibile": T("Invisibilita'", "Invisibility"),
}


def _nome_sconosciuto(chiave):
    """Ripiego per una chiave non ancora nei dizionari: leggibile in
    entrambe le lingue, senza trattini bassi."""
    testo = str(chiave).replace("_", " ").capitalize()
    return T(testo, testo)


def _tempo_leggibile(secondi):
    secondi = max(0, int(secondi))
    if secondi < 60:
        return f"{secondi}s"
    return f"{secondi // 60}m{secondi % 60:02d}s"


class CmdAffects(Command):
    """
    mostra i modificatori temporanei attivi sul tuo personaggio

    Uso:
      affects

    Elenca incantesimi, veleni, malattie e altri effetti che ti stanno
    influenzando in questo momento, con il tempo restante quando
    disponibile.
    """

    help_en = """
    show the temporary modifiers active on your character

    Usage:
      affects

    Lists the spells, poisons, diseases and other effects influencing
    you right now, with the time remaining when available.
    """

    key = "affects"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        righe = []

        for stato in sorted((caller.db.stati or {}).keys()):
            nome = _NOMI_STATI.get(stato) or _nome_sconosciuto(stato)
            righe.append(T("  {nome}", "  {nome}").format(nome=nome))

        # Nota tecnica (Fase K, nona tornata): il .key di questi script viene
        # sempre sovrascritto al momento della creazione (es. key=f"buff_
        # {campo}", key=f"stato_{stato}") - identificarli per TIPO
        # (is_typeclass) invece che per .key, che qui non e' affidabile.
        for script in caller.scripts.all():
            if script.is_typeclass("typeclasses.scripts.SottorazzaBuffExpireScript", exact=False):
                campo = script.db.campo
                nome = _NOMI_CAMPI.get(campo) or _nome_sconosciuto(campo)
                resto = _tempo_leggibile(script.time_until_next_repeat() or 0)
                righe.append(T("  {nome} (scade tra {resto})", "  {nome} (expires in {resto})").format(
                    nome=nome, resto=resto))
            elif script.is_typeclass("typeclasses.scripts.StatoScadenzaScript", exact=False) and script.db.campo_bool:
                nome = _NOMI_CAMPI_BOOL.get(script.db.campo_bool) or _nome_sconosciuto(script.db.campo_bool)
                resto = _tempo_leggibile(script.time_until_next_repeat() or 0)
                righe.append(T("  {nome} (scade tra {resto})", "  {nome} (expires in {resto})").format(
                    nome=nome, resto=resto))
            elif script.is_typeclass("typeclasses.scripts.EffettoPeriodicoScript", exact=False):
                stato = script.db.stato
                if stato:
                    nome = _NOMI_STATI.get(stato) or _nome_sconosciuto(stato)
                elif script.db.cura:
                    nome = _NOME_RIGENERAZIONE
                else:
                    nome = T("Effetto periodico", "Periodic effect")
                rimasti = (script.db.tick_totali or 0) - (script.db.tick_fatti or 0)
                righe.append(T("  {nome} ({rimasti} colpi rimasti)", "  {nome} ({rimasti} ticks left)").format(
                    nome=nome, rimasti=rimasti))

        if not righe:
            caller.msg(T("Non hai alcun effetto attivo al momento.", "You have no active effects at the moment."))
            return
        from world.lingua import unisci
        caller.msg(T("Effetti attivi su di te:\n", "Active effects on you:\n") + unisci("\n", righe))


_FLAG_STANZA = {
    "no_morgue": T("no_morgue (i cadaveri restano dove si muore, invece di finire in morgue)",
                   "no_morgue (corpses stay where they die, instead of ending up in the morgue)"),
    # Audit del 15 dicembre 2026 (MAG-18): gli effetti degli incantesimi
    # sulla stanza (world/illuminazione.py, Controllo del Tempo)
    "luce_permanente": T("Luce Continua (una luce arcana che non si spegne)",
                         "Continual Light (an arcane light that never goes out)"),
    "buio_permanente": T("Buio permanente", "Permanent darkness"),
}

# Stati temporanei della stanza (db.stati della stanza, con scadenza)
_STATI_STANZA = {
    "buio_magico": T("Oscurita' magica", "Magical darkness"),
    "luce_magica": T("Luce magica", "Magical light"),
}


def _meteo_evocato(stanza):
    """Il tempo voluto da un incantesimo (Controllo del Tempo), all'aperto:
    e' dell'area, non della stanza (world/meteo.py)."""
    from world import meteo

    area = meteo.area_aperta(stanza)
    if area is None or not meteo.evocato(area):
        return None
    return T("Meteo: {tempo} (evocato)", "Weather: {tempo} (summoned)").format(tempo=meteo.NOMI[meteo.tempo(area)])


class CmdRaffects(Command):
    """
    mostra gli effetti/flag attivi sulla stanza attuale

    Uso:
      raffects

    Elenca le proprieta' speciali della stanza in cui ti trovi, come
    no_morgue.
    """

    help_en = """
    show the effects/flags active on the current room

    Usage:
      raffects

    Lists the special properties of the room you are in, such as
    no_morgue.
    """

    key = "raffects"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        stanza = caller.location
        if not stanza:
            caller.msg(T("Non sei da nessuna parte.", "You are nowhere."))
            return
        righe = [
            descrizione for campo, descrizione in _FLAG_STANZA.items()
            if getattr(stanza.db, campo, False)
        ]
        stati = stanza.db.stati or {}
        righe += [descrizione for stato, descrizione in _STATI_STANZA.items() if stati.get(stato)]
        tempo_evocato = _meteo_evocato(stanza)
        if tempo_evocato:
            righe.append(tempo_evocato)
        if not righe:
            caller.msg(T("Questa stanza non ha effetti speciali attivi.", "This room has no special effects active."))
            return
        from world.lingua import unisci
        caller.msg(T("Effetti attivi su questa stanza:\n  ", "Active effects on this room:\n  ") + unisci("\n  ", righe))
