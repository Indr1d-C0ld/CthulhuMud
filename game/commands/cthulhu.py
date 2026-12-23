"""
Comandi di base di CthulhuMUD ITA Redux (M2): SCORE, TRAIN, PRACTICE,
LEARN, DEBATE, PROF LIST/CHANGE.

Nessuna magia qui (arriva con M5): questi comandi coprono solo
l'acquisizione e la crescita delle skill non magiche, piu' la gestione
della professione attiva.
"""

import re
import time

from django.conf import settings

import evennia
from evennia import Command
from evennia import utils as evennia_utils
from evennia.commands.default.general import CmdSay as DefaultCmdSay
from evennia.commands.default.muxcommand import MuxCommand
from evennia.objects.objects import DefaultObject

from world.skills import (
    SKILLS, nome_skill, descrizione_skill,
    GRUPPI_SKILLS, CATEGORIE_GENERALI, skills_conosciute, professioni_con_skill,
)
from world.professions_newbie import NEWBIE_PROFESSIONS, nome_professione
from world.combat import valuta_forza_relativa, tenta_fuga
from world.events import EventContext, EventDispatcher
from world.spells import SPELLS
from world.magic import lancia_incantesimo
from world.lingua import T, TN, N, lingua_di, unisci


def _varianti(valore):
    """Le forme minuscole di un nome dei dati (italiana e, se e' un T
    bilingue, inglese): chi scrive puo' usare l'una o l'altra."""
    if valore is None:
        return ()
    per = getattr(valore, "per", None)
    forme = (per("it").lower(), per("en").lower()) if per is not None else (str(valore).lower(),)
    # Revisione della tornata 4: "Mi-Go Scientist" (LIN-11) non si trovava
    # piu' come "migo scientist", il nome del MUD originale: vale anche la
    # forma senza trattini.
    return tuple(dict.fromkeys(forme + tuple(f.replace("-", "") for f in forme)))


# I tipi di orrore dei mostri (world/mostri.py, tipo_orrore) sono chiavi
# italiane salvate sui personaggi (db.resistenze_paura): qui solo il nome
# che si mostra in inglese.
TIPI_ORRORE_EN = {
    "antichi": "ancient ones", "esterni": "outer beings", "non_morti": "undead",  # non tradurre
    "occulto": "occult", "onirici": "dream creatures", "profondi": "deep ones",  # non tradurre
    "sconosciuto": "unknown",
}


# Le categorie delle skill (world/skills.py) sono chiavi italiane: qui
# solo il nome che si mostra.
_CATEGORIE_EN = {
    "accademica": "academic", "arma": "weapon", "artigianato": "crafting",
    "combattimento": "combat", "conoscenza": "knowledge", "furtiva": "stealth",
    "lingua": "language", "musicale": "musical", "occulta": "occult",
    "sociale": "social", "sopravvivenza": "survival", "utilita": "utility",
}


def _nome_categoria(categoria):
    if categoria in _CATEGORIE_EN:
        return T(categoria, _CATEGORIE_EN[categoria])
    return categoria


def _trova_skill_per_nome(testo):
    """Trova una skill per chiave interna o per nome italiano (anche parziale)."""
    testo = testo.strip().lower()
    if testo in SKILLS:
        return testo
    for sid, dati in SKILLS.items():
        if testo in _varianti(dati["nome"]):
            return sid
    for sid, dati in SKILLS.items():
        if any(testo in v for v in _varianti(dati["nome"])):
            return sid
    return None


# Audit del 15 dicembre 2026 (ECO-7): la ricerca per parte del nome
# accettava la stringa vuota e una sola lettera, e prendeva la prima
# professione dell'elenco: PROF CHANGE senza nome cambiava professione e
# spendeva 3 practice. Ora servono almeno 3 lettere e un solo risultato.
MINIMO_LETTERE_PARZIALE = 3


def _unica_parziale(testo, nomi_per_id):
    """L'id il cui nome contiene `testo`, se e' uno solo e `testo` ha
    almeno MINIMO_LETTERE_PARZIALE lettere; altrimenti None."""
    if len(testo) < MINIMO_LETTERE_PARZIALE:
        return None
    trovati = [pid for pid, nomi in nomi_per_id.items() if any(testo in v for v in nomi)]
    return trovati[0] if len(trovati) == 1 else None


def _trova_professione_per_nome(testo):
    """Trova una professione newbie per chiave interna o per nome italiano."""
    testo = testo.strip().lower()
    if not testo:
        return None
    if testo in NEWBIE_PROFESSIONS:
        return testo
    for pid, dati in NEWBIE_PROFESSIONS.items():
        if testo in _varianti(dati["nome_m"]) + _varianti(dati["nome_f"]):
            return pid
    return _unica_parziale(testo, {pid: _varianti(dati["nome_m"]) + _varianti(dati["nome_f"])
                                   for pid, dati in NEWBIE_PROFESSIONS.items()})


_APICI = "'\""
_PAROLE_MASSIME_NOME = []  # calcolato al primo uso: le parole del nome d'incantesimo piu' lungo


def _parole_massime_nome():
    if not _PAROLE_MASSIME_NOME:
        lunghezze = [len(sid.split("_")) for sid in SPELLS]
        for voce in SPELLS.values():
            nome = voce["nome"]
            for testo in ((nome.per("it"), nome.per("en")) if hasattr(nome, "per") else (nome,)):
                lunghezze.append(len(str(testo).split()))
        _PAROLE_MASSIME_NOME.append(max(lunghezze))
    return _PAROLE_MASSIME_NOME[0]


def _estrai_incantesimo_e_bersaglio(args):
    """'nome incantesimo' resto  oppure  nomeincantesimo resto (come CAST originale).

    Audit del 15 dicembre 2026 (MAG-13): la regex chiudeva l'apice al primo
    apostrofo, e dieci nomi italiani («Lama dell'Anima», «Falo' Magico»...)
    non si lanciavano in nessuna forma; senza apici, poi, la prima parola
    bastava («cast fulmine a catena X» lanciava Fulmine). Ora si prova il
    nome piu' lungo che corrisponde a un incantesimo, parola per parola,
    dalle piu' alle meno. Se il giocatore apre un apice, prima si provano
    i tagli in cui quell'apice si chiude: il confine che ha scelto lui
    vale piu' di un nome piu' lungo. Se nessun taglio corrisponde, vale la
    lettura di prima (che portera' a «Incantesimo sconosciuto»)."""
    args = args.strip()
    parole = list(re.finditer(r"\S+", args))
    if parole:
        apice = args[0] if args[0] in _APICI else None
        tagli = list(range(min(len(parole), _parole_massime_nome()), 0, -1))
        if apice:
            chiusi = [k for k in tagli if parole[k - 1].group().endswith(apice)
                      and parole[k - 1].end() - parole[0].start() > 1]
            tagli = chiusi + [k for k in tagli if k not in chiusi]
        for k in tagli:
            candidato = args[:parole[k - 1].end()]
            if _trova_incantesimo_per_nome(candidato):
                return candidato.strip(_APICI).strip(), args[parole[k - 1].end():].strip()
    m = re.match(r"""^['"](.+?)['"]\s*(.*)$""", args)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    parti = args.split(None, 1)
    nome = parti[0] if parti else ""
    resto = parti[1] if len(parti) > 1 else ""
    return nome, resto


_INCANTESIMI_BERSAGLIO_GLOBALE = {
    "gate", "summon", "teleport",
    # Fase K, ottava tornata: Evoca Antico teletrasporta un Antico (staff)
    # da qualunque parte del mondo, per sua stessa natura. Anima Arma
    # serve esplicitamente a recuperare un'arma persa "altrove nel
    # mondo" (fonte: "particularly useful if the weapon has been lost"):
    # senza ricerca globale non potrebbe mai raggiungere il suo scopo.
    "summon_old", "animate_weapon",
    # Fase K, decima tornata: Incognito maschera il lanciatore con
    # l'aspetto di un NPC che non deve trovarsi nella stessa stanza.
    # Agonia stava qui ("chiunque nell'area"), ma la ricerca era sul mondo
    # intero: uccideva a distanza chiunque, anche chi non era collegato.
    # Ora colpisce nella stanza, come ogni altro attacco (audit del 15
    # dicembre 2026, MAG-8).
    "incognito",
}


def _trova_incantesimo_per_nome(testo):
    # world.spells.trova_incantesimo (incarico `magia`) accetta id, nome
    # italiano e nome inglese originale, senza badare a maiuscole, apici,
    # spazi e trattini bassi. Finche' i rami non sono uniti puo' mancare:
    # allora vale la ricerca qui sotto.
    try:
        from world.spells import trova_incantesimo
    except ImportError:
        trova_incantesimo = None
    if trova_incantesimo is not None:
        return trova_incantesimo(testo)
    testo = testo.strip().lower()
    if testo in SPELLS:
        return testo
    for sid, dati in SPELLS.items():
        if testo in _varianti(dati["nome"]):
            return sid
    return None


ATTRIBUTI_MAPPA = {
    "forza": "str", "str": "str",
    "intelligenza": "int", "int": "int",
    "saggezza": "wis", "wis": "wis",
    "destrezza": "dex", "dex": "dex",
    "costituzione": "con", "con": "con",
    "fortuna": "luck", "luck": "luck",
    "carisma": "cha", "cha": "cha",
    # i nomi inglesi (TRADUZIONE.md, 3.6)
    "strength": "str", "intelligence": "int", "wisdom": "wis",
    "dexterity": "dex", "constitution": "con", "charisma": "cha",
}


class CmdScore(Command):
    """
    Mostra la scheda del personaggio.

    Uso:
      score
    """

    help_en = """
    Shows your character sheet.

    Usage:
      score
    """
    key = "score"
    aliases = ["sc"]
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if hasattr(caller, "scheda"):
            caller.msg(caller.scheda())
            return
        # Un giocatore puo' trovarsi a controllare un NPC (Yithian
        # MINDTRANSFER, vedi world/yithian.py): quel corpo non ha una
        # scheda completa come un Character, solo i valori di base.
        righe = [T("|w{nome}|n (corpo posseduto)", "|w{nome}|n (possessed body)").format(nome=N(caller))]
        righe.append(T("HP {hp}/{hp_max}  Mana {mana}/{mana_max}  Movimento {move}/{move_max}",
                       "HP {hp}/{hp_max}  Mana {mana}/{mana_max}  Moves {move}/{move_max}").format(
            hp=caller.db.hp, hp_max=caller.db.hp_max, mana=caller.db.mana, mana_max=caller.db.mana_max,
            move=caller.db.move, move_max=caller.db.move_max))
        if caller.db.yithian_originale:
            righe.append(T("Corpo Yithiano originale: {nome} (usa RETURN per tornare)",
                           "Original Yithian body: {nome} (use RETURN to go back)").format(
                nome=N(caller.db.yithian_originale)))
        caller.msg(unisci("\n", righe))


