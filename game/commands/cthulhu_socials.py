"""
Comandi social (Fase G, undicesima tornata, esteso in Fase J): un
comando per ogni voce di world/socials.py, generato dinamicamente,
piu' CmdGender per impostare il genere usato nei messaggi in terza
persona.

I social con "vietato_newbie": True (categoria "sessuale" della fonte:
"their use is slightly restricted in that newbies cannot use them") non
sono utilizzabili da chi ha ancora una professione newbie attiva.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T
from world.socials import SOCIALS, esegui_social
from world.socials_italiano import ALIAS_SOCIAL


def _e_newbie(personaggio):
    from world.professions_newbie import NEWBIE_PROFESSIONS

    return (personaggio.db.active_profession or None) in NEWBIE_PROFESSIONS


def _crea_comando_social(social_id):
    """Fabbrica di comandi: una classe MuxCommand per ogni social."""

    class CmdSocialGenerico(MuxCommand):
        # Il nome italiano si aggiunge come alias: quello inglese resta
        # valido. func() cerca in SOCIALS con self.key, che e' sempre la
        # chiave inglese qualunque nome sia stato digitato.
        _it = ALIAS_SOCIAL.get(social_id)
        __doc__ = (  # non tradurre: l'aiuto inglese e' help_en
            f"emote sociale: {_it or social_id}\n\nUso:\n  "  # non tradurre
            f"{_it or social_id} [bersaglio]"
            + (f"\n  {social_id} [bersaglio]   (nome originale)" if _it else "")  # non tradurre
        )
        help_en = (
            f"social emote: {social_id}\n\nUsage:\n  "
            f"{social_id} [target]"
            + (f"\n  {_it} [target]   (Italian name)" if _it else "")
        )
        key = social_id
        aliases = [_it] if _it else []
        locks = "cmd:all()"

        def func(self):
            caller = self.caller
            dati = SOCIALS.get(self.key, {})
            if dati.get("vietato_newbie") and _e_newbie(caller):
                caller.msg(T("{comando} non e' disponibile per i personaggi newbie.",
                             "{comando} is not available to newbie characters.").format(
                    comando=self.key.upper()))
                return
            bersaglio = None
            if self.args:
                trovato = caller.search(self.args.strip(), quiet=True)
                bersaglio = trovato[0] if trovato else None
                if not bersaglio:
                    caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(
                        nome=self.args.strip()))
                    return
            ok, messaggio = esegui_social(caller, self.key, bersaglio)
            if not ok:
                caller.msg(messaggio)

    CmdSocialGenerico.__name__ = f"CmdSocial_{social_id}"
    return CmdSocialGenerico


COMANDI_SOCIAL = [_crea_comando_social(social_id) for social_id in SOCIALS]


class CmdGender(MuxCommand):
    """
    imposta il genere usato nei messaggi in terza persona

    Uso:
      gender m
      gender f
    """

    help_en = """
    set the gender used in third-person messages

    Usage:
      gender m
      gender f
    """

    key = "gender"
    aliases = ["genere"]
    locks = "cmd:all()"

    def func(self):
        arg = self.args.strip().lower() if self.args else ""
        if arg not in ("m", "f"):
            caller_genere = self.caller.db.genere or "m"
            self.msg(T("Genere attuale: {genere}. Uso: gender m|f",
                       "Current gender: {genere}. Usage: gender m|f").format(genere=caller_genere))
            return
        self.caller.db.genere = arg
        self.msg(T("Genere impostato a '{genere}'.", "Gender set to '{genere}'.").format(genere=arg))
