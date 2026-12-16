"""
Prontuario dei comandi in italiano (fase 1 della traduzione
dell'interfaccia; vedi world/comandi_italiano.py per i nomi).

Non duplica nulla: il nome italiano viene dalla tabella degli alias, la
descrizione dalla prima riga della docstring del comando (gia' in
italiano in tutto il gioco) e la categoria da help_category. Se domani
si aggiunge un comando, compare qui da solo; se se ne cambia la
descrizione, cambia anche qui. Una sola fonte di verita'.

Complementa HELP, non lo sostituisce: HELP risponde su un comando alla
volta e mostra l'aiuto completo, il prontuario da' la mappa d'insieme -
che e' esattamente cio' che manca a chi si affaccia per la prima volta a
un gioco con quasi duecento comandi (piu' i social).
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.colori import ORRORE_MAGIA, AMBIENTE, RESET
from world.comandi_italiano import ALIAS_ITALIANI
from world.lingua import T, aiuto_di, lingua_di


def titolo(testo):
    """Intestazione di sezione, nella famiglia cromatica del Mythos
    gia' usata altrove (world/colori.py)."""
    linea = '-' * max(0, 68 - len(testo) - 3)
    return f'{ORRORE_MAGIA}--- {testo} {linea}{RESET}'


def evidenzia(testo):
    """Nome di comando: bianco acceso, per staccarlo dalla descrizione."""
    return f'|w{testo}|n'


# Nomi leggibili delle categorie di aiuto, e ordine in cui presentarle:
# prima cio' che serve a chi gioca, poi cio' che serve a chi amministra.
# Le etichette sono bilingui (world/lingua.py): chi gioca in inglese le
# vede, e le scrive, in inglese.
CATEGORIE = [
    ("general", T("Generale", "General")),
    ("cthulhumud", T("Avventura", "Adventure")),
    ("comunicazioni", T("Comunicazione", "Communication")),
    ("staff", T("Staff", "Staff")),
    ("amministrazione", T("Amministrazione", "Administration")),
    ("costruzione", T("Costruzione", "Building")),
    ("building", T("Costruzione (Evennia)", "Building (Evennia)")),
    ("sistema", T("Sistema", "System")),
    ("altro", T("Altro", "Other")),
]

# Audit del 15 dicembre 2026 (DOC-2): le categorie di Evennia (general,
# comms, system, admin) e quelle italiane del gioco (generale,
# comunicazioni, sistema, amministrazione) indicano la stessa cosa: si
# raggruppano sotto una chiave sola. Prima "generale" e "sistema" non
# comparivano in COMANDI TUTTO, pur essendo contate nel titolo.
SINONIMI_CATEGORIE = {
    "generale": "general",
    "comms": "comunicazioni",
    "communication": "comunicazioni",
    "admin": "amministrazione",
    "system": "sistema",
}


def categoria_di(cmd):
    """La chiave di CATEGORIE sotto cui elencare il comando ("altro" se la
    sua categoria d'aiuto non e' fra quelle note: cosi' nessun comando
    contato resta fuori dall'elenco)."""
    grezza = (cmd.help_category or "general").lower()
    chiave = SINONIMI_CATEGORIE.get(grezza, grezza)
    if chiave not in {c for c, _ in CATEGORIE}:
        chiave = "altro"
    return chiave


def _descrizione(cmd, lingua="it"):
    """Prima riga non vuota dell'aiuto del comando nella lingua data:
    la docstring, o per l'inglese help_en se c'e'."""
    for riga in (aiuto_di(cmd, lingua) or "").splitlines():
        riga = riga.strip()
        if riga:
            return riga
    return ""


def _nome_italiano(cmd):
    """Il nome italiano del comando, se ce n'e' uno.

    Prima cerca nella tabella degli alias; se il comando non c'e',
    puo' essere uno di quelli gia' italiani di loro (il nome principale
    o un alias aggiunto a mano prima di questa tabella).

    Audit del 15 dicembre 2026 (DOC-3, LIN-13): ALLOGGIA e COMANDI avevano
    la chiave italiana e il primo alias inglese, e uscivano a rovescio
    ("lodge (alloggia)"). Ora hanno la chiave inglese e l'italiano come
    primo alias; un comando con la sola chiave italiana
    (COSTRUISCIMONDO) restituisce la chiave."""
    dalla_tabella = ALIAS_ITALIANI.get(cmd.key)
    if dalla_tabella:
        return dalla_tabella[0]
    from world.comandi_italiano import GIA_ITALIANI
    if cmd.key in GIA_ITALIANI:
        # il primo alias e' italiano (es. BUY -> COMPRA, LODGE ->
        # ALLOGGIA), oppure non ci sono alias e il nome principale e'
        # gia' italiano (COSTRUISCIMONDO)
        # Evennia non conserva l'ordine degli alias (li deduplica con un
        # insieme): fra quelli italiani si sceglie il piu' corto, cosi'
        # l'esito non cambia da un riavvio all'altro (ALLOGGIA e non
        # AFFITTACAMERA, COMANDI e non PRONTUARIO).
        candidati = sorted((a for a in (cmd.aliases or [])
                            if a not in ("?", ".", "+", "-", "&", ":", '"', "'") and len(a) > 2),
                           key=lambda a: (len(a), a))
        return candidati[0] if candidati else cmd.key
    return ""