class CmdExperience(Command):
    """
    Mostra livello, esperienza ed effetti collegati.

    Uso:
      experience
      xp
    """

    help_en = """
    Shows your level, experience and related effects.

    Usage:
      experience
      xp
    """
    key = "experience"
    aliases = ["xp"]
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        from world.esperienza import xp_necessaria, livello_effettivo

        caller = self.caller
        if not caller.db.active_profession:
            caller.msg(T("Non hai ancora una professione attiva: nessuna esperienza da mostrare.",
                         "You have no active profession yet: no experience to show."))
            return
        livello = caller.livello_professione(caller.db.active_profession)
        necessaria = xp_necessaria(livello)
        percentuale = 100 * (caller.db.xp or 0) / necessaria if necessaria else 0
        righe = [
            T("Livello: {livello}", "Level: {livello}").format(livello=livello),
            T("Livello effettivo (combattimento): {livello}",
              "Effective level (combat): {livello}").format(livello=livello_effettivo(caller)),
            T("Livello talento (oggetti utilizzabili, +10): vedi EQUIPMENT",
              "Talent level (usable items, +10): see EQUIPMENT"),
            T("Esperienza: {xp}/{necessaria} ({percentuale:.1f}% al prossimo livello)",
              "Experience: {xp}/{necessaria} ({percentuale:.1f}% to next level)").format(
                xp=caller.db.xp or 0, necessaria=necessaria, percentuale=percentuale),
        ]
        resistenze = caller.db.resistenze_paura or {}
        if resistenze:
            dettaglio = unisci(", ", (
                unisci("", [T(tipo, TIPI_ORRORE_EN.get(tipo, tipo)), ": ", str(v)])
                for tipo, v in sorted(resistenze.items())))
            righe.append(T("Resistenza a paura/perdita di sanity per tipo: {dettaglio}",
                           "Resistance to fear/sanity loss by type: {dettaglio}").format(dettaglio=dettaglio))
        else:
            righe.append(T("Resistenza a paura/perdita di sanity per tipo: nessuna ancora",
                           "Resistance to fear/sanity loss by type: none yet"))
        caller.msg(unisci("\n", righe))


class CmdRighteouskill(Command):
    """
    Alterna l'opzione RIGHTEOUSKILL.

    Uso:
      righteouskill

    Se attiva, uccidere NPC malvagi sposta il tuo allineamento verso il
    bene e uccidere NPC buoni lo sposta verso il male; se disattiva,
    ogni uccisione sposta il tuo allineamento verso il male (e l'XP
    guadagnata e' leggermente inferiore).
    """

    help_en = """
    Toggles the RIGHTEOUSKILL option.

    Usage:
      righteouskill

    When on, killing evil NPCs shifts your alignment toward good and
    killing good NPCs shifts it toward evil; when off, every kill
    shifts your alignment toward evil (and the XP gained is slightly
    lower).
    """
    key = "righteouskill"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.righteouskill = not caller.db.righteouskill
        if caller.db.righteouskill:
            caller.msg(T("L'opzione RIGHTEOUSKILL ora e' attiva.", "The RIGHTEOUSKILL option is now on."))
        else:
            caller.msg(T("L'opzione RIGHTEOUSKILL ora e' disattiva.", "The RIGHTEOUSKILL option is now off."))


class CmdResearch(Command):
    """
    Mostra informazioni su una skill.

    Uso:
      research <skill>
    """

    help_en = """
    Shows information about a skill.

    Usage:
      research <skill>
    """
    key = "research"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: research <skill>", "Usage: research <skill>"))
            return
        skill_id = _trova_skill_per_nome(self.args)
        if not skill_id:
            caller.msg(T("Skill sconosciuta.", "Unknown skill."))
            return
        dati = SKILLS[skill_id]
        rating = (caller.db.skills or {}).get(skill_id)
        righe = [
            f"|w{dati['nome']}|n ({_nome_categoria(dati['categoria'])})",
            T("Il tuo rating: {rating}%", "Your rating: {rating}%").format(rating=rating)
            if rating is not None else T("Non conosci ancora questa skill.", "You don't know this skill yet."),
            "",
            descrizione_skill(skill_id) or T("Nessuna descrizione disponibile.", "No description available."),
        ]
        caller.msg(unisci("\n", righe))


_TRAIN_EXTRA_MAPPA = {
    "hp": "hp", "salute": "hp",
    "mana": "mana",
    "movimento": "move", "move": "move",
    "practice": "practice", "practices": "practice",
    "sanity": "sanity", "sanita": "sanity",
    "movement": "move", "moves": "move",
}


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): il divieto di
# allenare la Fortuna e' confermato dalla fonte originale (helps/attributes.txt).
class CmdTrain(Command):
    """
    spendi i train guadagnati salendo di livello

    Uso:
      train
      train <attributo>
      train hp||mana||movimento||practice||sanity

    Attributi: forza, intelligenza, saggezza, destrezza, costituzione,
    carisma - il costo sale di 1 train ogni volta che alleni lo stesso
    attributo. La Fortuna NON si puo' allenare. Le altre opzioni
    (HP/mana/movimento/practice/sanity) costano sempre 1 train.
    """

    help_en = """
    spend the trains earned by gaining levels

    Usage:
      train
      train <attribute>
      train hp||mana||moves||practice||sanity

    Attributes: strength, intelligence, wisdom, dexterity, constitution,
    charisma - the cost rises by 1 train each time you train the same
    attribute. Luck can NOT be trained. The other options
    (HP/mana/moves/practice/sanity) always cost 1 train.
    """
    key = "train"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        arg = self.args.strip().lower()
        if not arg:
            # Audit del 15 dicembre 2026 (LIN-11c): singolare e plurale
            righe = [TN(caller.db.trains or 0, "Hai {n} train disponibile.", "Hai {n} train disponibili.",
                        "You have {n} train available.", "You have {n} trains available.").format(n=caller.db.trains),
                     "", T("Attributi attuali (costo per il prossimo train):",
                           "Current attributes (cost of the next train):")]
            for nome, chiave in [(T("Forza", "Strength"), "str"), (T("Intelligenza", "Intelligence"), "int"),
                                  (T("Saggezza", "Wisdom"), "wis"),
                                  (T("Destrezza", "Dexterity"), "dex"), (T("Costituzione", "Constitution"), "con"),
                                  (T("Fortuna", "Luck"), "luck"), (T("Carisma", "Charisma"), "cha")]:
                if chiave == "luck":
                    righe.append(T("  {nome}: {valore} (non allenabile)", "  {nome}: {valore} (cannot be trained)").format(
                        nome=nome, valore=caller.valore_attributo(chiave)))
                else:
                    righe.append(T("  {nome}: {valore} (costo: {costo})", "  {nome}: {valore} (cost: {costo})").format(
                        nome=nome, valore=caller.valore_attributo(chiave),
                        costo=caller.costo_train_attributo(chiave)))
            righe.append("")
            righe.append(T("Altre opzioni (1 train ciascuna): HP, Mana, Movimento, Practice, Sanity",
                           "Other options (1 train each): HP, Mana, Moves, Practice, Sanity"))
            righe.append(T("Uso: train <attributo|opzione>", "Usage: train <attribute|option>"))
            caller.msg(unisci("\n", righe))
            return
        chiave_extra = _TRAIN_EXTRA_MAPPA.get(arg)
        if chiave_extra:
            ok, msg = caller.train_extra(chiave_extra)
            caller.msg(msg)
            return
        chiave = ATTRIBUTI_MAPPA.get(arg)
        if not chiave:
            caller.msg(T("Attributo sconosciuto. Scegli tra: forza, intelligenza, saggezza, "
                         "destrezza, costituzione, fortuna, carisma, oppure hp/mana/movimento/"
                         "practice/sanity.",
                         "Unknown attribute. Choose from: strength, intelligence, wisdom, "
                         "dexterity, constitution, luck, charisma, or hp/mana/moves/"
                         "practice/sanity."))
            return
        ok, msg = caller.train_attributo(chiave)
        caller.msg(msg)


class CmdPractice(Command):
    """
    Pratica una skill che gia' conosci, da solo (senza insegnante).

    Uso:
      practice
      practice <skill>
    """

    help_en = """
    Practices a skill you already know, on your own (no teacher).

    Usage:
      practice
      practice <skill>
    """
    key = "practice"
    aliases = ["prac"]
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        arg = self.args.strip()
        skills = caller.db.skills or {}
        if not arg:
            if not skills:
                caller.msg(T("Non conosci ancora nessuna skill.", "You don't know any skills yet."))
                return
            righe = [TN(caller.db.practices or 0, "Hai {n} practice disponibile.", "Hai {n} practice disponibili.",
                        "You have {n} practice available.", "You have {n} practices available.").format(
                n=caller.db.practices), "", T("Le tue skill:", "Your skills:")]
            for sid, rating in sorted(skills.items(), key=lambda kv: str(nome_skill(kv[0]))):
                righe.append(f"  {nome_skill(sid)}: {rating}%")
            caller.msg(unisci("\n", righe))
            return
        skill_id = _trova_skill_per_nome(arg)
        if not skill_id:
            caller.msg(T("Skill sconosciuta.", "Unknown skill."))
            return
        ok, msg = caller.pratica_skill(skill_id)
        caller.msg(msg)


