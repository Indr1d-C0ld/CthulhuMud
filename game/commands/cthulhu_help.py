"""
L'aiuto in gioco, nelle due lingue (world/lingua.py).

Non riscriviamo la logica di ricerca/indicizzazione (collect_topics,
do_search, parse, strip_cmd_prefix, can_read_topic, can_list_topic) che
non contiene stringhe in inglese destinate al giocatore: ereditiamo quella
da CmdHelp originale. Sovrascriviamo solo i metodi che generano testo.

Il testo di ogni voce e' la docstring italiana del comando, o il suo
attributo `help_en` per chi gioca in inglese (Command.get_help, agganciato
da world.lingua.installa). Lo stesso CmdHelp sta nel cmdset del
personaggio e in quello dell'account (fuori dal personaggio, audit del 15
dicembre 2026, LIN-5); i comandi di sistema di Evennia rimasti hanno una
docstring italiana in commands/cthulhu_evennia_tradotti.py (DOC-18).
"""

from evennia.commands.default.help import CmdHelp as DefaultCmdHelp
from evennia.commands.default.help import CmdSetHelp as DefaultCmdSetHelp
from evennia.commands.default.help import HelpCategory
from evennia.help.utils import help_search_with_index
from evennia.locks.lockhandler import LockException
from evennia.utils import create, evmore
from evennia.utils.ansi import ANSIString
from evennia.utils.eveditor import EvEditor
from evennia.utils.utils import dedent, format_grid, inherits_from, pad

from world.lingua import T, lingua_di

# Le due lingue (world/lingua.py). Le categorie d'aiuto dei comandi
# restano quelle italiane nel codice (help_category): a chi gioca in
# inglese si mostrano col nome inglese, e quelle che in inglese
# coincidono con una categoria di Evennia (general, building, comms,
# system, admin) si uniscono a lei. Le categorie non elencate qui
# (cthulhumud, staff e quelle di Evennia) si chiamano allo stesso modo
# nelle due lingue.
CATEGORIE_EN = {
    "generale": "general",
    "costruzione": "building",
    "comunicazioni": "comms",
    "sistema": "system",
    "amministrazione": "admin",
}


# Audit del 15 dicembre 2026 (DOC-19): la tabella valeva solo verso
# l'inglese, e chi gioca in italiano vedeva "-- General --" (la categoria
# predefinita dei comandi di Evennia) accanto a "-- Generale --". Ora le
# categorie di Evennia si uniscono a quelle italiane.
CATEGORIE_IT = {inglese: italiano for italiano, inglese in CATEGORIE_EN.items()}


def categoria_per(categoria, lingua):
    """La categoria d'aiuto (in minuscolo) come la vede chi gioca nella
    lingua data: le stesse categorie, italiane o di Evennia, si uniscono
    sotto un nome solo per lingua."""
    categoria = (categoria or "").lower()
    if lingua == "en":
        return CATEGORIE_EN.get(categoria, categoria)
    return CATEGORIE_IT.get(categoria, categoria)


def testo_voce(voce, lingua):
    """Il testo di una voce d'aiuto su file o nel database, nella lingua
    data. Le voci su file hanno il testo inglese in "text_en" (vedi
    world/help_entries.py); quelle nel database, scritte dallo staff con
    SETHELP, sono in una lingua sola."""
    if lingua == "en" and inherits_from(voce, "evennia.help.filehelp.FileHelpEntry"):
        from world.help_entries import testo_inglese

        return testo_inglese(voce.key) or voce.entrytext
    return voce.entrytext


LIVELLO_AIUTO_BREVE = 5


def alle_prime_armi(caller):
    """Vero per chi non ha ancora un personaggio di livello 5: HELP da solo
    gli mostra i primi passi invece dell'indice completo."""
    account = getattr(caller, "account", None) or caller
    try:
        if account.check_permstring("Builder"):
            return False
        if hasattr(caller, "livello_personaggio"):
            return caller.livello_personaggio() < LIVELLO_AIUTO_BREVE
        return not any(p and hasattr(p, "livello_personaggio") and p.livello_personaggio() >= LIVELLO_AIUTO_BREVE
                       for p in account.characters.all())
    except Exception:
        return False