def _comandi_visibili(caller):
    """I comandi che questo personaggio puo' davvero usare, esclusi i
    social (sono 204 e hanno un elenco a parte) e i comandi @ di Evennia.

    Audit del 15 dicembre 2026 (DOC-2): prima si guardava solo il cmdset
    del personaggio, e mancavano i comandi dell'account (LANGUAGE, WHO,
    QUIT, PAGE/TELL, OOC, IC, PASSWORD...), cioe' proprio quelli che il
    Codex indica fra i primi da imparare. Ora si uniscono anche quelli,
    con il permesso controllato sull'account (e' lui a eseguirli); a parita'
    di chiave vince il comando del personaggio, come in gioco."""
    from world.socials import SOCIALS

    social = set(SOCIALS)
    visti = {}
    sorgenti = []
    account = getattr(caller, "account", None)
    if account and account is not caller and getattr(account, "cmdset", None):
        sorgenti.append((account, account.cmdset.all()))
    sorgenti.append((caller, caller.cmdset.all()))
    for chi, cmdsets in sorgenti:
        for cmdset in cmdsets:
            for cmd in cmdset.commands:
                if cmd.key in social or cmd.key.startswith("@"):
                    continue
                if not cmd.access(chi, "cmd"):
                    continue
                visti[cmd.key] = cmd
    return visti


