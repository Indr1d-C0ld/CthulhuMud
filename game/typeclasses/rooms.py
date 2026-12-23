"""
Room

Rooms are simple containers that has no location of their own.

"""

from evennia.objects.objects import DefaultRoom

from .objects import ObjectParent


class Room(ObjectParent, DefaultRoom):
    """
    Rooms are like any Object, except their location is None
    (which is default). They also use basetype_setup() to
    add locks so they cannot be puppeted or picked up.
    (to change that, use at_object_creation instead)

    See mygame/typeclasses/objects.py for a list of
    properties and methods available on all Objects.
    """

    def return_appearance(self, looker, **kwargs):
        """Fase K, sedicesima tornata: se chi guarda non riesce a vedere
        al buio (world/illuminazione.py), la stanza mostra solo un
        messaggio di buio invece della normale descrizione/contenuto/
        uscite - stesso comportamento della fonte (guides_advice.txt:
        "The room is dark..."). Semplificazione dichiarata: questo
        blocca solo LOOK/EXAMINE senza argomenti (il bersaglio qui e'
        sempre la stanza); guardare un oggetto o un personaggio
        specifico per nome resta possibile anche al buio, coerente con
        la stessa scelta di non-esaustivita' gia' fatta per cieco/muto
        (vedi world/effetti.py)."""
        from world.illuminazione import si_vede

        if hasattr(looker, "location") and looker.location is self and not si_vede(looker):
            from world.lingua import T

            return T("E' troppo buio per vedere qualcosa.", "It is too dark to see anything.")
        return super().return_appearance(looker, **kwargs)

    def get_display_desc(self, looker, **kwargs):
        """La descrizione, e all'aperto una riga sul tempo che fa e sulla
        luna (mondo vivo, 23 dicembre 2026: vedi world/meteo.py)."""
        from world.colori import AMBIENTE, RESET
        from world.lingua import lingua_di, rendi
        from world.meteo import scena

        desc = super().get_display_desc(looker, **kwargs)
        riga = scena(self)
        if riga is None:
            return desc
        return f"{desc}\n{AMBIENTE}{rendi(riga, lingua_di(looker))}{RESET}"

    def get_display_characters(self, looker, **kwargs):
        """I presenti, e in fondo chi vede solo la mente di chi guarda
        (mondo vivo, 23 dicembre 2026: vedi world/allucinazioni.py). Senza
        una presenza, e' quello di Evennia."""
        from world.allucinazioni import presenza_di

        presenza = presenza_di(looker, self)
        if presenza is None:
            return super().get_display_characters(looker, **kwargs)
        from django.utils.translation import gettext as _
        from evennia.utils.utils import iter_to_str

        from world.lingua import lingua_di

        presenti = self.filter_visible(self.contents_get(content_type="character"), looker, **kwargs)
        nomi = [p.get_display_name(looker, **kwargs) for p in presenti] + [presenza["nome"].per(lingua_di(looker))]
        return f"|w{_('Characters')}:|n {iter_to_str(nomi, endsep=_(', and'))}"  # non tradurre: msgid di Evennia

    def get_display_exits(self, looker, **kwargs):
        """L'elenco delle uscite segna le porte chiuse (decisione
        dell'utente del 22 dicembre 2026, CMB-31): vedi
        typeclasses/exits.py:Exit.get_display_name."""
        return super().get_display_exits(looker, elenco_uscite=True, **kwargs)

    def at_object_receive(self, obj, source_location, **kwargs):
        """NPC ostili con db.attacca_a_vista (vedi world/mostri.py,
        Fase G/H) attaccano un personaggio giocante non appena entra
        nella stanza - una scelta di design esplicita (nessuna fonte
        originale descrive la logica esatta di aggro), coerente con la
        convenzione classica dei MUD derivati da Diku. Il livello del
        personaggio e' comunque rispettato: confermato dalla fonte
        (immhelp_flags.txt, flag AGGRESSIVE) che un mob del genere "will
        attack everyone who's not very superior in level" - vedi
        world.mostri.MARGINE_AGGRESSIONE."""
        super().at_object_receive(obj, source_location, **kwargs)
        if not obj.is_typeclass("typeclasses.characters.Character", exact=False):
            return
        from world.mostri import tenta_aggro

        # Fase K, nona tornata: RECRUIT e' passivo, "works automatically"
        # (helps/recruit.txt) - controllato qui, la stessa sede gia' usata
        # per l'aggro, ogni volta che un personaggio entra in una stanza.
        from world.seguaci import tenta_recruit
        tenta_recruit(obj)

        # world.mostri.tenta_aggro centralizza sia il caso AGGRESSIVE
        # (immhelp_flags.txt) sia il caso guardia/criminale
        # (helps/criminal.txt), gia' descritti nel modulo condiviso.
        # Gli invasori del sabato si misurano su chi arriva, finche' nessuno
        # li ha toccati (world/invasione.py).
        if any(o.db.invasore for o in self.contents):
            from world.invasione import adatta
            adatta()
        for npc in self.contents:
            if npc is obj:
                continue
            tenta_aggro(npc, obj)

    def at_object_leave(self, moved_obj, target_location, move_type="move", **kwargs):
        """HUNTER/TRACKER (world.mostri.tenta_inseguimento) esteso a
        QUALUNQUE uscita di un personaggio dalla stanza, non solo alla
        fuga esplicita col comando FLEE - vedi la funzione condivisa per
        il dettaglio del gap trovato in audit (Fase K, pre-release) e
        della scelta di scope (inseguimento a un salto per volta, non
        teletrasporto)."""
        super().at_object_leave(moved_obj, target_location, move_type=move_type, **kwargs)
        if self.db.caso_harlow == "caso_camera":
            from world.caso_harlow import lascia_la_camera
            lascia_la_camera(moved_obj, self)
        if not target_location or not moved_obj.is_typeclass("typeclasses.characters.Character", exact=False):
            return
        # Analisi del 13 dicembre 2026: l'inseguimento scattava per
        # QUALUNQUE spostamento, anche respawn, recall, teletrasporto e
        # sogno, e il cacciatore si materializzava accanto alla vittima in
        # capo al mondo. Si insegue solo dove si puo' arrivare a piedi da
        # qui: un'uscita aperta che porta proprio a quella destinazione.
        # E' un criterio sulla geografia, non sul tipo di movimento:
        # tiene anche per FLEE e per il vagare della follia, che usano
        # move_to() senza dichiarare un move_type.
        if not any(
            uscita.destination == target_location and not uscita.db.chiusa
            for uscita in self.exits
        ):
            return
        from world.mostri import tenta_inseguimento

        for cacciatore in list(self.contents):
            tenta_inseguimento(cacciatore, moved_obj, target_location)