class CmdLearn(Command):
    """
    Impara o migliora una skill da un insegnante presente nella stanza.

    Uso:
      learn <insegnante>
      learn <insegnante> <skill>

    Senza skill elenca che cosa insegna e fino a che punto: di solito
    fino al 90%, ma qualche maestro va oltre (il Maestro Atal di Ulthar
    porta l'occultismo al 95%) e l'armaiolo di Arkham insegna le armi
    fino all'85%.
    """

    help_en = """
    Learns or improves a skill from a teacher in the room.

    Usage:
      learn <teacher>
      learn <teacher> <skill>

    Without a skill it lists what the teacher teaches and how far: usually
    up to 90%, but some masters go further (Master Atal of Ulthar takes
    occult to 95%) and the Arkham gunsmith teaches weapons up to 85%.
    """
    key = "learn"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        args = self.args.strip()
        if not args:
            caller.msg(T("Uso: learn <insegnante> [skill]", "Usage: learn <teacher> [skill]"))
            return
        parti = args.split(None, 1)
        # Audit del 15 dicembre 2026 (ECO-10): l'insegnante si cerca fra chi e'
        # nella stanza, non nella stanza stessa («learn browning» nella
        # Bottega di Charles Browning era ambiguo)
        insegnante = caller.search(parti[0], location=caller.location) if caller.location else None
        if not insegnante:
            return
        insegnabili = insegnante.db.skills_insegnabili or []
        if not insegnabili:
            caller.msg(T("{nome} non ha nulla da insegnarti.", "{nome} has nothing to teach you.").format(
                nome=insegnante.get_display_name(caller)))
            return
        if len(parti) == 1:
            righe = [T("{nome} puo' insegnarti:", "{nome} can teach you:").format(
                nome=insegnante.get_display_name(caller))]
            # Audit del 15 dicembre 2026 (ECO-10): ogni insegnante ha il suo
            # tetto per skill (world/insegnanti.py), e il giocatore lo vede
            from world.insegnanti import tetto_learn
            for sid in insegnabili:
                righe.append(T("  {skill} (fino a {tetto}%)", "  {skill} (up to {tetto}%)").format(
                    skill=nome_skill(sid), tetto=tetto_learn(insegnante, sid)))
            caller.msg(unisci("\n", righe))
            return
        skill_id = _trova_skill_per_nome(parti[1])
        if not skill_id:
            caller.msg(T("Skill sconosciuta.", "Unknown skill."))
            return
        ok, msg = caller.impara_da_insegnante(insegnante, skill_id)
        caller.msg(msg)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): l'elenco dei
# gruppi di skill e' confermato dalla fonte originale (helps/skills.txt).
class CmdSkills(Command):
    """
    elenca le tue skill

    Uso:
      skills
      skills <gruppo>
      skills all

    Gruppi: combat, magic, lang, mlang, alang, clang, nolang, academic,
    cng, production. Senza argomenti mostra le skill generali e di
    combattimento; ALL mostra ogni skill che possiedi, di qualunque
    categoria.
    """

    help_en = """
    list your skills

    Usage:
      skills
      skills <group>
      skills all

    Groups: combat, magic, lang, mlang, alang, clang, nolang, academic,
    cng, production. Without arguments it shows your general and combat
    skills; ALL shows every skill you have, of any category.
    """
    key = "skills"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        gruppo = self.args.strip().lower()
        if not gruppo:
            righe_skill = skills_conosciute(caller, CATEGORIE_GENERALI)
            titolo = T("Skill generali e di combattimento", "General and combat skills")
        elif gruppo == "all":
            righe_skill = skills_conosciute(caller)
            titolo = T("Tutte le tue skill", "All your skills")
        elif gruppo == "nolang":
            righe_skill = skills_conosciute(caller, set(CATEGORIE_GENERALI) | {"occulta"})
            titolo = T("Skill (tutte tranne le lingue)", "Skills (all but languages)")
        elif gruppo in GRUPPI_SKILLS:
            righe_skill = skills_conosciute(caller, GRUPPI_SKILLS[gruppo])
            titolo = f"Skill: {gruppo}"
        else:
            caller.msg(T(
                "Gruppo sconosciuto. Uso: skills [combat||magic||lang||mlang||alang||"
                "clang||nolang||academic||cng||production||all]",
                "Unknown group. Usage: skills [combat||magic||lang||mlang||alang||"
                "clang||nolang||academic||cng||production||all]"
            ))
            return
        if not righe_skill:
            caller.msg(T("Nessuna skill da mostrare.", "No skills to show."))
            return
        righe = [titolo + ":"]
        for sid, rating in righe_skill:
            righe.append(f"  {nome_skill(sid)}: {rating}")
        caller.msg(unisci("\n", righe))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): le due forme
# del comando sono confermate dalla fonte originale (helps/skills.txt).
class CmdSkill(Command):
    """
    mostra i dettagli di una singola skill, o le professioni che la offrono

    Uso:
      skill <skill>
      skill profs <skill>

    SKILL <skill> mostra il tuo rating (e la descrizione); SKILL PROFS
    <skill> mostra quali professioni la offrono e a quale livello.
    """

    help_en = """
    show the details of a single skill, or the professions that offer it

    Usage:
      skill <skill>
      skill profs <skill>

    SKILL <skill> shows your rating (and the description); SKILL PROFS
    <skill> shows which professions offer it and at what level.
    """
    key = "skill"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        args = self.args.strip()
        if not args:
            caller.msg(T("Uso: skill <skill>  oppure  skill profs <skill>",
                         "Usage: skill <skill>  or  skill profs <skill>"))
            return
        parti = args.split(None, 1)
        if parti[0].lower() == "profs" and len(parti) == 2:
            skill_id = _trova_skill_per_nome(parti[1])
            if not skill_id:
                caller.msg(T("Skill sconosciuta.", "Unknown skill."))
                return
            professioni = professioni_con_skill(skill_id)
            if not professioni:
                caller.msg(T("Nessuna professione offre {skill}.", "No profession offers {skill}.").format(
                    skill=nome_skill(skill_id)))
                return
            righe = [T("Professioni che offrono {skill}:", "Professions that offer {skill}:").format(
                skill=nome_skill(skill_id))]
            for nome_prof, livello in professioni:
                righe.append(T("  {prof} (livello {livello})", "  {prof} (level {livello})").format(
                    prof=nome_prof, livello=livello))
            caller.msg(unisci("\n", righe))
            return

        skill_id = _trova_skill_per_nome(args)
        if not skill_id:
            caller.msg(T("Skill sconosciuta.", "Unknown skill."))
            return
        rating = caller.skill_rating(skill_id)
        entry = SKILLS.get(skill_id, {})
        righe = [
            nome_skill(skill_id),
            T("Categoria: {categoria}", "Category: {categoria}").format(
                categoria=_nome_categoria(entry.get("categoria", "?"))),
            T("Il tuo rating: {rating}", "Your rating: {rating}").format(rating=rating),
        ]
        descrizione = descrizione_skill(skill_id)
        if descrizione:
            righe.append(descrizione)
        caller.msg(unisci("\n", righe))


class CmdDebate(Command):
    """
    dibatti una skill che conosci con un altro personaggio

    Uso:
      debate <personaggio> <skill>

    Dibatti gratuitamente una skill che gia' conosci con un personaggio
    presente nella stanza (richiede di conoscere la skill Dibattito, e
    anche l'avversario deve conoscerla).
    """

    help_en = """
    debate a skill you know with another character

    Usage:
      debate <character> <skill>

    Debate, for free, a skill you already know with a character in the
    room (requires knowing the Debate skill, and your opponent must know
    it too).
    """
    key = "debate"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        args = self.args.strip()
        parti = args.split(None, 1)
        if len(parti) < 2:
            caller.msg(T("Uso: debate <personaggio> <skill>", "Usage: debate <character> <skill>"))
            return
        bersaglio = caller.search(parti[0])
        if not bersaglio:
            return
        skill_id = _trova_skill_per_nome(parti[1])
        if not skill_id:
            caller.msg(T("Skill sconosciuta.", "Unknown skill."))
            return
        ok, msg = caller.dibatti_skill(bersaglio, skill_id)
        caller.msg(msg)