class CmdHelp(DefaultCmdHelp):
    """
    Ottieni aiuto.

    Uso:
      help
      help all
      help <argomento, comando o categoria>
      help <argomento>/<sottoargomento>
      help <argomento>/<sottoargomento>/<sottosottoargomento> ...

    Usa 'help' da solo per vedere un indice di tutti gli argomenti di
    aiuto, organizzati per categoria. Alcuni argomenti importanti possono
    offrire ulteriori sotto-argomenti. Finche' il tuo personaggio e' sotto
    il livello 5, 'help' da solo mostra i primi passi; l'indice completo e'
    sempre 'help all' ('aiuto tutto').
    """

    help_en = """
    Get help.

    Usage:
      help
      help all
      help <topic, command or category>
      help <topic>/<subtopic>
      help <topic>/<subtopic>/<subsubtopic> ...

    Use 'help' on its own to see an index of all help topics, grouped
    by category. Some important topics may offer further subtopics. While
    your character is below level 5, 'help' on its own shows your first
    steps; the full index is always 'help all'.
    """

    def format_help_entry(
        self,
        topic="",
        help_text="",
        aliases=None,
        suggested=None,
        subtopics=None,
        click_topics=True,
    ):
        separator = "|C" + "-" * self.client_width() + "|n"
        start = f"{separator}\n"

        title = (
            T("|CAiuto per |w{topic}|n", "|CHelp for |w{topic}|n").format(topic=topic)
            if topic
            else T("|rNessun aiuto trovato|n", "|rNo help found|n")
        )

        if aliases:
            aliases = " |C(alias: {}|C)|n".format("|C,|n ".join(f"|w{ali}|n" for ali in aliases))  # non tradurre
        else:
            aliases = ""

        help_text = "\n" + dedent(help_text.strip("\n")) if help_text else ""

        if subtopics:
            if click_topics:
                subtopics = [
                    f"|lchelp {topic}/{subtop}|lt|w{topic}/{subtop}|n|le" for subtop in subtopics  # non tradurre
                ]
            else:
                subtopics = [f"|w{topic}/{subtop}|n" for subtop in subtopics]
            subtopics = T("\n|CSotto-argomenti:|n\n  {}", "\n|CSubtopics:|n\n  {}").format(
                "\n  ".join(
                    format_grid(
                        subtopics, width=self.client_width(), line_prefix=self.index_topic_clr
                    )
                )
            )
        else:
            subtopics = ""

        if suggested:
            suggested = sorted(suggested)
            if click_topics:
                suggested = [f"|lchelp {sug}|lt|w{sug}|n|le" for sug in suggested]  # non tradurre
            else:
                suggested = [f"|w{sug}|n" for sug in suggested]
            suggested = T("\n|CAltri argomenti suggeriti:|n\n{}", "\n|COther suggested topics:|n\n{}").format(
                "\n  ".join(
                    format_grid(
                        suggested, width=self.client_width(), line_prefix=self.index_topic_clr
                    )
                )
            )
        else:
            suggested = ""

        end = start
        partorder = (start, title + aliases, help_text, subtopics, suggested, end)
        return "\n".join(part.rstrip() for part in partorder if part)

    def format_help_index(
        self, cmd_help_dict=None, db_help_dict=None, title_lone_category=False, click_topics=True
    ):
        def _group_by_category(help_dict):
            grid = []
            verbatim_elements = []

            if len(help_dict) == 1 and not title_lone_category:
                for category in help_dict:
                    entries = sorted(set(help_dict.get(category, [])))
                    if click_topics:
                        entries = [f"|lchelp {entry}|lt{entry}|le" for entry in entries]  # non tradurre
                    grid.extend(entries)
            else:
                for category in sorted(set(list(help_dict.keys()))):
                    category_str = f"-- {category.title()} "
                    grid.append(
                        ANSIString(
                            self.index_category_clr
                            + category_str
                            + "-" * (width - len(category_str))
                            + self.index_topic_clr
                        )
                    )
                    verbatim_elements.append(len(grid) - 1)
                    entries = sorted(set(help_dict.get(category, [])))
                    if click_topics:
                        entries = [f"|lchelp {entry}|lt{entry}|le" for entry in entries]  # non tradurre
                    grid.extend(entries)

            return grid, verbatim_elements

        help_index = ""
        width = self.client_width()
        grid = []
        verbatim_elements = []
        cmd_grid, db_grid = "", ""

        if any(cmd_help_dict.values()):
            sep1 = (
                self.index_type_separator_clr
                + pad(str(T("Comandi", "Commands")), width=width, fillchar="-")
                + self.index_topic_clr
            )
            grid, verbatim_elements = _group_by_category(cmd_help_dict)
            gridrows = format_grid(
                grid,
                width,
                sep="  ",
                verbatim_elements=verbatim_elements,
                line_prefix=self.index_topic_clr,
            )
            cmd_grid = ANSIString("\n").join(gridrows) if gridrows else ""

        if any(db_help_dict.values()):
            sep2 = (
                self.index_type_separator_clr
                + pad(str(T("Gioco e Mondo", "Game and World")), width=width, fillchar="-")
                + self.index_topic_clr
            )
            grid, verbatim_elements = _group_by_category(db_help_dict)
            gridrows = format_grid(
                grid,
                width,
                sep="  ",
                verbatim_elements=verbatim_elements,
                line_prefix=self.index_topic_clr,
            )
            db_grid = ANSIString("\n").join(gridrows) if gridrows else ""

        if cmd_grid and db_grid:
            help_index = f"{sep1}\n{cmd_grid}\n{sep2}\n{db_grid}"
        else:
            help_index = f"{cmd_grid}{db_grid}"

        return help_index

    def func(self):
        from collections import defaultdict
        from itertools import chain

        caller = self.caller
        query, subtopics = self.topic, self.subtopics
        clickable_topics = self.clickable_topics
        lingua = lingua_di(caller)

        # Chi comincia vedeva subito l'indice di 400 voci (22 dicembre 2026).
        if query.lower() in ("all", "tutto"):  # non tradurre
            query = ""
        elif not query and alle_prime_armi(caller):
            from world.help_entries import PRIMI_PASSI

            self.msg_help(PRIMI_PASSI)
            return

        if not query:
            cmd_help_topics, db_help_topics, file_help_topics = self.collect_topics(
                caller, mode="list"
            )
            file_db_help_topics = {**file_help_topics, **db_help_topics}
            cmd_help_by_category = defaultdict(list)
            file_db_help_by_category = defaultdict(list)
            key_and_aliases = set(chain(*(cmd._keyaliases for cmd in cmd_help_topics.values())))

            for key, cmd in cmd_help_topics.items():
                key = self.strip_cmd_prefix(key, key_and_aliases)
                cmd_help_by_category[categoria_per(cmd.help_category, lingua)].append(key)
            for key, entry in file_db_help_topics.items():
                file_db_help_by_category[categoria_per(entry.help_category, lingua)].append(key)

            output = self.format_help_index(
                cmd_help_by_category, file_db_help_by_category, click_topics=clickable_topics
            )
            self.msg_help(output)
            return

        cmd_help_topics, db_help_topics, file_help_topics = self.collect_topics(
            caller, mode="query"
        )
        key_and_aliases = set(chain(*(cmd._keyaliases for cmd in cmd_help_topics.values())))
        file_db_help_topics = {**file_help_topics, **db_help_topics}
        all_topics = {**file_db_help_topics, **cmd_help_topics}
        all_categories = list(
            set(
                HelpCategory(categoria_per(topic.help_category, lingua))
                for topic in all_topics.values()
            )
        )
        entries = list(all_topics.values()) + all_categories
        match, suggestions = self.do_search(query, entries)

        if not match:
            help_text = T(
                "Non c'e' nessun argomento di aiuto che corrisponda a '{query}'.",
                "There is no help topic matching '{query}'.",
            ).format(query=query)

            if not suggestions:
                search_fields = [{"field_name": "text", "boost": 1}]
                for match_query in [query, f"{query}*", f"*{query}"]:
                    _, suggestions = help_search_with_index(
                        match_query,
                        entries,
                        suggestion_maxnum=self.suggestion_maxnum,
                        fields=search_fields,
                    )
                    if suggestions:
                        help_text += T(
                            "\n... Ma sono state trovate corrispondenze nei testi di aiuto "
                            "dei suggerimenti sottostanti.",
                            "\n... But matches were found in the help texts "
                            "of the suggestions below.",
                        )
                        suggestions = [
                            self.strip_cmd_prefix(sugg, key_and_aliases) for sugg in suggestions
                        ]
                        break

            output = self.format_help_entry(
                topic=None,
                help_text=help_text,
                suggested=suggestions,
                click_topics=clickable_topics,
            )
            self.msg_help(output)
            return

        if isinstance(match, HelpCategory):
            category = match.key
            category_lower = category.lower()
            cmds_in_category = [
                key
                for key, cmd in cmd_help_topics.items()
                if category_lower == categoria_per(cmd.help_category, lingua)
            ]
            topics_in_category = [
                key
                for key, topic in file_db_help_topics.items()
                if category_lower == categoria_per(topic.help_category, lingua)
            ]
            output = self.format_help_index(
                {category: cmds_in_category},
                {category: topics_in_category},
                title_lone_category=True,
                click_topics=clickable_topics,
            )
            self.msg_help(output)
            return

        if inherits_from(match, "evennia.commands.command.Command"):
            topic = match.key
            help_text = match.get_help(caller, self.cmdset)
            aliases = match.aliases
            suggested = suggestions[1:]
        else:
            topic = match.key
            help_text = testo_voce(match, lingua)
            aliases = match.aliases if isinstance(match.aliases, list) else match.aliases.all()
            suggested = suggestions[1:]

        from evennia.help.utils import parse_entry_for_subcategories

        subtopic_map = parse_entry_for_subcategories(help_text)
        help_text = subtopic_map[None]
        subtopic_index = [subtopic for subtopic in subtopic_map if subtopic is not None]

        if subtopics:
            for subtopic_query in subtopics:
                if subtopic_query not in subtopic_map:
                    fuzzy_match = False
                    for key in subtopic_map:
                        if key and key.startswith(subtopic_query):
                            subtopic_query = key
                            fuzzy_match = True
                            break
                    if not fuzzy_match:
                        for key in subtopic_map:
                            if key and subtopic_query in key:
                                subtopic_query = key
                                fuzzy_match = True
                                break
                    if not fuzzy_match:
                        checked_topic = topic + f"{self.subtopic_separator_char}{subtopic_query}"
                        output = self.format_help_entry(
                            topic=topic,
                            help_text=T(
                                "Nessun argomento di aiuto trovato per '{checked_topic}'",
                                "No help topic found for '{checked_topic}'",
                            ).format(checked_topic=checked_topic),
                            subtopics=subtopic_index,
                            click_topics=clickable_topics,
                        )
                        self.msg_help(output)
                        return

                subtopic_map = subtopic_map.pop(subtopic_query)
                subtopic_index = [subtopic for subtopic in subtopic_map if subtopic is not None]
                topic = topic + f"{self.subtopic_separator_char}{subtopic_query}"

            help_text = subtopic_map[None]

        topic = self.strip_cmd_prefix(topic, key_and_aliases)
        if subtopics:
            aliases = None
        else:
            aliases = [self.strip_cmd_prefix(alias, key_and_aliases) for alias in aliases]
        suggested = [self.strip_cmd_prefix(sugg, key_and_aliases) for sugg in suggested]

        output = self.format_help_entry(
            topic=topic,
            help_text=help_text,
            aliases=aliases,
            subtopics=subtopic_index,
            suggested=suggested,
            click_topics=clickable_topics,
        )
        self.msg_help(output)


