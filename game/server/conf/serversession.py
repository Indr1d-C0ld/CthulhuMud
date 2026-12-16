"""
ServerSession

The serversession is the Server-side in-memory representation of a
user connecting to the game.  Evennia manages one Session per
connection to the game. So a user logged into the game with multiple
clients (if Evennia is configured to allow that) will have multiple
sessions tied to one Account object. All communication between Evennia
and the real-world user goes through the Session(s) associated with that user.

It should be noted that modifying the Session object is not usually
necessary except for the most custom and exotic designs - and even
then it might be enough to just add custom session-level commands to
the SessionCmdSet instead.

This module is not normally called. To tell Evennia to use the class
in this module instead of the default one, add the following to your
settings file:

    SERVER_SESSION_CLASS = "server.conf.serversession.ServerSession"

"""

from evennia.server.serversession import ServerSession as BaseServerSession


class ServerSession(BaseServerSession):
    """
    This class represents a player's session and is a template for
    individual protocols to communicate with Evennia.

    Each account gets one or more sessions assigned to them whenever they connect
    to the game server. All communication between game and account goes
    through their session(s).
    """

    def data_in(self, **kwargs):
        """Le due lingue (world/lingua.py): ogni ingresso dal client (il
        testo dei comandi, ma anche il login via GMCP, le altre funzioni
        OOB e il client web) gira nella lingua di chi lo manda, e alla
        fine la lingua attiva torna quella di prima (l'italiano).

        Audit del 15 dicembre 2026 (LIN-1): solo l'inputfunc `text`
        impostava e ripristinava la lingua; dopo un `Core.Login` via GMCP
        la lingua del giocatore restava attiva per tutti."""
        from world.lingua import con_lingua, lingua_di

        with con_lingua(lingua_di(self)):
            return super().data_in(**kwargs)

    def data_out(self, **kwargs):
        """Le due lingue (world/lingua.py): ogni Testo bilingue che arriva
        fin qui esce nella lingua di chi sta dall'altra parte di questa
        sessione. E' l'ultimo punto prima del client: da qui passano i
        messaggi di oggetti, personaggi, account e sessioni."""
        from world.lingua import contiene_testo, lingua_di, nel_testo

        if any(contiene_testo(v) for v in kwargs.values()):
            lingua = lingua_di(self)
            kwargs = {k: nel_testo(v, lingua) for k, v in kwargs.items()}
        return super().data_out(**kwargs)