def _riga_modificatori(attr):
    """La riga dei modificatori degli attributi di una professione."""
    return T("Modificatori: STR {str}  INT {int}  WIS {wis}  DEX {dex}  CON {con}  FOR.{luck}  CAR.{cha}",
             "Modifiers: STR {str}  INT {int}  WIS {wis}  DEX {dex}  CON {con}  LUCK {luck}  CHA {cha}").format(
        **{k: attr[k] for k in ("str", "int", "wis", "dex", "con", "luck", "cha")})


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): le condizioni
# di accesso alle professioni avanzate, comprese le imprese non ancora
# tracciabili, sono in world/professions_avanzate.py.
class CmdProf(Command):
    """
    gestisci la professione del personaggio

    Uso:
      prof list
      prof list <professione>
      prof change <professione>
      prof advanced
      prof advanced <professione>

    "prof advanced" elenca le 40 professioni avanzate (accesso non
    libero: servono condizioni di livello, razza, allineamento o skill,
    a volte anche imprese particolari; "prof advanced <professione>"
    mostra quelle che ti mancano). "prof change" funziona sia per le
    professioni newbie sia, se le condizioni sono soddisfatte, per
    quelle avanzate.
    """

    help_en = """
    manage your character's profession

    Usage:
      prof list
      prof list <profession>
      prof change <profession>
      prof advanced
      prof advanced <profession>

    "prof advanced" lists the 40 advanced professions (not freely
    available: they require level, race, alignment or skill conditions,
    sometimes particular deeds too; "prof advanced <profession>" shows
    the ones you are missing). "prof change" works both for the newbie
    professions and, if the conditions are met, for the advanced ones.
    """
    key = "prof"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        parti = self.args.strip().split(None, 1)
        if not parti:
            caller.msg(T("Uso: prof list | prof list <professione> | prof change <professione> | prof advanced [professione]",
                         "Usage: prof list | prof list <profession> | prof change <profession> | prof advanced [profession]"))
            return
        sotto = parti[0].lower()
        resto = parti[1] if len(parti) > 1 else ""

        if sotto == "list" and not resto:
            self._lista(caller)
        elif sotto == "list":
            self._dettaglio(caller, resto)
        elif sotto == "change":
            self._cambia(caller, resto)
        elif sotto in ("advanced", "avanzate") and not resto:
            self._lista_avanzate(caller)
        elif sotto in ("advanced", "avanzate"):
            self._dettaglio_avanzata(caller, resto)
        else:
            caller.msg(T("Uso: prof list | prof list <professione> | prof change <professione> | prof advanced [professione]",
                         "Usage: prof list | prof list <profession> | prof change <profession> | prof advanced [profession]"))

    def _trova_avanzata_per_nome(self, testo):
        from world.professions_avanzate import PROFESSIONI_AVANZATE
        testo = testo.strip().lower()
        if not testo:
            return None
        if testo in PROFESSIONI_AVANZATE:
            return testo
        for pid, prof in PROFESSIONI_AVANZATE.items():
            if testo in _varianti(prof["nome"]) + _varianti(prof["nome_originale"]):
                return pid
        # Audit del 15 dicembre 2026 (ECO-7): parte del nome solo se unica
        return _unica_parziale(testo, {pid: _varianti(prof["nome"]) + _varianti(prof["nome_originale"])
                                       for pid, prof in PROFESSIONI_AVANZATE.items()})

    def _lista_avanzate(self, caller):
        from world.professions_avanzate import PROFESSIONI_AVANZATE, valuta_condizioni

        righe = [T("Professioni avanzate (|gverde|n = condizioni gia' soddisfatte):",
                   "Advanced professions (|ggreen|n = conditions already met):")]
        for pid, prof in PROFESSIONI_AVANZATE.items():
            ok, _ = valuta_condizioni(caller, pid)
            colore = "|g" if ok else "|y"
            attivo = T(" |w(attiva)|n", " |w(active)|n") if pid == caller.db.active_profession else ""
            # in inglese il nome e' gia' l'originale: niente parentesi doppia
            # in inglese il nome e' gia' l'originale: la parentesi solo in italiano
            parentesi = T(" ({})".format(prof["nome_originale"]), "")
            righe.append(unisci("", ["  ", colore, prof["nome"], "|n", parentesi, attivo]))
        caller.msg(unisci("\n", righe))

    def _dettaglio_avanzata(self, caller, nome):
        from world.professions_avanzate import PROFESSIONI_AVANZATE, valuta_condizioni

        pid = self._trova_avanzata_per_nome(nome)
        if not pid:
            caller.msg(T("Professione avanzata sconosciuta.", "Unknown advanced profession."))
            return
        prof = PROFESSIONI_AVANZATE[pid]
        attr = prof["modificatori_attributi"]
        ok, mancanti = valuta_condizioni(caller, pid)
        righe = [
            unisci("", ["|w", prof["nome"], "|n",
                        T(" ({})".format(prof["nome_originale"]), "")]),
            "",
            prof["descrizione"],
            "",
            T("Attributo primario: {attributo}", "Primary attribute: {attributo}").format(
                attributo=prof["attributo_primario"].upper()),
            _riga_modificatori(attr),
            "",
        ]
        if ok:
            righe.append(T("|gCondizioni soddisfatte.|n", "|gConditions met.|n"))
        else:
            righe.append(T("Condizioni mancanti:", "Missing conditions:"))
            righe += [f"  - {m}" for m in mancanti]
        tabella_livelli = prof.get("skill_per_livello") or prof.get("spell_per_livello")
        if tabella_livelli:
            righe.append("")
            righe.append(T("Skill/incantesimi per livello (albero completo):",
                           "Skills/spells by level (full tree):"))
            for lvl, skills in sorted(tabella_livelli.items()):
                nomi = ", ".join(nome_skill(s) for s in skills)
                righe.append(f"  {lvl}: {nomi}")
        else:
            righe.append("")
            righe.append(T("(Albero skill/incantesimi completo non ancora trascritto per questa professione.)",
                           "(Full skill/spell tree not yet transcribed for this profession.)"))
        caller.msg(unisci("\n", righe))

    def _lista(self, caller):
        razza = caller.db.race
        righe = [T("Professioni disponibili (|gverde|n = compatibile con la tua razza):",
                   "Available professions (|ggreen|n = compatible with your race):")]
        for pid, prof in NEWBIE_PROFESSIONS.items():
            colore = "|g" if prof["razza"] == razza else "|y"
            attivo = T(" |w(attiva)|n", " |w(active)|n") if pid == caller.db.active_profession else ""
            righe.append(f"  {colore}{prof['nome_m']}|n — {prof['luogo']}{attivo}")
        caller.msg(unisci("\n", righe))

    def _dettaglio(self, caller, nome):
        pid = _trova_professione_per_nome(nome)
        if not pid:
            caller.msg(T("Professione sconosciuta.", "Unknown profession."))
            return
        prof = NEWBIE_PROFESSIONS[pid]
        attr = prof["attributi"]
        righe = [
            f"|w{prof['nome_m']} / {prof['nome_f']}|n",
            "",
            prof["descrizione"],
            "",
            T("Luogo di partenza: {luogo}", "Starting location: {luogo}").format(luogo=prof["luogo"]),
            T("Attributo primario: {attributo}", "Primary attribute: {attributo}").format(
                attributo=attr["primario"].upper()),
            _riga_modificatori(attr),
            "",
            T("Skill per livello:", "Skills by level:"),
        ]
        for lvl, skills in sorted(prof["skill_per_livello"].items()):
            nomi = ", ".join(nome_skill(s) for s in skills)
            righe.append(f"  {lvl}: {nomi}")
        caller.msg(unisci("\n", righe))

    def _cambia(self, caller, nome):
        if not nome.strip():
            # Audit del 15 dicembre 2026 (ECO-7): senza nome si cambiava
            # professione verso la prima dell'elenco.
            caller.msg(T("Uso: prof change <professione> (vedi PROF LIST e PROF ADVANCED)",
                         "Usage: prof change <profession> (see PROF LIST and PROF ADVANCED)"))
            return
        pid = _trova_professione_per_nome(nome)
        if pid:
            if pid == caller.db.active_profession:
                caller.msg(T("Sei gia' in quella professione.", "You already have that profession."))
                return
            ok, msg = caller.cambia_professione_newbie(pid)
            caller.msg(msg)
            return

        pid_avanzata = self._trova_avanzata_per_nome(nome)
        if not pid_avanzata:
            caller.msg(T("Professione sconosciuta.", "Unknown profession."))
            return
        if pid_avanzata == caller.db.active_profession:
            caller.msg(T("Sei gia' in quella professione.", "You already have that profession."))
            return
        ok, msg = caller.cambia_professione_avanzata(pid_avanzata)
        caller.msg(msg)


