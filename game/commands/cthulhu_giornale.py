"""
NEWS: L'Osservatore di Arkham in gioco (mondo vivo, 23 dicembre 2026).
Vedi world/giornale.py.

Il comando non si chiama "giornale" ne' "newspaper": sono l'uscita di Via
College Est verso la redazione, che vincerebbe sul comando.
"""

import datetime

from evennia import Command

from world.lingua import T, lingua_di, unisci


class CmdNews(Command):
    """
    legge L'Osservatore di Arkham

    Uso:
      news
      news list
      news <numero>

    Mostra il giornale di oggi: i fatti veri delle ultime ventiquattr'ore
    (morti, cacce, indagini chiuse), il tempo e gli orari della luna
    piena, e quello che succede per le strade di Arkham. Esce un numero al
    giorno, alle sei del mattino, ora italiana.

    LIST (o ELENCO) mostra i numeri arretrati; con il numero di una riga
    dell'elenco si legge quello. Lo stesso giornale, senza i nomi dei
    personaggi, e' anche sul sito.

    NOTIFY GIORNALE spegne e riaccende l'avviso quando esce.
    """

    help_en = """
    read the Arkham Observer

    Usage:
      news
      news list
      news <number>

    Shows today's paper: what really happened in the last twenty-four
    hours (deaths, hunts, closed investigations), the weather and the
    times of the full moon, and what goes on in the streets of Arkham. One
    issue a day comes out, at six in the morning, Italian time.

    LIST shows the back issues; use the number of a line in the list to
    read that one. The same paper, without the names of the characters, is
    also on the website.

    NOTIFY NEWSPAPER turns the notice for a new issue off and on.
    """

    key = "news"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        from world import giornale

        caller = self.caller
        lingua = lingua_di(caller)
        numeri = giornale.numeri()
        if not numeri:
            caller.msg(T("L'Osservatore non e' ancora uscito: la tipografia e' in ritardo.",
                         "The Observer is not out yet: the printers are running late."))
            return
        parola = self.args.strip().lower()
        if parola in ("list", "elenco", "lista", "arretrati"):  # non tradurre: parole accettate
            righe = [T("I numeri dell'Osservatore di Arkham:", "Issues of the Arkham Observer:")]
            for i, numero in enumerate(numeri, 1):
                data = giornale.data_estesa(datetime.date.fromisoformat(numero["data"]))
                primo = numero["articoli"][0]["titolo"][lingua]
                righe.append(T("  |w{i:>2}|n  {data} - {titolo}", "  |w{i:>2}|n  {data} - {titolo}").format(
                    i=i, data=data, titolo=primo))
            righe.append(T("Per leggerne uno: |wNOTIZIE <numero>|n.", "To read one: |wNEWS <number>|n."))
            caller.msg(unisci("\n", righe))
            return
        posto = 1
        if parola:
            if not parola.isdigit() or not 1 <= int(parola) <= len(numeri):
                caller.msg(T("Non c'e' un numero cosi'. |wNOTIZIE ELENCO|n mostra gli arretrati.",
                             "There is no such issue. |wNEWS LIST|n shows the back issues."))
                return
            posto = int(parola)
        numero = numeri[posto - 1]
        caller.msg(giornale.impagina(numero, lingua))
        if posto == 1:
            caller.db.giornale_letto = numero["data"]