def _loadhelp(caller):
    entry = caller.db._editing_help
    return entry.entrytext if entry else ""


def _savehelp(caller, buffer):
    entry = caller.db._editing_help
    caller.msg(T("Voce di aiuto salvata.", "Help entry saved."))
    if entry:
        entry.entrytext = buffer


def _quithelp(caller):
    caller.msg(T("Editor chiuso.", "Editor closed."))
    del caller.db._editing_help


class CmdSetHelp(CmdHelp):
    """
    Modifica il database di aiuto.

    Uso:
      sethelp[/switch] <argomento>[[;alias;alias][,categoria[,lock]]
                [= <testo o nuovo valore>]
    Switch:
      edit - apre un editor di riga per modificare il testo dell'argomento
      replace - sovrascrive un argomento esistente
      append - aggiunge testo in fondo all'argomento esistente (con newline)
      extend - come append, ma senza aggiungere una newline
      category - cambia la categoria di un argomento esistente
      locks - cambia i lock di un argomento esistente
      delete - rimuove l'argomento

    Esempi:
      sethelp lore = All'inizio c'era...
      sethelp/append taccheggio,Furfanteria = Questo ruba...
      sethelp/edit furfanteria
      sethelp/locks furfanteria = read:all()
      sethelp/category furfanteria = classi

    Se non si assegna una categoria, verra' usata quella predefinita. Se
    non si specifica un lockstring, tutti potranno leggere l'argomento.
    """

    help_en = """
    Edit the help database.

    Usage:
      sethelp[/switch] <topic>[[;alias;alias][,category[,lock]]
                [= <text or new value>]
    Switches:
      edit - open a line editor to edit the topic's help text
      replace - overwrite an existing topic
      append - add text to the end of an existing topic (with newline)
      extend - like append, but without adding a newline
      category - change the category of an existing topic
      locks - change the locks of an existing topic
      delete - remove the topic

    Examples:
      sethelp lore = In the beginning there was...
      sethelp/append pickpocketing,Roguery = This steals...
      sethelp/edit roguery
      sethelp/locks roguery = read:all()
      sethelp/category roguery = classes

    If no category is given, the default one is used. If no lockstring
    is given, everyone can read the topic.
    """

    key = "sethelp"
    aliases = []
    switch_options = ("edit", "replace", "append", "extend", "category", "locks", "delete")
    locks = "cmd:perm(Helper)"
    help_category = "Costruzione"
    arg_regex = None

    def parse(self):
        return DefaultCmdSetHelp.parse(self)

    def func(self):
        switches = self.switches
        lhslist = self.lhslist
        rhslist = self.rhslist

        if not self.args:
            self.msg(
                T(
                    "Uso: sethelp[/switch] <argomento>[[;alias;alias][,categoria[,lock]] "
                    "[= <testo o nuova categoria>]",
                    "Usage: sethelp[/switch] <topic>[[;alias;alias][,category[,lock]] "
                    "[= <text or new category>]",
                )
            )
            return

        nlist = len(lhslist)
        topicstr = lhslist[0] if nlist > 0 else ""
        if not topicstr:
            self.msg(T("Devi definire un argomento!", "You must define a topic!"))
            return
        topicstrlist = topicstr.split(";")
        topicstr, aliases = (
            topicstrlist[0],
            topicstrlist[1:] if len(topicstr) > 1 else [],
        )
        aliastxt = ("(alias: %s)" % ", ".join(aliases)) if aliases else ""  # non tradurre

        cmd_help_topics, db_help_topics, file_help_topics = self.collect_topics(
            self.caller, mode="query"
        )
        file_db_help_topics = {**file_help_topics, **db_help_topics}
        all_topics = {**file_db_help_topics, **cmd_help_topics}
        all_categories = list(
            set(HelpCategory(topic.help_category) for topic in all_topics.values())
        )
        entries = list(all_topics.values()) + all_categories

        from django.conf import settings as _settings

        category = lhslist[1] if nlist > 1 else _settings.DEFAULT_HELP_CATEGORY
        lockstring = ",".join(lhslist[2:]) if nlist > 2 else "read:all()"

        old_entry = None
        for querystr in topicstrlist:
            match, _ = self.do_search(querystr, entries)
            if match:
                warning = None
                if isinstance(match, HelpCategory):
                    warning = T(
                        "'{querystr}' corrisponde (o corrisponde parzialmente) al nome della "
                        "categoria di aiuto '{chiave}'. Continuando, la tua voce avra' la "
                        "precedenza e la categoria (o parte del suo nome) potrebbe non essere "
                        "piu' utilizzabile per raggruppare le voci di aiuto.",
                        "'{querystr}' matches (or partially matches) the name of the "
                        "help category '{chiave}'. If you continue, your entry will take "
                        "precedence and the category (or part of its name) may no longer "
                        "be usable to group help entries.",
                    ).format(querystr=querystr, chiave=match.key)
                elif inherits_from(match, "evennia.commands.command.Command"):
                    warning = T(
                        "'{querystr}' corrisponde (o corrisponde parzialmente) alla chiave/"
                        "alias del comando '{chiave}'. L'aiuto dei comandi ha la precedenza "
                        "sulle altre voci di aiuto, quindi la tua voce potrebbe risultare "
                        "irraggiungibile per chi ha accesso a quel comando.",
                        "'{querystr}' matches (or partially matches) the key/"
                        "alias of the command '{chiave}'. Command help takes precedence "
                        "over other help entries, so your entry may be "
                        "unreachable for anyone with access to that command.",
                    ).format(querystr=querystr, chiave=match.key)
                elif inherits_from(match, "evennia.help.filehelp.FileHelpEntry"):
                    warning = T(
                        "'{querystr}' corrisponde (o corrisponde parzialmente) al nome/alias "
                        "dell'argomento di aiuto su file '{chiave}'. Le voci di aiuto su "
                        "file non possono essere modificate dal gioco. Continuando, la tua voce "
                        "potrebbe oscurare parzialmente o completamente quella su file.",
                        "'{querystr}' matches (or partially matches) the name/alias "
                        "of the file-based help topic '{chiave}'. File-based help entries "
                        "cannot be edited from the game. If you continue, your entry "
                        "may partly or completely hide the file-based one.",
                    ).format(querystr=querystr, chiave=match.key)
                if warning:
                    self.msg(
                        T("|rAttenzione:\n|r{warning}|n", "|rWarning:\n|r{warning}|n").format(
                            warning=warning
                        )
                    )
                    repl = yield (
                        T("|wVuoi continuare comunque? S/[N]?|n", "|wContinue anyway? Y/[N]?|n")
                    )
                    if repl.lower() in ("s", "si", "y", "yes"):
                        db_topics = {**db_help_topics}
                        db_categories = list(
                            set(HelpCategory(topic.help_category) for topic in db_topics.values())
                        )
                        entries = list(db_topics.values()) + db_categories
                        match, _ = self.do_search(querystr, entries)
                        if match:
                            old_entry = match
                    else:
                        self.msg(T("Annullato.", "Aborted."))
                        return
                else:
                    old_entry = match
                    category = lhslist[1] if nlist > 1 else old_entry.help_category
                    lockstring = ",".join(lhslist[2:]) if nlist > 2 else old_entry.locks.get()
                    break

        category = category.lower()

        if "edit" in switches:
            if old_entry:
                topicstr = old_entry.key
                if self.rhs:
                    old_entry.entrytext += "\n%s" % self.rhs
                helpentry = old_entry
            else:
                helpentry = create.create_help_entry(
                    topicstr,
                    self.rhs if self.rhs is not None else "",
                    category=category,
                    locks=lockstring,
                    aliases=aliases,
                )
            self.caller.db._editing_help = helpentry
            EvEditor(
                self.caller,
                loadfunc=_loadhelp,
                savefunc=_savehelp,
                quitfunc=_quithelp,
                key=T("argomento {}", "topic {}").format(topicstr),
                persistent=True,
            )
            return

        if "append" in switches or "merge" in switches or "extend" in switches:
            if not old_entry:
                self.msg(
                    T(
                        "Impossibile trovare l'argomento '{topicstr}'. Devi dare un nome esatto.",
                        "Could not find topic '{topicstr}'. You must give an exact name.",
                    ).format(topicstr=topicstr)
                )
                return
            if not self.rhs:
                self.msg(T("Devi fornire il testo da aggiungere/unire.", "You must supply text to append/merge."))
                return
            if "merge" in switches:
                old_entry.entrytext += " " + self.rhs
            else:
                old_entry.entrytext += "\n%s" % self.rhs
            old_entry.aliases.add(aliases)
            self.msg(
                T("Voce aggiornata:\n{testo}{aliastxt}", "Entry updated:\n{testo}{aliastxt}").format(
                    testo=old_entry.entrytext, aliastxt=aliastxt
                )
            )
            return

        if "category" in switches:
            if not old_entry:
                self.msg(
                    T(
                        "Impossibile trovare l'argomento '{topicstr}'{aliastxt}.",
                        "Could not find topic '{topicstr}'{aliastxt}.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
                return
            if not self.rhs:
                self.msg(T("Devi fornire una categoria.", "You must supply a category."))
                return
            category = self.rhs.lower()
            old_entry.help_category = category
            self.msg(
                T(
                    "Categoria della voce '{topicstr}'{aliastxt} cambiata in '{category}'.",
                    "Category of entry '{topicstr}'{aliastxt} changed to '{category}'.",
                ).format(topicstr=topicstr, aliastxt=aliastxt, category=category)
            )
            return

        if "locks" in switches:
            if not old_entry:
                self.msg(
                    T(
                        "Impossibile trovare l'argomento '{topicstr}'{aliastxt}.",
                        "Could not find topic '{topicstr}'{aliastxt}.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
                return
            show_locks = not rhslist
            clear_locks = rhslist and not rhslist[0]
            if show_locks:
                self.msg(
                    T(
                        "I lock attuali per la voce '{topicstr}'{aliastxt} sono: {lock}",
                        "Current locks for entry '{topicstr}'{aliastxt} are: {lock}",
                    ).format(topicstr=topicstr, aliastxt=aliastxt, lock=old_entry.locks)
                )
                return
            if clear_locks:
                old_entry.locks.clear()
                old_entry.locks.add("read:all()")
                self.msg(
                    T(
                        "Lock per la voce '{topicstr}'{aliastxt} ripristinati a: read:all()",
                        "Locks for entry '{topicstr}'{aliastxt} reset to: read:all()",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
                return
            lockstring = ",".join(rhslist)
            existing_locks = old_entry.locks.all()
            old_entry.locks.clear()
            try:
                old_entry.locks.add(lockstring)
            except LockException as e:
                old_entry.locks.add(existing_locks)
                self.msg(str(e) + T(" Lock non modificati.", " Locks not changed."))
            else:
                self.msg(
                    T(
                        "Lock per la voce '{topicstr}'{aliastxt} cambiati in: {lockstring}",
                        "Locks for entry '{topicstr}'{aliastxt} changed to: {lockstring}",
                    ).format(topicstr=topicstr, aliastxt=aliastxt, lockstring=lockstring)
                )
            return

        if "delete" in switches or "del" in switches:
            if not old_entry:
                self.msg(
                    T(
                        "Impossibile trovare l'argomento '{topicstr}'{aliastxt}.",
                        "Could not find topic '{topicstr}'{aliastxt}.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
                return
            old_entry.delete()
            self.msg(
                T(
                    "Voce di aiuto '{topicstr}'{aliastxt} eliminata.",
                    "Help entry '{topicstr}'{aliastxt} deleted.",
                ).format(topicstr=topicstr, aliastxt=aliastxt)
            )
            return

        if not self.rhs:
            self.msg(T("Devi fornire un testo di aiuto da aggiungere.", "You must supply a help text to add."))
            return
        if old_entry:
            if "replace" in switches:
                old_entry.key = topicstr
                old_entry.entrytext = self.rhs
                old_entry.help_category = category
                old_entry.locks.clear()
                old_entry.locks.add(lockstring)
                old_entry.aliases.add(aliases)
                old_entry.save()
                self.msg(
                    T(
                        "Sovrascritto il vecchio argomento '{topicstr}'{aliastxt}.",
                        "Overwrote the old topic '{topicstr}'{aliastxt}.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
            else:
                self.msg(
                    T(
                        "L'argomento '{topicstr}'{aliastxt} esiste gia'. Usa /edit per aprirlo "
                        "nell'editor, oppure /replace, /append e /merge per modificarlo direttamente.",
                        "Topic '{topicstr}'{aliastxt} already exists. Use /edit to open it "
                        "in the editor, or /replace, /append and /merge to change it directly.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
        else:
            new_entry = create.create_help_entry(
                topicstr, self.rhs, category=category, locks=lockstring, aliases=aliases
            )
            if new_entry:
                self.msg(
                    T(
                        "L'argomento '{topicstr}'{aliastxt} e' stato creato con successo.",
                        "Topic '{topicstr}'{aliastxt} was created successfully.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
                if "edit" in switches:
                    self.caller.db._editing_help = new_entry
                    EvEditor(
                        self.caller,
                        loadfunc=_loadhelp,
                        savefunc=_savehelp,
                        quitfunc=_quithelp,
                        key=T("argomento {}", "topic {}").format(new_entry.key),
                        persistent=True,
                    )
                    return
            else:
                self.msg(
                    T(
                        "Errore nella creazione dell'argomento '{topicstr}'{aliastxt}! Contatta un amministratore.",
                        "Error while creating topic '{topicstr}'{aliastxt}! Contact an admin.",
                    ).format(topicstr=topicstr, aliastxt=aliastxt)
                )