class CmdAccess(Command):
    """
    mostra il tuo accesso attuale al gioco

    Uso:
      access

    Questo comando mostra la gerarchia dei permessi e a quali gruppi di
    permessi appartieni.
    """

    help_en = """
    shows your current game access

    Usage:
      access

    This command shows the permission hierarchy and which permission
    groups you belong to.
    """

    key = "access"
    aliases = ["groups", "hierarchy"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        """Carica i gruppi di permessi."""

        caller = self.caller
        hierarchy_full = settings.PERMISSION_HIERARCHY
        string = T("\n|wGerarchia dei permessi|n (in salita):\n %s",
                   "\n|wPermission hierarchy|n (climbing):\n %s") % ", ".join(hierarchy_full)

        if caller.account and caller.account.is_superuser:
            cperms = "<Superuser>"  # non tradurre
            pperms = "<Superuser>"  # non tradurre
        else:
            cperms = ", ".join(caller.permissions.all())
            if caller.account:
                pperms = ", ".join(caller.account.permissions.all())
            else:
                pperms = T("<Nessun account>", "<No account>")

        string += T("\n|wIl tuo accesso|n:", "\n|wYour access|n:")
        string += T("\nPersonaggio |c{nome}|n: {permessi}", "\nCharacter |c{nome}|n: {permessi}").format(
            nome=caller.key, permessi=cperms)
        if evennia_utils.inherits_from(caller, DefaultObject) and caller.account:
            string += f"\nAccount |c{caller.account.key}|n: {pperms}"  # non tradurre
        caller.msg(string)


class CmdSay(DefaultCmdSay):
    """
    Parla ad alta voce nella stanza (con motore reattivo: gli NPC presenti
    possono reagire a parole specifiche - vedi Architettura Balthasar §06).

    Uso:
      say <messaggio>
    """

    help_en = """
    Speaks aloud in the room (with a reactive engine: the NPCs present
    can react to specific words - see Balthasar Architecture §06).

    Usage:
      say <message>
    """

    def func(self):
        caller = self.caller
        testo = self.args.strip() if self.args else ""
        if not testo:
            caller.msg(T("Dire cosa?", "Say what?"))
            return
        if (caller.db.stati or {}).get("muto"):
            # Fase K, sesta tornata: incantesimo Ammutolire.
            caller.msg(T("Non riesci a emettere alcun suono!", "You can't make a sound!"))
            return
        ctx = EventContext(
            tipo="icc", sottotipo="say",
            actor=caller, location=caller.location, text=testo,
        )
        EventDispatcher.emit_challenge(ctx)  # nessun trigger "say" blocca, per ora
        super().func()
        EventDispatcher.emit_reaction(ctx)
        from world.caso_harlow import parola_detta
        parola_detta(caller, testo)


class CmdConsider(Command):
    """
    Valuta la forza di un potenziale avversario prima di attaccarlo.

    Uso:
      consider <bersaglio>
    """

    help_en = """
    Sizes up a potential opponent before you attack.

    Usage:
      consider <target>
    """
    key = "consider"
    aliases = ["con"]
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: consider <bersaglio>", "Usage: consider <target>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        if bersaglio == caller:
            caller.msg(T("Guardarti allo specchio non ti dice molto sulle tue capacita' di combattimento.",
                         "Looking in the mirror tells you little about your fighting skills."))
            return
        caller.msg(valuta_forza_relativa(caller, bersaglio))


class CmdKill(Command):
    """
    Attacca un bersaglio, iniziando il combattimento.

    Uso:
      kill <bersaglio>
    """

    help_en = """
    Attacks a target, starting combat.

    Usage:
      kill <target>
    """
    key = "kill"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: kill <bersaglio>", "Usage: kill <target>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        if bersaglio == caller:
            caller.msg(T("Non puoi attaccare te stesso.", "You can't attack yourself."))
            return
        if not hasattr(bersaglio, "avvia_combattimento"):
            caller.msg(T("Non puoi attaccare questo.", "You can't attack that."))
            return
        if caller.db.combat_target == bersaglio:
            caller.msg(T("Stai gia' attaccando {nome}.", "You are already attacking {nome}.").format(
                nome=bersaglio.get_display_name(caller)))
            return

        from world.pk import uccidi_o_murder
        ok, messaggio = uccidi_o_murder(caller, bersaglio, comando_murder=False)
        if not ok:
            caller.msg(messaggio)
            return

        ctx = EventContext(
            tipo="attack", sottotipo="kill",
            actor=caller, victim=bersaglio, location=caller.location,
        )
        if not EventDispatcher.emit_challenge(ctx):
            return

        caller.msg(T("Attacchi {nome}!", "You attack {nome}!").format(nome=bersaglio.get_display_name(caller)))
        caller.location.msg_contents(
            T("{attore} attacca {bersaglio}!", "{attore} attacks {bersaglio}!"),
            mapping={"attore": caller, "bersaglio": bersaglio}, exclude=[caller]
        )
        caller.avvia_combattimento(bersaglio)


class CmdFlee(Command):
    """
    Fuggi dal combattimento per un'uscita a caso, o in una direzione data.

    Uso:
      flee
      flee <direzione>
    """

    help_en = """
    Flee from combat through a random exit, or in a given direction.

    Usage:
      flee
      flee <direction>
    """
    key = "flee"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not caller.in_combattimento:
            caller.msg(T("Non sei in combattimento.", "You are not fighting."))
            return
        tenta_fuga(caller, self.args.strip() or None)


# Valore di default confermato dalla fonte (helps/wimpy.txt): la soglia WIMPY
# viene impostata automaticamente al 20% degli HP massimi.
class CmdWimpy(Command):
    """
    imposta la soglia di HP sotto la quale fuggi da solo

    Uso:
      wimpy
      wimpy <percentuale>
      wimpy <percentuale> <direzione>
      wimpy off

    La soglia e' una percentuale dei tuoi HP: sotto di essa tenti di
    fuggire automaticamente dal combattimento. Da solo, imposta la soglia
    al 20% dei tuoi HP massimi.
    """

    help_en = """
    set the HP threshold below which you flee on your own

    Usage:
      wimpy
      wimpy <percentage>
      wimpy <percentage> <direction>
      wimpy off

    The threshold is a percentage of your HP: below it you try to flee
    from combat automatically. On its own, it sets the threshold to 20%
    of your maximum HP.
    """
    key = "wimpy"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    SOGLIA_DEFAULT = 20

    def func(self):
        caller = self.caller
        arg = self.args.strip()
        if not arg:
            caller.db.wimpy_soglia = self.SOGLIA_DEFAULT
            caller.msg(T("Wimpy impostato al {soglia}% (il default).", "Wimpy set to {soglia}% (the default).").format(
                soglia=self.SOGLIA_DEFAULT))
            return
        parti = arg.split(None, 1)
        if parti[0].lower() == "off":
            caller.db.wimpy_soglia = 0
            caller.db.wimpy_direzione = None
            caller.msg(T("Wimpy disattivato.", "Wimpy turned off."))
            return
        try:
            soglia = int(parti[0])
        except ValueError:
            caller.msg(T("Uso: wimpy <percentuale> [direzione] | wimpy off",
                         "Usage: wimpy <percentage> [direction] | wimpy off"))
            return
        soglia = max(0, min(99, soglia))
        caller.db.wimpy_soglia = soglia
        caller.db.wimpy_direzione = parti[1] if len(parti) > 1 else None
        caller.msg(T("Wimpy impostato al {soglia}%.", "Wimpy set to {soglia}%.").format(soglia=soglia))


def _lista_incantesimi_conosciuti(caller):
    skills = caller.db.skills or {}
    conosciuti = [sid for sid, dati in SPELLS.items() if dati["skill_richiesta"] in skills]
    if not conosciuti:
        caller.msg(T("Non conosci ancora nessun incantesimo.", "You don't know any spells yet."))
        return
    righe = [f"Mana: {caller.db.mana}/{caller.db.mana_max}", "", T("Incantesimi conosciuti:", "Known spells:")]  # non tradurre
    for sid in conosciuti:
        righe.append(T("  {nome} (costo mana: {costo})", "  {nome} (mana cost: {costo})").format(
            nome=SPELLS[sid]["nome"], costo=SPELLS[sid]["costo_mana"]))
    caller.msg(unisci("\n", righe))


def _esegui_cast(caller, args, rituale=False):
    """Logica condivisa da CAST e RITUAL (Fase K, ventitreesima tornata:
    helps/cast.txt - "For those characters that have the RITUAL MASTERY
    skill, the RITUAL command may be used in place of CAST")."""
    if not args.strip():
        _lista_incantesimi_conosciuti(caller)
        return

    nome, resto = _estrai_incantesimo_e_bersaglio(args)
    spell_id = _trova_incantesimo_per_nome(nome)
    if not spell_id:
        caller.msg(T("Incantesimo sconosciuto.", "Unknown spell."))
        return
    stati = caller.db.stati or {}
    # Audit del 15 dicembre 2026 (MAG-14): si lanciava da addormentati, da
    # paralizzati e dal corpo astrale (intoccabile). Gli stessi stati che
    # fermano il round di combattimento (world/combat.py) fermano il lancio.
    if stati.get("addormentato"):
        caller.msg(T("Stai dormendo: non puoi lanciare incantesimi.", "You are asleep: you cannot cast spells."))
        return
    if stati.get("paralizzato"):
        caller.msg(T("Sei paralizzato/a: non riesci a compiere i gesti dell'incantesimo.",
                     "You are paralyzed: you cannot make the gestures of the spell."))
        return
    if stati.get("astrale"):
        caller.msg(T("Nel corpo astrale non puoi lanciare incantesimi: torna nel tuo corpo con RETURN.",
                     "You cannot cast spells in your astral body: go back to your body with RETURN."))
        return
    if stati.get("muto") and not stati.get("vocalizzato"):
        # Fase K, sesta tornata: Ammutolire impedisce di lanciare
        # incantesimi con componente verbale, a meno di avere anche
        # l'effetto di Vocalizzo attivo (confermato dalla fonte).
        caller.msg(T("Sei muto/a e non riesci a pronunciare le parole dell'incantesimo!",
                     "You are mute and cannot speak the words of the spell!"))
        return

    spell = SPELLS[spell_id]
    bersaglio = None
    testo = None
    if spell.get("richiede_testo") and spell.get("bersaglio_richiesto"):
        # Un bersaglio E un testo: la prima parola e' il bersaglio, il resto
        # il testo (CAST VENTRILOQUATE <bersaglio> <messaggio>).
        # Difetto corretto nell'audit totale: prima si gestiva solo l'uno o
        # l'altro caso, quindi tutto cio' che seguiva il nome diventava
        # testo, il bersaglio restava vuoto, e lancia_incantesimo rifiutava
        # con "richiede un bersaglio" - Ventriloquio non si poteva lanciare
        # in alcun modo.
        parti = (resto or "").split(None, 1)
        if len(parti) < 2:
            caller.msg(T("Uso: cast '{nome}' <bersaglio> <testo>", "Usage: cast '{nome}' <target> <text>").format(
                nome=spell["nome"]))
            return
        bersaglio = caller.search(parti[0])
        if not bersaglio:
            return
        testo = parti[1]
    elif spell.get("richiede_testo"):
        testo = resto or None
    elif resto:
        # Fase K, sesta tornata: Varco Dimensionale/Evocazione/Teletrasporto
        # per loro stessa natura raggiungono un bersaglio altrove nel
        # mondo - la ricerca va estesa oltre la sola stanza del lanciatore.
        globale = spell_id in _INCANTESIMI_BERSAGLIO_GLOBALE
        bersaglio = caller.search(resto, global_search=globale)
        if not bersaglio:
            return
    elif spell.get("bersaglio_richiesto"):
        # Fase K, ventitreesima tornata: helps/spell_casting.txt - "During
        # combat, the code will usually select an appropriate target
        # character if you do not specify one" - vale per gli incantesimi
        # ostili (per quelli benefici/su se stessi, il default resta se
        # stessi, come gia' prima).
        if spell.get("ostile") and caller.db.combat_target:
            bersaglio = caller.db.combat_target
        elif spell.get("ostile"):
            # Audit del 15 dicembre 2026 (MAG-12): fuori dal combattimento un
            # incantesimo ostile senza bersaglio prendeva il lanciatore
            # («cast 'Morso di Lupo'» rendeva licantropi da soli).
            caller.msg(T("Indica un bersaglio: cast '{nome}' <bersaglio>",
                         "Name a target: cast '{nome}' <target>").format(nome=spell["nome"]))
            return
        else:
            bersaglio = caller

    ok, msg = lancia_incantesimo(caller, spell_id, bersaglio, testo, rituale=rituale)
    if msg:
        caller.msg(msg)


class CmdCast(Command):
    """
    lancia un incantesimo

    Uso:
      cast
      cast <incantesimo>
      cast <incantesimo> <bersaglio>
      cast 'nome incantesimo con piu parole' <bersaglio>

    Richiede di conoscere sia il Lancio degli Incantesimi sia la skill
    specifica dell'incantesimo (impara entrambe con LEARN o PRACTICE).
    """

    help_en = """
    cast a spell

    Usage:
      cast
      cast <spell>
      cast <spell> <target>
      cast 'spell name with several words' <target>

    Requires knowing both Spell Casting and the spell's own skill (learn
    both with LEARN or PRACTICE).
    """
    key = "cast"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        _esegui_cast(self.caller, self.args)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regola del
# gruppo confermata dalla fonte originale (helps/ritual_mastery.txt).
class CmdRitual(Command):
    """
    lancia un incantesimo in forma di rituale (richiede Maestria nei Rituali)

    Uso:
      ritual <incantesimo>
      ritual <incantesimo> <bersaglio>

    Come CAST, ma se sei in GROUP con altri possessori della skill
    Maestria nei Rituali presenti nella stanza, l'incantesimo risulta
    piu' potente.
    """

    help_en = """
    cast a spell as a ritual (requires Ritual Mastery)

    Usage:
      ritual <spell>
      ritual <spell> <target>

    Like CAST, but if you are in a GROUP with other holders of the
    Ritual Mastery skill present in the room, the spell is more
    powerful.
    """
    key = "ritual"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        _esegui_cast(self.caller, self.args, rituale=True)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): comando
# confermato dalla fonte originale (helps/spell_casting.txt).
class CmdSpell(Command):
    """
    mostra informazioni dettagliate su un incantesimo

    Uso:
      spell <incantesimo>

    Mostra i dettagli di un incantesimo specifico.
    """

    help_en = """
    show detailed information about a spell

    Usage:
      spell <spell>

    Shows the details of a specific spell.
    """
    key = "spell"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: spell <incantesimo>", "Usage: spell <spell>"))
            return
        nome, _ = _estrai_incantesimo_e_bersaglio(self.args)
        spell_id = _trova_incantesimo_per_nome(nome)
        if not spell_id:
            caller.msg(T("Incantesimo sconosciuto.", "Unknown spell."))
            return
        spell = SPELLS[spell_id]
        rating = caller.skill_rating(spell["skill_richiesta"])
        righe = [
            spell["nome"],
            T("Skill richiesta: {skill} (il tuo rating: {rating})", "Required skill: {skill} (your rating: {rating})").format(
                skill=nome_skill(spell["skill_richiesta"]), rating=rating),
            T("Costo mana base: {costo}", "Base mana cost: {costo}").format(costo=spell["costo_mana"]),
            T("Bersaglio richiesto: {risposta}", "Target required: {risposta}").format(
                risposta=T("si", "yes") if spell.get("bersaglio_richiesto") else T("no", "no")),
        ]
        if spell.get("descrizione"):
            righe.append(spell["descrizione"])
        caller.msg(unisci("\n", righe))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): comportamento
