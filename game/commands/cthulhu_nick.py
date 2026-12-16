"""
Localizzazione del comando `nick` (alias personali) - Fase C, terza tornata.

E' un comando che i giocatori normali usano abbastanza spesso (per
abbreviare comandi ripetitivi, dare soprannomi ad altri personaggi, ecc.),
quindi lo trattiamo alla pari dei comandi generali gia' tradotti in Fase B.
"""

import re

from evennia.commands.default.muxcommand import MuxCommand
from evennia.typeclasses.attributes import NickTemplateInvalid
from evennia.utils import utils

from world.lingua import T


class CmdNick(MuxCommand):
    """
    definisci un alias/soprannome personale

    Uso:
      nick[/switch] <stringa> [= [stringa_sostitutiva]]
      nick[/switch] <modello> = <modello_sostitutivo>
      nick/delete <stringa> o numero
      nicks

    Switch:
      inputline - sostituisce sulla riga di comando digitata (default)
      object    - sostituisce nella ricerca di oggetti
      account   - sostituisce nella ricerca di account
      list      - mostra tutti gli alias definiti (funziona anche "nicks")
      delete    - rimuove un nick per indice in /list
      clearall  - cancella tutti i nick

    Esempi:
      nick ciao = say Ciao, sono Sara!
      nick/object tom = l'uomo alto
      nick build $1 $2 = create/drop $1;$2
      nick tell $1 $2=page $1=$2
      nick tm?$1=page tallman=$1
      nick tm\\\\=$1=page tallman=$1

    Un 'nick' e' una sostituzione di stringa personale: indichi una
    stringa da cercare e una da sostituirle al volo. Usa $1, $2, ... per
    catturare argomenti. Metti l'ultimo marcatore $ senza uno spazio finale
    per catturare tutto il testo rimanente. Puoi anche usare il pattern
    matching in stile unix-glob per la <stringa> a sinistra:

        * - corrisponde a tutto
        ? - corrisponde a 0 o 1 caratteri singoli
        [abcd] - corrisponde a questi caratteri in qualsiasi ordine
        [!abcd] - corrisponde a tutto cio' che non e' tra questi caratteri
        \\\\= - per usare un '=' letterale dentro la tua <stringa>

    Nota che nessun oggetto viene realmente rinominato o modificato da
    questo comando - i tuoi nick sono disponibili solo per te. Se vuoi
    aggiungere permanentemente delle parole chiave a un oggetto perche'
    tutti possano usarle, ti servono i permessi da builder e il comando
    alias.
    """

    help_en = """
    define a personal alias/nickname

    Usage:
      nick[/switches] <string> [= [replacement_string]]
      nick[/switches] <template> = <replacement_template>
      nick/delete <string> or number
      nicks

    Switches:
      inputline - replace on the inputline (default)
      object    - replace on object-lookup
      account   - replace on account-lookup
      list      - show all defined aliases (also "nicks" works)
      delete    - remove nick by index in /list
      clearall  - clear all nicks

    Examples:
      nick hi = say Hello, I'm Sarah!
      nick/object tom = the tall man
      nick build $1 $2 = create/drop $1;$2
      nick tell $1 $2=page $1=$2
      nick tm?$1=page tallman=$1
      nick tm\\\\=$1=page tallman=$1

    A 'nick' is a personal string replacement: you give a string to
    match and another to replace it with on the fly. Use $1, $2, ... to catch
    arguments. Put the last $-marker without an ending space to catch all
    remaining text. You can also use unix-glob matching for the left-hand
    side <string>:

        * - matches everything
        ? - matches 0 or 1 single characters
        [abcd] - matches these chars in any order
        [!abcd] - matches everything not among these chars
        \\\\= - escape literal '=' you want in your <string>

    Note that no objects are actually renamed or changed by this command -
    your nicks are only available to you. If you want to permanently add
    keywords to an object for everyone to use, you need build privileges
    and the alias command.
    """

    key = "nick"
    switch_options = ("inputline", "object", "account", "list", "delete", "clearall")
    aliases = ["nickname", "nicks"]
    locks = "cmd:all()"

    def parse(self):
        """Supporta l'escape del segno = con \\="""
        super().parse()
        args = (self.lhs or "") + (" = %s" % self.rhs if self.rhs else "")
        # Audit del 15 dicembre 2026 (AGG-12): maxsplit per nome (posizionale
        # deprecato da Python 3.13).
        parts = re.split(r"(?<!\\)=", args, maxsplit=1)
        self.rhs = None
        if len(parts) < 2:
            self.lhs = parts[0].strip()
        else:
            self.lhs, self.rhs = [part.strip() for part in parts]
        self.lhs = self.lhs.replace("\\=", "=")

    def func(self):
        """Crea il nickname."""

        def _cy(string):
            "aggiunge colore ai marcatori speciali"
            return re.sub(r"(\$[0-9]+|\*|\?|\[.+?\])", r"|Y\1|n", string)

        caller = self.caller
        switches = self.switches
        nicktypes = [switch for switch in switches if switch in ("object", "account", "inputline")]
        specified_nicktype = bool(nicktypes)
        nicktypes = nicktypes if specified_nicktype else ["inputline"]

        nicklist = (
            utils.make_iter(caller.nicks.get(category="inputline", return_obj=True) or [])
            + utils.make_iter(caller.nicks.get(category="object", return_obj=True) or [])
            + utils.make_iter(caller.nicks.get(category="account", return_obj=True) or [])
        )

        if "list" in switches or self.cmdstring in ("nicks",):
            if not nicklist:
                string = T("|wNessun nick definito.|n", "|wNo nicks defined.|n")
            else:
                table = self.styled_table("#", T("Tipo", "Type"), T("Nick da cercare", "Nick match"),
                                          T("Sostituzione", "Replacement"))
                for inum, nickobj in enumerate(nicklist):
                    _, _, nickvalue, replacement = nickobj.value
                    table.add_row(
                        str(inum + 1), nickobj.db_category, _cy(nickvalue), _cy(replacement)
                    )
                string = T("|wNick definiti:|n\n%s", "|wDefined nicks:|n\n%s") % table
            caller.msg(string)
            return

        if "clearall" in switches:
            caller.nicks.clear()
            if caller.account:
                caller.account.nicks.clear()
            caller.msg(T("Tutti i nick sono stati cancellati.", "Cleared all nicks."))
            return

        if "delete" in switches or "del" in switches:
            if not self.args or not self.lhs:
                caller.msg(T("uso: nick/delete <nick> o <#numero> (usa 'nicks' per l'elenco)",
                             "usage: nick/delete <nick> or <#num> ('nicks' for list)"))
                return
            arg = self.args.lstrip("#")
            oldnicks = []
            if arg.isdigit():
                delindex = int(arg)
                if 0 < delindex <= len(nicklist):
                    oldnicks.append(nicklist[delindex - 1])
                else:
                    caller.msg(T("Non e' un indice di nick valido. Vedi 'nicks' per l'elenco.",
                                 "Not a valid nick index. See 'nicks' for a list."))
                    return
            else:
                if not specified_nicktype:
                    nicktypes = ("object", "account", "inputline")
                for nicktype in nicktypes:
                    oldnicks.append(caller.nicks.get(arg, category=nicktype, return_obj=True))

            oldnicks = [oldnick for oldnick in oldnicks if oldnick]
            if oldnicks:
                for oldnick in oldnicks:
                    nicktype = oldnick.category
                    nicktypestr = "Nick-%s" % nicktype.capitalize()
                    _, _, old_nickstring, old_replstring = oldnick.value
                    caller.nicks.remove(old_nickstring, category=nicktype)
                    caller.msg(
                        T("{tipo} rimosso: '|w{nick}|n' -> |w{sostituzione}|n.",
                          "{tipo} removed: '|w{nick}|n' -> |w{sostituzione}|n.").format(
                            tipo=nicktypestr, nick=old_nickstring, sostituzione=old_replstring)
                    )
            else:
                caller.msg(T("Nessun nick corrispondente da rimuovere.", "No matching nicks to remove."))
            return

        if not self.rhs and self.lhs:
            # controlla a cosa e' impostato un nick
            strings = []
            if not specified_nicktype:
                nicktypes = ("object", "account", "inputline")
            for nicktype in nicktypes:
                nicks = [
                    nick
                    for nick in utils.make_iter(
                        caller.nicks.get(category=nicktype, return_obj=True)
                    )
                    if nick
                ]
                for nick in nicks:
                    _, _, nick, repl = nick.value
                    if nick.startswith(self.lhs):
                        strings.append(f"Nick-{nicktype.capitalize()}: '{nick}' -> '{repl}'")  # non tradurre: uguale nelle due lingue
            if strings:
                caller.msg("\n".join(strings))
            else:
                caller.msg(T("Nessun nick trovato che corrisponda a '{nick}'",
                             "No nicks found matching '{nick}'").format(nick=self.lhs))
            return

        if not self.args or not self.lhs:
            caller.msg(T("Uso: nick[/switch] nickname = [nome_vero]",
                         "Usage: nick[/switches] nickname = [realname]"))
            return

        # impostazione di nuovi nick

        nickstring = self.lhs
        replstring = self.rhs

        if replstring == nickstring:
            caller.msg(T("Non ha senso impostare un nick uguale alla stringa da sostituire...",
                         "No point in setting nick same as the string to replace..."))
            return

        errstring = ""
        string = ""
        for nicktype in nicktypes:
            nicktypestr = f"Nick-{nicktype.capitalize()}"
            old_nickstring = None
            old_replstring = None

            oldnick = caller.nicks.get(key=nickstring, category=nicktype, return_obj=True)
            if oldnick:
                _, _, old_nickstring, old_replstring = oldnick.value
            if replstring:
                errstring = ""
                if oldnick:
                    if replstring == old_replstring:
                        string += T("\n{tipo} identico gia' impostato.",
                                    "\nIdentical {tipo} already set.").format(tipo=nicktypestr)
                    else:
                        string += T(
                            "\n{tipo} '|w{nick}|n' aggiornato per puntare a '|w{sostituzione}|n'.",
                            "\n{tipo} '|w{nick}|n' updated to map to '|w{sostituzione}|n'.",
                        ).format(tipo=nicktypestr, nick=old_nickstring, sostituzione=replstring)
                else:
                    string += T("\n{tipo} '|w{nick}|n' associato a '|w{sostituzione}|n'.",
                                "\n{tipo} '|w{nick}|n' mapped to '|w{sostituzione}|n'.").format(
                        tipo=nicktypestr, nick=nickstring, sostituzione=replstring)
                try:
                    caller.nicks.add(nickstring, replstring, category=nicktype)
                except NickTemplateInvalid:
                    caller.msg(
                        T("Devi usare gli stessi marcatori $ sia nel nick che nella sostituzione.",
                          "You must use the same $-markers both in the nick and in the replacement.")
                    )
                    return
            elif old_nickstring and old_replstring:
                string += T("\n{tipo} '|w{nick}|n' punta a '|w{sostituzione}|n'.",
                            "\n{tipo} '|w{nick}|n' maps to '|w{sostituzione}|n'.").format(
                    tipo=nicktypestr, nick=old_nickstring, sostituzione=old_replstring)
                errstring = ""
        string = errstring if errstring else string
        caller.msg(_cy(string))