class CmdComandi(MuxCommand):
    """
    elenco di tutti i comandi, in italiano

    Uso:
      comandi                  le categorie disponibili
      comandi <categoria>      i comandi di una categoria
      comandi tutto            l'elenco completo
      comandi cerca <parola>   cerca fra nomi e descrizioni

    Per ogni comando mostra il nome italiano, quello originale inglese e
    una riga di descrizione. Entrambi i nomi funzionano in gioco: sono
    lo stesso comando.

    Per l'aiuto completo di un singolo comando usa invece HELP <nome>.
    I social (abbracciare, sorridere, ...) non compaiono qui: sono oltre
    duecento e si consultano con HELP.
    """

    help_en = """
    list of all commands, by category

    Usage:
      commands                  the available categories
      commands <category>       the commands in one category
      commands all              the complete list
      commands search <word>    search names and descriptions

    For each command it shows its name and a one-line description.
    Every command also has an Italian name: both work in the game, they
    are the same command.

    For the full help on a single command use HELP <name> instead.
    Socials (hug, smile, ...) are not listed here: there are more than
    two hundred of them, and HELP covers them.
    """

    # Audit del 15 dicembre 2026 (LIN-13): chiave inglese, nomi italiani
    # negli alias, come per gli altri comandi (TRADUZIONE.md, 3.6).
    key = "commands"
    aliases = ["comandi", "prontuario"]
    locks = "cmd:all()"
    help_category = "Generale"

    def _riga(self, cmd, lingua="it"):
        it = _nome_italiano(cmd) if lingua != "en" else ""
        desc = _descrizione(cmd, lingua)
        if it and it != cmd.key:
            nome = f"{evidenzia(it)} |x({cmd.key})|n"
            larghezza = len(it) + len(cmd.key) + 3
        else:
            nome = evidenzia(cmd.key)
            larghezza = len(cmd.key)
        riempi = " " * max(1, 30 - larghezza)
        return f"  {nome}{riempi}{desc}"

    def func(self):
        caller = self.caller
        arg = self.args.strip().lower()
        comandi = _comandi_visibili(caller)
        lingua = lingua_di(caller)

        per_categoria = {}
        for cmd in comandi.values():
            per_categoria.setdefault(categoria_di(cmd), []).append(cmd)

        # --- ricerca -----------------------------------------------------
        if arg.startswith("cerca") or arg.startswith("search"):
            chiave = arg[6:].strip() if arg.startswith("search") else arg[5:].strip()
            if not chiave:
                caller.msg(T("Cosa cerco? Uso: comandi cerca <parola>",
                             "Search for what? Usage: commands search <word>"))
                return
            trovati = []
            for cmd in comandi.values():
                nomi = " ".join([cmd.key, _nome_italiano(cmd)] + list(cmd.aliases or []))
                if chiave in nomi.lower() or chiave in _descrizione(cmd, lingua).lower():
                    trovati.append(cmd)
            if not trovati:
                caller.msg(T("Nessun comando corrisponde a '{chiave}'.",
                             "No command matches '{chiave}'.").format(chiave=chiave))
                return
            righe = [titolo(T("Comandi che corrispondono a '{chiave}' ({n})",
                              "Commands matching '{chiave}' ({n})").format(chiave=chiave, n=len(trovati)))]
            righe += [self._riga(c, lingua) for c in sorted(trovati, key=lambda x: x.key)]
            caller.msg("\n".join(righe))
            return

        # --- elenco completo ---------------------------------------------
        if arg in ("tutto", "tutti", "all"):
            # Audit del 15 dicembre 2026 (DOC-2): il numero nel titolo conta
            # i comandi elencati, non quelli trovati
            n = sum(len(per_categoria.get(chiave, [])) for chiave, _ in CATEGORIE)
            righe = [titolo(T("Tutti i comandi ({n})", "All commands ({n})").format(n=n))]
            for chiave, etichetta in CATEGORIE:
                gruppo = per_categoria.get(chiave)
                if not gruppo:
                    continue
                righe.append("")
                righe.append(titolo(etichetta))
                righe += [self._riga(c, lingua) for c in sorted(gruppo, key=lambda x: x.key)]
            caller.msg("\n".join(righe))
            return

        # --- una categoria -----------------------------------------------
        if arg:
            scelta = None
            arg = SINONIMI_CATEGORIE.get(arg, arg)  # DOC-2: "comms", "system"...
            for chiave, etichetta in CATEGORIE:
                # il nome della categoria si accetta nelle due lingue
                nomi = (etichetta.per("it").lower(), etichetta.per("en").lower())
                if arg == chiave or arg in nomi or any(n.startswith(arg) for n in nomi):
                    scelta = (chiave, etichetta)
                    break
            if not scelta:
                caller.msg(T("Categoria sconosciuta: '{arg}'. Scrivi COMANDI per vedere quali ci sono.",
                             "Unknown category: '{arg}'. Type COMMANDS to see which ones exist.").format(arg=arg))
                return
            chiave, etichetta = scelta
            gruppo = per_categoria.get(chiave, [])
            righe = [titolo(T("{etichetta} ({n} comandi)", "{etichetta} ({n} commands)").format(
                etichetta=etichetta, n=len(gruppo)))]
            righe += [self._riga(c, lingua) for c in sorted(gruppo, key=lambda x: x.key)]
            righe.append("")
            righe.append(T("Per l'aiuto completo di un comando: |wHELP <nome>|n",
                           "For the full help on a command: |wHELP <name>|n"))
            caller.msg("\n".join(righe))
            return

        # --- indice delle categorie ---------------------------------------
        righe = [titolo(T("Prontuario dei comandi", "Command reference"))]
        righe.append("")
        righe.append(T("Ogni comando si puo' scrivere in italiano o in inglese: sono",
                       "Every command can be typed in English or in Italian: both are"))
        righe.append(T("lo stesso comando. Qui sotto le categorie disponibili.",
                       "the same command. The available categories are below."))
        righe.append("")
        for chiave, etichetta in CATEGORIE:
            gruppo = per_categoria.get(chiave)
            if not gruppo:
                continue
            esempi = []
            for cmd in sorted(gruppo, key=lambda x: x.key):
                # ripiego sul nome inglese per i pochi comandi senza nome
                # italiano (interni di Evennia, nomi propri): meglio un
                # esempio in inglese che una parentesi vuota.
                esempi.append((_nome_italiano(cmd) if lingua != "en" else "") or cmd.key)
                if len(esempi) >= 4:
                    break
            righe.append(T("  {nome:<32} {n:>3} comandi   |x(es. {esempi})|n",
                           "  {nome:<32} {n:>3} commands  |x(e.g. {esempi})|n").format(
                nome=evidenzia(etichetta.lower()), n=len(gruppo), esempi=", ".join(esempi)))
        righe.append("")
        righe.append(T("  |wcomandi <categoria>|n   i comandi di quella categoria",
                       "  |wcommands <category>|n   the commands in that category"))
        righe.append(T("  |wcomandi tutto|n         l'elenco completo",
                       "  |wcommands all|n          the complete list"))
        righe.append(T("  |wcomandi cerca <parola>|n  cerca fra nomi e descrizioni",
                       "  |wcommands search <word>|n  search names and descriptions"))
        righe.append("")
        righe.append(T("I social (sorridere, abbracciare, ...) sono oltre duecento e non",
                       "Socials (smile, hug, ...) number more than two hundred and are"))
        righe.append(T("compaiono qui: si consultano con |wHELP|n.",
                       "not listed here: look them up with |wHELP|n."))
        caller.msg("\n".join(righe))