# confermato dalla fonte originale (helps/spell_casting.txt).
class CmdSpells(Command):
    """
    elenca gli incantesimi che conosci

    Uso:
      spells

    Mostra l'elenco degli incantesimi che conosci e il relativo costo in
    mana. Equivalente a CAST senza argomenti.
    """

    help_en = """
    list the spells you know

    Usage:
      spells

    Shows the list of spells you know and their mana cost. Same as CAST
    without arguments.
    """
    key = "spells"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        _lista_incantesimi_conosciuti(self.caller)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regola
# confermata dalla fonte originale (helps/magical_duel.txt); il duello si
# apre in world/magic.py:_effetto_magical_duel. Versione semplificata
# dichiarata: la fonte lascia intendere un vero sotto-sistema di
# combattimento alternativo, qui e' un bonus temporaneo a colpire/CA
# proporzionale al mana speso (1 ogni 5, minimo 1), che riusa i campi
# bonus_colpire/bonus_ca_temp gia' esistenti invece di costruire una
# seconda modalita' di combattimento da zero.
class CmdDuel(Command):
    """
    modifica il tuo assetto durante un Duello Magico

    Uso:
      duel off <mana>
      duel def <mana>

    Durante un Duello Magico i contendenti possono spendere mana per
    rafforzare i propri attacchi (OFF) o le proprie difese (DEF) invece
    di usare tecniche di combattimento normali. Il mana speso da' per 5
    minuti un bonus a colpire (OFF) o alla classe armatura (DEF),
    proporzionale al mana speso. Disponibile solo mentre sei in un duello
    magico attivo.
    """

    help_en = """
    change your stance during a Magical Duel

    Usage:
      duel off <mana>
      duel def <mana>

    During a Magical Duel the contenders can spend mana to strengthen
    their attacks (OFF) or their defenses (DEF) instead of using normal
    combat techniques. The mana spent gives, for 5 minutes, a bonus to
    hit (OFF) or to armor class (DEF), proportional to the mana spent.
    Available only while you are in an active magical duel.
    """

    key = "duel"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        stati = caller.db.stati or {}
        if not stati.get("duello_magico"):
            caller.msg(T("Non sei impegnato/a in un Duello Magico.", "You are not engaged in a Magical Duel."))
            return
        parti = self.args.split()
        # Audit del 15 dicembre 2026 (CMB-17): isdigit() accetta "²", che
        # int() rifiuta con un traceback. world/numeri.py accetta solo 0-9.
        from world.numeri import intero
        costo = intero(parti[1], massimo=10 ** 6) if len(parti) == 2 else None
        if len(parti) != 2 or parti[0].lower() not in ("off", "def") or costo is None:
            caller.msg(T("Uso: duel off <mana>  oppure  duel def <mana>", "Usage: duel off <mana>  or  duel def <mana>"))
            return
        modalita = parti[0].lower()
        if costo <= 0 or costo > (caller.db.mana or 0):
            caller.msg(T("Non hai cosi' tanto mana.", "You don't have that much mana."))
            return
        caller.db.mana -= costo
        bonus = max(1, costo // 5)
        from world.effetti import applica_buff_temporaneo
        if modalita == "off":
            applica_buff_temporaneo(caller, "bonus_colpire", bonus, 300, None)
            caller.msg(T("Concentri {costo} mana nell'attacco: +{bonus} a colpire per 5 minuti.",
                         "You focus {costo} mana into your attack: +{bonus} to hit for 5 minutes.").format(
                costo=costo, bonus=bonus))
        else:
            applica_buff_temporaneo(caller, "bonus_ca_temp", bonus, 300, None)
            caller.msg(T("Concentri {costo} mana nella difesa: +{bonus} alla classe armatura per 5 minuti.",
                         "You focus {costo} mana into your defense: +{bonus} to armor class for 5 minutes.").format(
                costo=costo, bonus=bonus))


######################################################################
# Fase B della localizzazione: sovrascritture dei comandi di default di
# Evennia, che (a differenza del "motore" - login, EvMenu, editor, lock -
# gia' tradotto in world/... e nel catalogo gettext) non passano affatto
# da un sistema di traduzione: sono testo fisso in inglese nel codice.
# Qui replichiamo fedelmente la logica originale (vedi
# evennia/commands/default/general.py e account.py) con stringhe italiane.
#
# HELP (evennia/commands/default/help.py) resta volutamente fuori da
# questa fase: e' un sistema di ~1100 righe che pesca anche dai docstring
# di ogni comando (a loro volta tutti in inglese). Fase C ha poi tradotto
# la sua INTERFACCIA (titoli, indice, messaggi di sistema - vedi
# commands/cthulhu_help.py): il CONTENUTO di ogni singolo help (i
# docstring dei comandi non ancora localizzati) resta invece in inglese,
# lacuna dichiarata li' esplicitamente, non qui.
######################################################################

class CmdHome(Command):
    """
    vai alla tua casa

    Uso:
      home
    """

    help_en = """
    go to your home

    Usage:
      home
    """
    key = "home"
    locks = "cmd:perm(home) or perm(Builder)"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        home = caller.home
        if not home:
            caller.msg(T("Non hai una casa!", "You have no home!"))
        elif home == caller.location:
            caller.msg(T("Sei gia' a casa!", "You are already home!"))
        else:
            caller.msg(T("Casa, dolce casa...", "There's no place like home..."))
            caller.move_to(home, move_type="teleport")


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): EXAMINE come
# sinonimo di LOOK e' confermato dalla fonte originale (helps/look.txt,
# helps/examine.txt); gli oggetti di scena sono in world/scenografia.py.
class CmdLook(Command):
    """
    guarda la tua posizione o un oggetto

    Uso:
      look
      look <oggetto>
      examine <oggetto>

    EXAMINE e' sinonimo di LOOK. Se <oggetto> non e' un oggetto,
    personaggio o uscita reale, la stanza viene controllata per un
    "oggetto di scena" (dettaglio d'arredo esaminabile ma non
    raccoglibile) prima di arrendersi.
    """

    help_en = """
    look at your location or at an object

    Usage:
      look
      look <object>
      examine <object>

    EXAMINE is the same as LOOK. If <object> is not a real object,
    character or exit, the room is checked for a "scenery object" (a
    piece of the setting you can examine but not pick up) before giving
    up.
    """
    key = "look"
    aliases = ["l", "ls", "examine", "exa"]
    locks = "cmd:all()"
    arg_regex = r"\s|$"

    def func(self):
        caller = self.caller
        if not self.args:
            target = caller.location
            if not target:
                caller.msg(T("Non hai una posizione da osservare!", "You have no location to look at!"))
                return
        else:
            # Audit del 15 dicembre 2026 (CMB-27): con lo spazio iniziale
            # (Command, non MuxCommand) "me", "self" e "here" non valevano.
            target = caller.search(self.args.strip(), quiet=True)
            if isinstance(target, list):
                if len(target) > 1:
                    caller.msg(T("Ci sono piu' cose con quel nome. Sii piu' specifico.",
                                 "There is more than one thing by that name. Be more specific."))
                    return
                target = target[0] if target else None
            if not target:
                from world import allucinazioni, indagini
                if allucinazioni.guardata(caller, self.args):
                    return
                if indagini.dettaglio_guardato(caller, self.args):
                    return
                from world.caso_harlow import dettaglio_guardato, puo_vedere_dettagli
                from world.scenografia import trova_ed
                testo = trova_ed(caller.location, self.args)
                if testo:
                    if not puo_vedere_dettagli(caller):
                        caller.msg(T("E' troppo buio per vedere qualcosa.", "It is too dark to see anything."))
                        return
                    caller.msg(testo)
                    dettaglio_guardato(caller, self.args)
                    return
                caller.msg(T("Non riesci a trovare '{cosa}'.", "You can't find '{cosa}'.").format(
                    cosa=self.args.strip()))
                return
        desc = caller.at_look(target)
        self.msg(text=(desc, {"type": "look"}), options=None)


class CmdInventory(Command):
    """
    mostra il tuo inventario

    Uso:
      inventory
      inv
    """

    help_en = """
    shows your inventory

    Usage:
      inventory
      inv
    """
    key = "inventory"
    aliases = ["inv", "i"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        # gli oggetti indossati/impugnati si vedono con EQUIPMENT, non qui
        items = [o for o in self.caller.contents if not o.db.indossato]
        if not items:
            string = T("Non hai nulla con te.", "You are not carrying anything.")
        else:
            from evennia.utils.ansi import raw as raw_ansi
            table = self.styled_table(border="header")
            for key, desc, _n in evennia_utils.group_objects_by_key_and_desc(
                items, caller=self.caller
            ):
                table.add_row(
                    f"|C{key}|n",
                    "{}|n".format(evennia_utils.crop(raw_ansi(desc or ""), width=50) or ""),
                )
            string = T("|wStai portando con te:|n\n{tabella}", "|wYou are carrying:|n\n{tabella}").format(
                tabella=str(table))
        self.msg(text=(string, {"type": "inventory"}))


def _nome_numerato(obj, quanti):
    """Il nome di uno o piu' oggetti uguali per un messaggio alla stanza:
    l'oggetto stesso (il mapping di msg_contents lo mostra a ciascuno con
    get_display_name), o "nome (xN)" come get_numbered_name (LIN-11c:
    prima "2 the corpse of ...", e diverso dal messaggio di chi raccoglie)."""
    if quanti <= 1:
        return obj
    return N(obj) + f" (x{quanti})"


class NumberedTargetCommand(MuxCommand):
    """Estrae un eventuale numero iniziale (es. '2 pugnale') - vedi CmdGet/Drop/Give."""

    def parse(self):
        super().parse()
        self.number = 0
        if getattr(self, "lhs", None):
            count, *args = self.lhs.split(maxsplit=1)
            if args and count.isdecimal():
                self.number = int(count)
                self.lhs = args[0]
        if self.args:
            count, *args = self.args.split(maxsplit=1)
            if args and count.isdecimal():
                self.args = args[0]
                if not self.number:
                    self.number = int(count)


class CmdGet(NumberedTargetCommand):
    """
    raccogli un oggetto

    Uso:
      get <oggetto>
      get <oggetto> <contenitore>

    La seconda forma serve a prendere qualcosa da dentro un contenitore
    (es. un cadavere): "get spada cadavere" prende la spada dal cadavere
    presente nella stanza. "get all cadavere" prende tutto il contenuto.
    """

    help_en = """
    pick up an object

    Usage:
      get <object>
      get <object> <container>

    The second form takes something from inside a container (such as a
    corpse): "get sword corpse" takes the sword from the corpse lying
    in the room. "get all corpse" takes everything it holds.
    """
    key = "get"
    aliases = ["grab"]
    locks = "cmd:all()"
    arg_regex = r"\s|$"

    def func(self):
        caller = self.caller
        if not self.args:
            self.msg(T("Prendere cosa?", "Get what?"))
            return

        oggetto_spec = self.args
        contenitore = None
        parti = self.args.rsplit(None, 1)
        if len(parti) == 2:
            possibile_oggetto, possibile_contenitore = parti
            trovati = caller.search(possibile_contenitore, location=caller.location, quiet=True) or []
            trovati = [o for o in (trovati if isinstance(trovati, list) else [trovati]) if o is not caller]
            # con piu' corrispondenze ("get spada guardia" con una guardia
            # morta e una viva) vale il contenitore
            trovato = next((o for o in trovati if e_contenitore(o)), trovati[0] if trovati else None)
            if trovato and trovato is not caller and e_contenitore(trovato):
                contenitore = trovato
                oggetto_spec = possibile_oggetto
            elif trovato and trovato is not caller and hasattr(trovato, "subisci_danno"):
                # Audit del 15 dicembre 2026 (CMB-1, ECO-2): ogni oggetto di
                # Evennia ha .contents, quindi anche un personaggio era un
                # "contenitore": "get all Bruno" svuotava inventario ed
                # equipaggiamento di un altro giocatore.
                caller.msg(T("Non puoi frugare addosso a {nome}.", "You can't search {nome}.").format(
                    nome=trovato.get_display_name(caller)))
                return

        if contenitore:
            self._get_da_contenitore(caller, oggetto_spec, contenitore)
            return

        objs = caller.search(self.args, location=caller.location, stacked=self.number)
        if not objs:
            return
        objs = objs if isinstance(objs, list) else [objs]

        if len(objs) == 1 and caller == objs[0]:
            self.msg(T("Non puoi prendere te stesso.", "You can't get yourself."))
            return

        for obj in objs:
            if not obj.access(caller, "get"):
                if obj.db.get_err_msg:
                    self.msg(obj.db.get_err_msg)
                else:
                    self.msg(T("Non puoi raccoglierlo.", "You can't pick that up."))
                return
            if not obj.at_pre_get(caller):
                return

        moved = []
        for obj in objs:
            if obj.move_to(caller, quiet=True, move_type="get"):
                moved.append(obj)
                obj.at_get(caller)

        if not moved:
            self.msg(T("Non puo' essere raccolto.", "It can't be picked up."))
        else:
            obj_name = moved[0].get_numbered_name(len(moved), caller, return_string=True)
            caller.msg(T("Raccogli {oggetto}.", "You pick up {oggetto}.").format(oggetto=obj_name))
            caller.location.msg_contents(
                T("{attore} raccoglie {oggetto}.", "{attore} picks up {oggetto}."),
                mapping={"attore": caller, "oggetto": _nome_numerato(moved[0], len(moved))},
                exclude=[caller]
            )

    def _get_da_contenitore(self, caller, oggetto_spec, contenitore):
        proprietario = contenitore.db.proprietario
        if proprietario and proprietario.pk and caller is not proprietario:
            if proprietario.db.noloot:
                # NOLOOT (helps/autokill.txt): nega l'accesso anche al
                # proprio gruppo, non solo agli estranei.
                caller.msg(T("{proprietario} ha attivato NOLOOT: nessuno puo' frugare in {contenitore}.",
                             "{proprietario} has turned on NOLOOT: nobody may search {contenitore}.").format(
                    proprietario=proprietario.get_display_name(caller),
                    contenitore=contenitore.get_display_name(caller)))
                return
            from world.gruppo import membri_gruppo
            if caller not in membri_gruppo(proprietario):
                caller.msg(T("Solo {proprietario} o il suo gruppo puo' frugare in {contenitore}.",
                             "Only {proprietario} or their group may search {contenitore}.").format(
                    proprietario=proprietario.get_display_name(caller),
                    contenitore=contenitore.get_display_name(caller)))
                return
        if oggetto_spec.strip().lower() in ("all", "tutto"):
            objs = list(contenitore.contents)
            if not objs:
                caller.msg(T("{contenitore} e' vuoto/a.", "{contenitore} is empty.").format(
                    contenitore=contenitore.get_display_name(caller)))
                return
        else:
            objs = caller.search(oggetto_spec, location=contenitore, quiet=True)
            if not objs:
                caller.msg(T("Non trovi '{cosa}' dentro {contenitore}.", "You find no '{cosa}' in {contenitore}.").format(
                    cosa=oggetto_spec, contenitore=contenitore.get_display_name(caller)))
                return
            objs = objs if isinstance(objs, list) else [objs]

        moved = []
        for obj in objs:
            if not obj.access(caller, "get"):
                continue
            if not obj.at_pre_get(caller):
                continue
            if obj.move_to(caller, quiet=True, move_type="get"):
                moved.append(obj)
                obj.at_get(caller)

        if not moved:
            caller.msg(T("Non riesci a prendere nulla da {contenitore}.", "You can't get anything from {contenitore}.").format(
                contenitore=contenitore.get_display_name(caller)))
        else:
            nomi = ", ".join(o.get_display_name(caller) for o in moved)
            caller.msg(T("Prendi {nomi} da {contenitore}.", "You get {nomi} from {contenitore}.").format(
                nomi=nomi, contenitore=contenitore.get_display_name(caller)))
            caller.location.msg_contents(
                T("{attore} fruga in {contenitore}.", "{attore} searches {contenitore}."),
                mapping={"attore": caller, "contenitore": contenitore}, exclude=[caller]
            )


def e_contenitore(obj):
    """Vero solo per cio' da cui si puo' prendere con GET <oggetto> <contenitore>:
    un cadavere, o un oggetto marcato apposta con db.contenitore. Mai un
    essere vivente, una stanza o un'uscita (audit del 15 dicembre 2026,
    CMB-1, ECO-2)."""
    if obj is None or hasattr(obj, "subisci_danno"):
        return False
    if getattr(obj, "destination", None) is not None or getattr(obj, "location", 0) is None:
        return False
    if obj.is_typeclass("typeclasses.objects.Corpse", exact=False):
        return True
    return bool(obj.db.contenitore)


class CmdDrop(NumberedTargetCommand):
    """
    lascia a terra un oggetto

    Uso:
      drop <oggetto>
    """

    help_en = """
    drop an object

    Usage:
      drop <object>
    """
    key = "drop"
    locks = "cmd:all()"
    arg_regex = r"\s|$"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Lasciare cosa?", "Drop what?"))
            return
        objs = caller.search(
            self.args,
            location=caller,
            nofound_string=T("Non hai con te '{cosa}'.", "You aren't carrying '{cosa}'.").format(cosa=self.args),
            multimatch_string=T("Hai con te più di un oggetto simile a '{cosa}':",
                                "You carry more than one item like '{cosa}':").format(cosa=self.args),
            stacked=self.number,
        )
        if not objs:
            return
        objs = objs if isinstance(objs, list) else [objs]

        for obj in objs:
            if not obj.at_pre_drop(caller):
                return

        moved = []
        for obj in objs:
            if obj.move_to(caller.location, quiet=True, move_type="drop"):
                moved.append(obj)
                obj.at_drop(caller)

        if not moved:
            self.msg(T("Non puo' essere lasciato a terra.", "It can't be dropped."))
        else:
            obj_name = moved[0].get_numbered_name(len(moved), caller, return_string=True)
            caller.msg(T("Lasci a terra {oggetto}.", "You drop {oggetto}.").format(oggetto=obj_name))
            caller.location.msg_contents(
                T("{attore} lascia a terra {oggetto}.", "{attore} drops {oggetto}."),
                mapping={"attore": caller, "oggetto": _nome_numerato(moved[0], len(moved))},
                exclude=[caller]
            )


class CmdGive(NumberedTargetCommand):
    """
    dai un oggetto a qualcuno

    Uso:
      give <oggetto> = <bersaglio>
      give <oggetto> a <bersaglio>
    """

    help_en = """
    give an object to someone

    Usage:
      give <object> = <target>
      give <object> to <target>
    """
    key = "give"
    rhs_split = ("=", " a ", " to ")
    locks = "cmd:all()"
    arg_regex = r"\s|$"

    def func(self):
        caller = self.caller
        if not self.args or not self.rhs:
            caller.msg(T("Uso: give <oggetto> = <bersaglio>", "Usage: give <object> = <target>"))
            return
        to_give = caller.search(
            self.lhs,
            location=caller,
            nofound_string=T("Non hai con te '{cosa}'.", "You aren't carrying '{cosa}'.").format(cosa=self.lhs),
            multimatch_string=T("Hai con te più di un oggetto simile a '{cosa}':",
                                "You carry more than one item like '{cosa}':").format(cosa=self.lhs),
            stacked=self.number,
        )
        if not to_give:
            return
        target = caller.search(self.rhs)
        if not target:
            return
        if not hasattr(target, "subisci_danno"):
            # Audit del 15 dicembre 2026 (CMB-1): "give <oggetto> = <uscita>"
            # depositava l'oggetto dentro l'uscita, o dentro un altro oggetto.
            caller.msg(T("Puoi dare qualcosa solo a qualcuno.", "You can only give something to someone."))
            return
        to_give = to_give if isinstance(to_give, list) else [to_give]

        singular, plural = to_give[0].get_numbered_name(len(to_give), caller)
        if target == caller:
            caller.msg(T("Tieni {oggetto} per te.", "You keep {oggetto} to yourself.").format(
                oggetto=plural if len(to_give) > 1 else singular))
            return

        for obj in to_give:
            if not obj.at_pre_give(caller, target):
                return

        moved = []
        for obj in to_give:
            if obj.move_to(target, quiet=True, move_type="give"):
                moved.append(obj)
                obj.at_give(caller, target)

        if not moved:
            caller.msg(T("Non hai potuto darlo a {bersaglio}.", "You couldn't give it to {bersaglio}.").format(
                bersaglio=target.get_display_name(caller)))
        else:
            obj_name = to_give[0].get_numbered_name(len(moved), caller, return_string=True)
            caller.msg(T("Dai {oggetto} a {bersaglio}.", "You give {oggetto} to {bersaglio}.").format(
                oggetto=obj_name, bersaglio=target.get_display_name(caller)))
            target.msg(T("{nome} ti da' {oggetto}.", "{nome} gives you {oggetto}.").format(
                nome=caller.get_display_name(target),
                oggetto=to_give[0].get_numbered_name(len(moved), target, return_string=True)))


class CmdSetDesc(Command):
    """
    descrivi te stesso

    Uso:
      setdesc <descrizione>
    """

    help_en = """
    describe yourself

    Usage:
      setdesc <description>
    """
    key = "setdesc"
    locks = "cmd:all()"
    arg_regex = r"\s|$"

    def func(self):
        if not self.args:
            self.msg(T("Devi fornire una descrizione.", "You must provide a description."))
            return
        self.caller.db.desc = self.args.strip()
        self.msg(T("Descrizione impostata.", "Description set."))


class CmdWhisper(MuxCommand):
    """
    sussurra qualcosa a qualcuno

    Uso:
      whisper <personaggio> = <messaggio>
      whisper <pers1>, <pers2> = <messaggio>
    """

    help_en = """
    whisper something to someone

    Usage:
      whisper <character> = <message>
      whisper <char1>, <char2> = <message>
    """
    key = "whisper"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.lhs or not self.rhs:
            caller.msg(T("Uso: whisper <personaggio> = <messaggio>", "Usage: whisper <character> = <message>"))
            return
        receivers = [r.strip() for r in self.lhs.split(",")]
        receivers = [caller.search(r) for r in set(receivers)]
        receivers = [r for r in receivers if r]
        speech = self.rhs
        if not speech or not receivers:
            return
        speech = caller.at_pre_say(speech, whisper=True, receivers=receivers)
        msg_self = None if caller in receivers else True
        caller.at_say(speech, msg_self=msg_self, receivers=receivers, whisper=True)


class CmdPose(Command):
    """
    atteggiati in una posa

    Uso:
      pose <testo>
      pose's <testo>
    """

    help_en = """
    strike a pose

    Usage:
      pose <text>
      pose's <text>
    """
    key = "pose"
    aliases = [":", "emote"]
    locks = "cmd:all()"
    arg_regex = None

    def parse(self):
        args = self.args
        if args and not args[0] in ["'", ",", ":"]:
            args = " %s" % args.strip()
        self.args = args

    def func(self):
        if not self.args:
            self.msg(T("Cosa vuoi fare?", "What do you want to do?"))
        else:
            # Il testo del giocatore non e' mai un formato: graffe raddoppiate,
            # cosi' arriva com'e' scritto (audit del 15 dicembre 2026, ACC-3).
            testo = self.args.replace("{", "{{").replace("}", "}}")
            msg = f"{self.caller.name}{testo}"
            self.caller.location.msg_contents(text=(msg, {"type": "pose"}), from_obj=self.caller)


class CmdWho(Command):
    """
    mostra chi e' online

    Uso:
      who
    """

    help_en = """
    shows who is online

    Usage:
      who
    """
    key = "who"
    aliases = ["doing"]
    locks = "cmd:all()"
    account_caller = True

    def func(self):
        account = self.account
        session_list = sorted(
            evennia.SESSION_HANDLER.get_sessions(), key=lambda o: o.account.key
        )

        if self.cmdstring == "doing":
            show_session_data = False
        else:
            show_session_data = account.check_permstring(
                "Developer"
            ) or account.check_permstring("Admins")

        naccounts = evennia.SESSION_HANDLER.account_count()
        if show_session_data:
            table = self.styled_table(
                T("|wNome Account", "|wAccount name"), T("|wConnesso da", "|wOn for"),
                T("|wInattivo da", "|wIdle"), T("|wPersonaggio", "|wCharacter"),
                T("|wStanza", "|wRoom"), T("|wComandi", "|wCmds"), T("|wProtocollo", "|wProtocol"), "|wHost",  # non tradurre
            )
            for session in session_list:
                if not session.logged_in:
                    continue
                delta_cmd = time.time() - session.cmd_last_visible
                delta_conn = time.time() - session.conn_time
                session_account = session.get_account()
                puppet = session.get_puppet()
                location = N(puppet.location) if puppet and puppet.location else T("Nessuna", "None")
                table.add_row(
                    evennia_utils.crop(session_account.get_display_name(account), width=25),
                    evennia_utils.time_format(delta_conn, 0),
                    evennia_utils.time_format(delta_cmd, 1),
                    evennia_utils.crop(
                        puppet.get_display_name(account) if puppet else T("Nessuno", "None"), width=25
                    ),
                    evennia_utils.crop(location, width=25),
                    session.cmd_total,
                    session.protocol_key,
                    isinstance(session.address, tuple) and session.address[0] or session.address,
                )
        else:
            table = self.styled_table(T("|wNome Account", "|wAccount name"), T("|wConnesso da", "|wOn for"),
                                      T("|wInattivo da", "|wIdle"))
            for session in session_list:
                if not session.logged_in:
                    continue
                delta_cmd = time.time() - session.cmd_last_visible
                delta_conn = time.time() - session.conn_time
                session_account = session.get_account()
                table.add_row(
                    evennia_utils.crop(session_account.get_display_name(account), width=25),
                    evennia_utils.time_format(delta_conn, 0),
                    evennia_utils.time_format(delta_cmd, 1),
                )
        if naccounts == 1:
            riepilogo = T("Un account unico connesso.", "One unique account logged in.")
        else:
            riepilogo = T("{n} account unici connessi.", "{n} unique accounts logged in.").format(n=naccounts)
        self.msg(T("|wAccount:|n\n{tabella}\n{riepilogo}", "|wAccounts:|n\n{tabella}\n{riepilogo}").format(
            tabella=str(table), riepilogo=riepilogo))


class CmdQuit(MuxCommand):
    """
    esci dal gioco

    Uso:
      quit

    Switch:
      all - disconnette tutte le sessioni connesse

    Non si puo' uscire nel mezzo di un combattimento: prima FLEE. Se
    in combattimento cade la linea, il personaggio resta per 30 secondi
    e continua a battersi: ricollegati e riprendilo con IC.
    """

    help_en = """
    quit the game

    Usage:
      quit

    Switch:
      all - disconnects all connected sessions

    You can't quit in the middle of a fight: FLEE first. If your
    connection drops during a fight, your character stays for 30 seconds
    and keeps fighting: reconnect and take it back with IC.
    """
    key = "quit"
    switch_options = ("all",)
    locks = "cmd:all()"
    account_caller = True

    def func(self):
        account = self.account
        # Audit del 15 dicembre 2026 (CMB-9): QUIT era una fuga gratuita dal
        # combattimento (niente FLEE, niente costi, si rientrava dov'eri).
        # Chi combatte deve prima uscirne; la caduta della linea non passa
        # di qui (il combattimento si chiude da solo, vedi world/combat.py).
        sessioni = account.sessions.all() if "all" in self.switches else [self.session]
        for sessione in sessioni:
            puppet = getattr(sessione, "puppet", None)
            # revisione della tornata 7: anche chi e' attaccato e non ha ancora
            # un bersaglio suo (la condizione del tempo di grazia)
            from commands.cthulhu_account import in_combattimento
            if puppet is not None and in_combattimento(puppet):
                account.msg(T("Non puoi uscire nel mezzo di un combattimento! Prova prima a fuggire (FLEE).",
                              "You can't quit in the middle of a fight! Try to FLEE first."),
                            session=self.session)
                return
        if "all" in self.switches:
            account.msg(
                T("|RUscita|n da tutte le sessioni. Alla prossima!", "|RQuitting|n all sessions. Until next time!"),
                session=self.session
            )
            reason = "quit/all"
            for session in account.sessions.all():
                account.disconnect_session_from_account(session, reason)
        else:
            nsess = len(account.sessions.all())
            reason = "quit"
            if nsess == 2:
                account.msg(
                    T("|RUscita.|n Un'altra sessione e' ancora connessa.", "|RQuitting.|n One other session is still connected."),
                    session=self.session
                )
            elif nsess > 2:
                account.msg(
                    T("|RUscita.|n Altre {n} sessioni sono ancora connesse.",
                      "|RQuitting.|n {n} other sessions are still connected.").format(n=nsess - 1),
                    session=self.session,
                )
            else:
                account.msg(T("|RUscita.|n Alla prossima!", "|RQuitting.|n Until next time!"), session=self.session)
            account.disconnect_session_from_account(self.session, reason)


class CmdAbout(Command):
    """
    mostra informazioni sul motore di gioco (Evennia)

    Uso:
      about

    Sostituisce l'@about di default di Evennia (in inglese) con una
    versione in italiano: e' l'unico comando di sistema di default
    lasciato accessibile a tutti i giocatori, quindi va tradotto.
    """

    help_en = """
    shows information about the game engine (Evennia)

    Usage:
      about

    Replaces Evennia's default @about with this game's own version: it
    is the only default system command left available to all players.
    """

    key = "@about"
    aliases = ["@version"]
    locks = "cmd:all()"
    help_category = "Sistema"

    def func(self):
        import os
        import sys

        import django
        import twisted

        stringa = T("""
         |cEvennia|n - motore di sviluppo MU* (in inglese: MU* development system)

         |wVersione Evennia|n: {version}
         |wSistema operativo|n: {os}
         |wPython|n: {python}
         |wTwisted|n: {twisted}
         |wDjango|n: {django}

         |wSito ufficiale|n https://evennia.com
         |wCodice sorgente|n https://github.com/evennia/evennia
         |wLicenza|n https://opensource.org/licenses/BSD-3-Clause

         Questo gioco (|gCthulhuMUD ITA Redux|n) e' un porting in italiano,
         costruito su Evennia, del MUD lovecraftiano CthulhuMUD.
        """, """
         |cEvennia|n - MU* development system

         |wEvennia version|n: {version}
         |wOperating system|n: {os}
         |wPython|n: {python}
         |wTwisted|n: {twisted}
         |wDjango|n: {django}

         |wOfficial site|n https://evennia.com
         |wSource code|n https://github.com/evennia/evennia
         |wLicense|n https://opensource.org/licenses/BSD-3-Clause

         This game (|gCthulhuMUD ITA Redux|n) is an Italian port, built
         on Evennia, of the Lovecraftian MUD CthulhuMUD, now playable in
         English too.
        """).format(
            version=evennia_utils.get_evennia_version(),
            os=os.name,
            python=sys.version.split()[0],
            twisted=twisted.version.short(),
            django=django.get_version(),
        )
        self.caller.msg(stringa)
