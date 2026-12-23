"""
Lancio degli incantesimi (M5). Vedi world/spells.py per il registro e la
nota sulle formule non documentate dal sito originale.

Nota sugli script di stato: quando un incantesimo curativo annulla una
condizione (veleno, malattia, maledizione, invisibilita'...) il relativo
script va rimosso con `.delete()` e MAI con `.stop()`. In Evennia 6.1
`.stop()` disattiva lo script ma ne lascia la riga nel database: prima
dell'audit qui c'erano nove `.stop()`, e ogni cura lanciata in partita
lasciava dietro di se' una riga morta. Stessa regola gia' documentata in
world/effetti.py e world/sottorazze.py.

Requisiti per lanciare (Dossier Miskatonic §4, Newbie School):
  1. skill "spell_casting" > 0
  2. skill specifica dell'incantesimo > 0
  3. mana sufficiente (il costo base scala in giu' con la skill, vedi
     _costo_effettivo)
Il successo dipende dalla media delle due skill (piu' un piccolo
contributo di Maestria negli Incantesimi); il mana si consuma anche in
caso di fallimento o interruzione (scelta di design, come da
convenzione DikuMUD).

Fase K, ventitreesima tornata - meccanica di lancio non istantanea
(confermata da helps/spell_casting.txt, mai implementata prima d'ora
nonostante fosse gia' descritta verbatim in world/skills.py alla voce
"spell_casting"): lanciare un incantesimo ora richiede TEMPO_LANCIO_SECONDI
di "canalizzazione" (db.incantesimo_in_corso) prima che l'effetto si
risolva davvero. Durante questo intervallo:
  - STAND interrompe il lancio (vedi world/posizione.py:tenta_stand);
  - cambiare stanza lo interrompe (vedi typeclasses/living.py:at_after_move);
  - subire un colpo in combattimento puo' interromperlo (vedi
    typeclasses/living.py:subisci_danno - probabilita' dichiarata,
    nessuna formula nella fonte).
Un'interruzione ha una probabilita' (anch'essa dichiarata) di lasciare
il lanciatore "affaticato" (stato temporaneo, curabile anzitempo con
l'incantesimo Ristoro - vedi _effetto_refresh). Da non confondere con
l'incantesimo offensivo "fatigue" (_effetto_fatigue), che indebolisce
un NEMICO drenandogli movimento e Forza: due meccaniche diverse che
condividono solo il nome italiano.

Tiro salvezza del bersaglio (confermato da helps/spell_casting.txt: "the
target character will usually make a saving roll... and the effectiveness
... will be modified accordingly"): applicato solo agli incantesimi
marcati "ostile": True in world/spells.py (bersaglio non consenziente).
Semplificazione dichiarata: qui il salvataggio e' un tutto-o-niente
(resiste = nessun effetto) invece di una riduzione percentuale continua
dell'efficacia - ritoccare l'entita' esatta del danno/durata avrebbe
richiesto aggiungere un parametro a tutte le ~235 funzioni _effetto_*,
sproporzionato rispetto al guadagno di fedelta'.

Costo in sanity per certi incantesimi (Fase K, venticinquesima tornata,
audit del sistema di sanity - confermato da helps/sanity.txt: "casting
certain spells decreases it"): la fonte non elenca quali. Qui si e'
scelto di farlo costare alle famiglie di incantesimi piu' esplicitamente
legate a conoscenza proibita/orrore cosmico nel registro (vedi
FAMIGLIE_MAGIA_PROIBITA) - una scelta di design dichiarata, a livello di
FAMIGLIA (skill_richiesta) e non di singolo incantesimo, diversamente
dal tag "ostile" che e' per singolo incantesimo. Costa alla sola
CANALIZZAZIONE (fase 1, insieme al mana), non al successo dell'effetto -
stessa logica del mana speso anche in caso di fallimento/interruzione.
"""

import random

from world.spells import SPELLS, nome_incantesimo
from world.skills import nome_skill
from world.colori import ORRORE_MAGIA, DREAMLANDS, PERICOLO, RESET
from world.lingua import T, N, Testo, unisci, attributo_T, imposta_bilingue, imposta_inglese, nome_per


# Le due lingue (TRADUZIONE.md): gli effetti degli incantesimi si
# risolvono dentro un delay, fuori dal comando, dove la lingua attiva e'
# l'italiano. I messaggi devono quindi arrivare ai destinatari come T
# bilingui, e i colori si aggiungono con + (che lascia il T bilingue)
# invece che con la f-string di world.colori.colora (che lo appiattisce).
def magia(testo):
    return ORRORE_MAGIA + testo + RESET


orrore = magia


def onirico(testo):
    return DREAMLANDS + testo + RESET


def pericolo(testo):
    return PERICOLO + testo + RESET


def _annuncia(caster, testo, exclude=None, **nomi):
    """Un messaggio (T) a tutta la stanza del lanciatore, colorato come
    la magia. I segnaposto in `nomi` sono oggetti (ognuno vede il nome
    nella sua lingua, come in msg_contents con mapping) o valori."""
    caster.location.msg_contents(magia(testo), exclude=exclude, mapping=nomi)


# I marchi elementali di Marchiatura (Brand): la chiave italiana e' cio'
# che si salva in db.marchio, il T e' cio' che si mostra.
MARCHI = {
    "Fiamma": T("Fiamma", "Flame"),
    "Gelo": T("Gelo", "Frost"),
    "Acido": T("Acido", "Acid"),
    "Fulmine": T("Fulmine", "Lightning"),
}


def nome_marchio(marchio):
    """Il marchio di un'arma (db.marchio) come T bilingue, per mostrarlo."""
    return MARCHI.get(marchio, marchio)


def _crea(typeclass, nome, location=None, **kwargs):
    """create_object per gli oggetti, le creature e i varchi che nascono
    da un incantesimo: `nome` e' un T bilingue (o una str). La chiave resta
    l'italiano, il nome inglese va in db.nome_en e negli alias
    (TRADUZIONE.md 3.4)."""
    from evennia.utils import create
    chiave = nome.per("it") if isinstance(nome, Testo) else nome
    oggetto = create.create_object(typeclass, key=chiave, location=location, **kwargs)
    if isinstance(nome, Testo):
        imposta_inglese(oggetto, nome=nome.per("en"))
    return oggetto

TEMPO_LANCIO_SECONDI = 2
PROBABILITA_INTERRUZIONE_COMBATTIMENTO = 40
PROBABILITA_AFFATICAMENTO_SU_INTERRUZIONE = 50
DURATA_AFFATICAMENTO_SECONDI = 60
RIDUZIONE_MANA_MASSIMA = 0.5  # -50% al costo base con skill specifica 100+
BONUS_RITUALE_PER_MEMBRO = 5  # % successo extra per alleato con Maestria nei Rituali in stanza

FAMIGLIE_MAGIA_PROIBITA = {
    "necromancy", "elder_magic", "chaos_magic",
    "way_of_the_conjurer", "voodoo", "divine_magic",
}
COSTO_SANITA_MAGIA_PROIBITA = (1, 3)


def _costo_sanita_proibita(spell):
    if spell["skill_richiesta"] in FAMIGLIE_MAGIA_PROIBITA:
        return random.randint(*COSTO_SANITA_MAGIA_PROIBITA)
    return 0


def _costo_effettivo(caster, spell):
    """Il costo in mana scende con la skill specifica dell'incantesimo
    (confermato dalla fonte), fino a RIDUZIONE_MANA_MASSIMA a rating 100+.
    Nessuna formula pubblicata: proporzione lineare scelta per coerenza
    con le altre formule non documentate del progetto."""
    rating_specifico = caster.skill_rating(spell["skill_richiesta"])
    riduzione = min(rating_specifico, 100) / 100 * RIDUZIONE_MANA_MASSIMA
    return max(1, round(spell["costo_mana"] * (1 - riduzione)))


def _bonus_rituale(caster):
    """RITUAL (helps/ritual_mastery.txt): piu' potente lanciato in GROUP
    con altri possessori di Maestria nei Rituali, tanto piu' quanti sono.
    Nessuna formula nella fonte: qui e' un bonus percentuale al successo,
    +BONUS_RITUALE_PER_MEMBRO per ogni alleato con la skill presente
    nella stanza - stessa scelta di design di world/gruppo.py:
    bonus_gruppo_colpire (bonus fisso per membro, niente di piu' fine)."""
    from world.gruppo import membri_gruppo
    alleati = [
        m for m in membri_gruppo(caster)
        if m is not caster and m.location == caster.location and m.skill_rating("ritual_mastery") > 0
    ]
    return BONUS_RITUALE_PER_MEMBRO * len(alleati)


def tiro_salvezza(bersaglio, caster, spell_id):
    """Tiro salvezza opposto (stessa filosofia generale dei controlli di
    skill descritta da helps/skills.txt: "an open-ended d100 roll... is
    compared to... a skill roll made by your opponent"). Il bersaglio usa
    Autodisciplina (gia' descritta in world/skills.py come fonte di
    "resistenza alla magia", mai agganciata a nulla finora) piu' meta'
    della Saggezza; il lanciatore usa la stessa media di skill che decide
    il successo del lancio. True se il bersaglio resiste.

    Difetto corretto in audit: qui si leggeva `bersaglio.db.wis`, un
    attributo che nessuno scrive mai - gli attributi del personaggio
    stanno in `attributes.get("stat_<nome>", category="cthulhu")` e si
    leggono con valore_attributo(). Il risultato era che la Saggezza
    valeva sempre 10 per chiunque: un personaggio con Saggezza 18
    resisteva alla magia esattamente come uno con Saggezza 3, e la meta'
    "Saggezza" del tiro salvezza descritta qui sopra non esisteva.
    Il ripiego a 10 resta per i bersagli privi del metodo (gli NPC non
    hanno attributi tirati), come gia' si fa in typeclasses/living.py."""
    spell = SPELLS[spell_id]
    rating_lanciatore = (caster.skill_rating("spell_casting") + caster.skill_rating(spell["skill_richiesta"])) / 2
    tiro_lanciatore = random.uniform(0, 100) + rating_lanciatore
    saggezza = (bersaglio.valore_attributo("wis")
                if hasattr(bersaglio, "valore_attributo") else 10)
    # Audit del 15 dicembre 2026 (MAG-1): un oggetto, un cadavere o
    # un'uscita non hanno skill_rating, e il tiro andava in errore dentro il
    # delay (mana perso, nessun messaggio). lancia_incantesimo ora li
    # rifiuta prima; questo e' l'ultimo argine.
    skill_rating = getattr(bersaglio, "skill_rating", None)
    autodisciplina = skill_rating("self_discipline") if callable(skill_rating) else 0
    tiro_bersaglio = (
        random.uniform(0, 100)
        + autodisciplina
        + saggezza / 2
    )
    return tiro_bersaglio > tiro_lanciatore


def lancia_incantesimo(caster, spell_id, bersaglio=None, testo=None, rituale=False):
    """Avvia il lancio (fase 1): valida i requisiti, addebita il mana e
    programma la risoluzione dopo TEMPO_LANCIO_SECONDI. Ritorna
    (ok: bool, messaggio_per_il_caster: str|None)."""
    spell = SPELLS.get(spell_id)
    if not spell:
        return False, T("Incantesimo sconosciuto.", "Unknown spell.")

    if caster.db.incantesimo_in_corso:
        return False, T("Stai gia' lanciando un incantesimo.", "You are already casting a spell.")

    if caster.skill_rating("spell_casting") <= 0:
        return False, T("Non conosci l'arte del Lancio degli Incantesimi.", "You do not know the art of Spell Casting.")

    skill_id = spell["skill_richiesta"]
    rating_specifico = caster.skill_rating(skill_id)
    if rating_specifico <= 0:
        return False, T("Non conosci ancora {skill}.", "You do not know {skill} yet.").format(skill=nome_skill(skill_id))

    if rituale and caster.skill_rating("ritual_mastery") <= 0:
        return False, T("Non conosci la Maestria nei Rituali.", "You do not know Ritual Mastery.")

    if spell.get("bersaglio_richiesto") and not bersaglio:
        return False, T("Questo incantesimo richiede un bersaglio.", "This spell requires a target.")
    if spell.get("richiede_testo") and not testo:
        return False, T("Questo incantesimo richiede un'indicazione (es. una direzione).",
                        "This spell requires something more (e.g. a direction).")
    # Gli incantesimi che lavorano su un oggetto (e che possono
    # distruggerlo) non devono mai colpire un essere vivente: vedi il
    # difetto documentato in _rischio_distrugge_oggetto. Il controllo sta
    # qui, prima di scalare il mana, cosi' chi sbaglia bersaglio non paga
    # un lancio andato a vuoto.
    if spell.get("solo_oggetti") and not e_oggetto_inanimato(bersaglio):
        return False, T("Questo incantesimo agisce solo sugli oggetti: indica quale.",
                        "This spell works only on objects: name one.")
    # Gli NPC di servizio (NPC.intoccabile) non possono essere bersaglio di incantesimi
    # altrui, qualunque sia l'effetto. Non basta escludere gli ostili: anche
    # Ammaliare (li trasforma in seguaci e li porta via dalla bottega),
    # Teletrasporto ed Evocazione (li spostano altrove) svuoterebbero un
    # negozio senza fare un solo punto di danno.
    from world.pk import e_intoccabile, messaggio_intoccabile
    if bersaglio is not None and bersaglio is not caster and e_intoccabile(bersaglio):
        return False, messaggio_intoccabile(bersaglio)
    # Analisi del 13 dicembre 2026: gli incantesimi ostili non
    # consultavano le regole sulle uccisioni fra giocatori (world/pk.py),
    # che valevano solo per KILL e MURDER.
    # Audit del 15 dicembre 2026 (MAG-1): un incantesimo ostile su un
    # oggetto, un cadavere o un'uscita andava in errore nel tiro salvezza,
    # dopo aver scalato il mana. Gli incantesimi ostili colpiscono o
    # spostano un essere: si rifiutano qui, prima di pagare.
    if spell.get("ostile") and bersaglio is not None and not getattr(bersaglio, "vivo", False):
        return False, T("{nome} non e' un essere vivente: questo incantesimo non ha presa.",
                        "{nome} is not a living being: this spell finds no hold.").format(nome=N(bersaglio))
    if spell.get("ostile"):
        from world.pk import puo_aggredire
        ok, messaggio = puo_aggredire(caster, bersaglio)
        if not ok:
            return False, messaggio
    # Ammaliare rende il bersaglio un seguace comandabile con ORDER, che
    # esegue qualunque comando: su un altro giocatore significava fargli
    # consegnare l'inventario o portarlo dove si voleva. Come gia' per
    # VAMPIRE MESMERIZE, vale solo sulle creature non giocanti.
    if spell_id == "charm_person" and bersaglio is not None and \
            bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
        return False, T("Ammaliare funziona solo sulle creature non giocanti, mai su un altro giocatore.",
                        "Charm Person works only on non-player creatures, never on another player.")
    if spell_id == "charm_person" and bersaglio is not None and bersaglio not in _ammaliati_di(caster) \
            and len(_ammaliati_di(caster)) >= MASSIMO_AMMALIATI:
        return False, _messaggio_troppi_ammaliati()
    if spell_id == "wolfbite":
        rifiuto = _rifiuto_morso_di_lupo(caster, bersaglio)
        if rifiuto:
            return False, rifiuto
    # Audit del 15 dicembre 2026 (MAG-10): le stanze private e fuori portata
    # si rifiutano prima di pagare il mana (l'effetto ricontrolla, perche'
    # nel tempo di lancio ci si puo' spostare).
    if spell_id in ("psychic_anchor", "material_anchor") and _ancoraggio_vietato(caster.location, caster):
        return False, NON_ANCORABILE
    if spell_id in ("portal", "divine_portal"):
        rifiuto = _rifiuto_portale(caster)
        if rifiuto:
            return False, rifiuto
    if spell_id == "gate" and bersaglio is not None and _arrivo_vietato(_stanza_di(bersaglio), caster.location):
        return False, NON_RAGGIUNGIBILE
    if spell_id in ("summon", "summon_old") and bersaglio is not None \
            and _arrivo_vietato(caster.location, getattr(bersaglio, "location", None)):
        return False, T("{bersaglio} non puo' essere richiamato/a fin qui.",
                        "{bersaglio} cannot be summoned all the way here.").format(bersaglio=N(bersaglio))

    costo = _costo_effettivo(caster, spell)
    if (caster.db.mana or 0) < costo:
        return False, T("Non hai abbastanza mana.", "You do not have enough mana.")
    caster.db.mana -= costo

    costo_sanita = _costo_sanita_proibita(spell)
    if costo_sanita and caster.db.sanity is not None:
        caster.db.sanity = max(0, (caster.db.sanity or 0) - costo_sanita)
        caster.msg(
            magia(
                T("Il solo canalizzare {incantesimo} ti scuote nel profondo "
                  "(-{costo} sanity).",
                  "Merely channeling {incantesimo} shakes you to your core "
                  "(-{costo} sanity).").format(incantesimo=nome_incantesimo(spell_id), costo=costo_sanita)
            )
        )

    caster.db.incantesimo_in_corso = {
        "spell_id": spell_id, "bersaglio": bersaglio, "testo": testo, "rituale": rituale,
    }
    if rituale:
        messaggio = T("{attore} comincia un rituale per lanciare {incantesimo}.",
                      "{attore} begins a ritual to cast {incantesimo}.")
    else:
        messaggio = T("{attore} comincia a lanciare {incantesimo}.",
                      "{attore} begins to cast {incantesimo}.")
    _annuncia(caster, messaggio, attore=caster, incantesimo=nome_incantesimo(spell_id))

    from evennia.utils import delay
    delay(TEMPO_LANCIO_SECONDI, _completa_lancio, caster)
    return True, None


def _segnala_errore(dove, destinatario=None):
    """Audit del 15 dicembre 2026 (MAG-20): un'eccezione dentro una
    callback di delay() finiva nel log solo quando Twisted raccoglieva il
    Deferred (spesso al reload successivo), e il giocatore non sapeva
    nulla. Qui l'errore si scrive subito, con il traceback, e chi ha
    lanciato riceve un messaggio."""
    from evennia.utils import logger
    logger.log_trace(f"magia: errore in {dove}")  # non tradurre
    if destinatario is not None and getattr(destinatario, "pk", None):
        try:
            destinatario.msg(T("L'energia dell'incantesimo si disperde in modo imprevisto: "
                               "qualcosa non ha funzionato.",
                               "The energy of the spell scatters unexpectedly: something went wrong."))
        except Exception:
            pass


def _togli_lancio_in_corso(caster):
    """Audit del 15 dicembre 2026 (MAG-20): a fine lancio l'attributo
    veniva messo a None e restava nel database, e all'avvio
    at_server_start lo contava fra le «azioni rimaste in corso»."""
    if caster.attributes.has("incantesimo_in_corso"):
        caster.attributes.remove("incantesimo_in_corso")


def _completa_lancio(caster):
    """Fase 2, eseguita dopo TEMPO_LANCIO_SECONDI: se il lancio non e'
    stato interrotto nel frattempo (db.incantesimo_in_corso tolto da
    interrompi_lancio), risolve successo/fallimento e l'eventuale tiro
    salvezza del bersaglio. Gli errori si registrano subito (MAG-20)."""
    try:
        _risolvi_lancio(caster)
    except Exception:
        _segnala_errore(f"_completa_lancio({getattr(caster, 'key', caster)!r})", caster)  # non tradurre


def _risolvi_lancio(caster):
    # il lanciatore puo' essere stato cancellato durante la canalizzazione
    # (morte in PERMAPK): la callback programmata arriva comunque
    if not caster.pk:
        return
    dati = caster.db.incantesimo_in_corso
    if not dati:
        return
    _togli_lancio_in_corso(caster)
    # Audit del 15 dicembre 2026 (MAG-15): chi esce dal gioco durante la
    # canalizzazione resta senza stanza (location None) e l'effetto andava
    # in errore. Come cambiare stanza, uscire interrompe il lancio; il mana
    # resta speso, come per ogni interruzione.
    if caster.location is None or (
            caster.is_typeclass("typeclasses.characters.Character", exact=False)
            and not caster.sessions.count()):
        return
    spell_id, bersaglio, testo = dati["spell_id"], dati["bersaglio"], dati["testo"]
    spell = SPELLS[spell_id]
    if bersaglio is not None and not bersaglio.pk:
        caster.msg(T("Il bersaglio non e' piu' disponibile.", "Your target is no longer available."))
        return
    # Il bersaglio puo' essersi allontanato durante la canalizzazione.
    # Prima dell'audit totale l'incantesimo lo raggiungeva comunque,
    # ovunque fosse andato: si poteva finire con un dardo di fuoco chi era
    # gia' fuggito in un'altra stanza. Se ne va il LANCIATORE il lancio si
    # interrompe (at_post_move, confermato dalla fonte); qui si applica la
    # stessa logica al bersaglio. Fanno eccezione gli incantesimi che per
    # natura raggiungono bersagli lontani (evocazione, varco, teletrasporto
    # - lo stesso elenco con cui CAST decide di cercare in tutto il mondo),
    # e gli oggetti che il lanciatore porta con se'.
    if bersaglio is not None and bersaglio is not caster:
        from commands.cthulhu import _INCANTESIMI_BERSAGLIO_GLOBALE
        vicino = bersaglio.location in (caster.location, caster)
        if not vicino and spell_id not in _INCANTESIMI_BERSAGLIO_GLOBALE:
            caster.msg(magia(T("{nome} si e' allontanato/a: l'energia dell'incantesimo si disperde.",
                               "{nome} has moved away: the energy of the spell disperses.").format(nome=N(bersaglio))))
            return

    rating_casting = caster.skill_rating("spell_casting")
    rating_specifico = caster.skill_rating(spell["skill_richiesta"])
    rating_mastery = caster.skill_rating("spell_mastery")
    # world/sottorazze.py: LICH EMPOWER - "empowers all of your spells"
    # (Fase K, ventiseiesima tornata: prima un campo mai letto da nessuno).
    bonus_lich = caster.db.bonus_incantesimi or 0
    percentuale_successo = max(5, min(95, (rating_casting + rating_specifico) / 2 + rating_mastery / 10 + bonus_lich))
    if dati.get("rituale"):
        percentuale_successo = min(95, percentuale_successo + _bonus_rituale(caster))
    if random.uniform(0, 100) > percentuale_successo:
        _annuncia(caster, T("{attore} tenta di lanciare {incantesimo}, ma l'incantesimo fallisce.",
                            "{attore} tries to cast {incantesimo}, but the spell fails."),
                  attore=caster, incantesimo=nome_incantesimo(spell_id))
        return

    if spell.get("ostile") and bersaglio is not None and bersaglio is not caster:
        if tiro_salvezza(bersaglio, caster, spell_id):
            bersaglio.msg(magia(T("Resisti agli effetti di {incantesimo}!",
                                  "You resist the effects of {incantesimo}!").format(incantesimo=nome_incantesimo(spell_id))))
            caster.msg(magia(T("{nome} resiste al tuo incantesimo.",
                               "{nome} resists your spell.").format(nome=N(bersaglio))))
            return

    _esegui_effetto(spell_id, caster, bersaglio, testo)


def interrompi_lancio(caster, messaggio_caster=None):
    """Annulla un lancio in corso (STAND, cambio stanza, colpo subito in
    combattimento). Ritorna True se c'era davvero un lancio da annullare.
    Il mana speso non viene restituito (stessa convenzione del fallimento
    normale). Applica una possibilita' di affaticamento."""
    if not caster.db.incantesimo_in_corso:
        return False
    _togli_lancio_in_corso(caster)
    if messaggio_caster:
        caster.msg(messaggio_caster)
    if random.uniform(0, 100) <= PROBABILITA_AFFATICAMENTO_SU_INTERRUZIONE:
        from world.effetti import applica_stato
        applica_stato(caster, "affaticato", DURATA_AFFATICAMENTO_SECONDI,
                      T("Non sei piu' affaticato/a.", "You are no longer fatigued."))
        caster.msg(magia(T("L'interruzione ti lascia affaticato/a.", "The interruption leaves you fatigued.")))
    return True


def _esegui_effetto(spell_id, caster, bersaglio, testo):
    funzione = _EFFETTI.get(spell_id)
    if funzione:
        funzione(caster, bersaglio, testo)
    else:
        # Fase K, sesta tornata: tutti i 102 incantesimi registrati hanno
        # ormai una funzione in _EFFETTI - questo ramo resta solo come rete
        # di sicurezza per un futuro incantesimo aggiunto a world/spells.py
        # senza ancora una funzione dedicata (meglio un messaggio onesto
        # che un lancio silenzioso senza alcun effetto visibile).
        _annuncia(caster, T("{attore} lancia {incantesimo} con successo, ma la sua "
                            "meccanica completa non e' ancora stata implementata in questo porting.",
                            "{attore} successfully casts {incantesimo}, but its full mechanics "
                            "have not yet been implemented in this port."),
                  attore=caster, incantesimo=nome_incantesimo(spell_id))


def _effetto_cure_light(caster, bersaglio, testo):
    # vedi _ricarica: senza, curare un'entita' senza hp_max finiva in un
    # TypeError. E il messaggio riporta ora i punti davvero recuperati,
    # non il tiro di dado (a vita quasi piena non coincidono).
    cura = _ricarica(bersaglio, "hp", random.randint(4, 10))
    if cura is None:
        caster.msg(T("{nome} non e' qualcosa che si possa curare.",
                     "{nome} is not something that can be healed.").format(nome=N(bersaglio)))
        return
    if bersaglio is caster:
        _annuncia(caster, T("Una luce calda avvolge {attore}, che recupera {cura} HP.",
                            "A warm light envelops {attore}, who recovers {cura} HP."),
                  attore=caster, cura=cura)
    else:
        _annuncia(caster, T("{attore} lancia Cura Leggera su {bersaglio}, che recupera {cura} HP.",
                            "{attore} casts Cure Light on {bersaglio}, who recovers {cura} HP."),
                  attore=caster, bersaglio=bersaglio, cura=cura)


def _effetto_shocking_grasp(caster, bersaglio, testo):
    danno = random.randint(6, 14)
    # Audit del 15 dicembre 2026 (MAG-17): il danno annunciato e' quello vero
    _annuncia(caster, T("{attore} scarica un fulmine dalle dita su {bersaglio} per {danno} danni!",
                        "{attore} discharges lightning from their fingers into {bersaglio} for {danno} damage!"),
              attore=caster, bersaglio=bersaglio, danno=_danno_magico_effettivo(bersaglio, danno))
    morto = bersaglio.subisci_danno(danno, fisico=False)
    if morto:
        from world.combat import gestisci_morte
        gestisci_morte(bersaglio, caster)
    elif not bersaglio.db.combat_target:
        bersaglio.avvia_combattimento(caster)


def _effetto_bless(caster, bersaglio, testo):
    # Difetto trovato provandolo dal vivo (13 dicembre 2026): la versione
    # precedente sommava +15 a bonus_colpire e creava BlessExpireScript
    # solo "se non c'era gia'". Ma quello script, una volta scaduto, resta
    # nel database fermo e scripts.get() continua a trovarlo: dalla
    # seconda Benedizione in poi nessuno faceva piu' scadere il bonus, che
    # diventava permanente (e sopravviveva anche ai riavvii). Alla
    # scadenza, inoltre, azzerava bonus_colpire, cancellando anche gli
    # altri buff in corso sullo stesso campo.
    # Ora usa lo stesso meccanismo della Benedizione Oscura
    # (applica_buff_temporaneo): ripristina il valore precedente e
    # gestisce il rinnovo. Durata invariata: 60 secondi.
    applica_buff_temporaneo(bersaglio, "bonus_colpire", 15, 60,
                            T("L'effetto della Benedizione svanisce.", "The effect of Bless fades."))
    _annuncia(caster, T("{bersaglio} viene avvolto/a da una luce dorata: colpira' con piu' facilita'.",
                        "{bersaglio} is bathed in a golden light: they will strike more easily."),
              bersaglio=bersaglio)


def _effetto_detect_magic(caster, bersaglio, testo):
    caster.msg(T(
        "Ti concentri, ma per ora non percepisci nulla di magicamente significativo nei "
        "dintorni. (il sistema di oggetti magici arrivera' in una fase successiva)",
        "You concentrate, but for now you sense nothing magically significant nearby. "
        "(the magic item system will arrive in a later phase)"
    ))


def _effetto_mask_self(caster, bersaglio, testo):
    if caster.db.maschera:
        caster.db.maschera = None
        caster.db.maschera_en = None
        _annuncia(caster, T("L'illusione attorno a {attore} svanisce.",
                            "The illusion around {attore} fades."), attore=caster)
    else:
        imposta_bilingue(caster, "maschera", T("una figura incappucciata dai lineamenti indistinti",
                                               "a hooded figure with indistinct features"))
        _annuncia(caster, T("{attore} si avvolge in un'illusione che ne offusca l'aspetto.",
                            "{attore} wraps themselves in an illusion that blurs their appearance."),
                  attore=caster)


def _effetto_clairvoyance(caster, bersaglio, testo):
    stanza = caster.location
    uscita = None
    for e in stanza.exits:
        nomi = [e.key.lower()] + [a.lower() for a in e.aliases.all()]
        if testo.lower() in nomi:
            uscita = e
            break
    if not uscita:
        caster.msg(T("Non vedi nulla di particolare in quella direzione.",
                     "You see nothing in particular in that direction."))
        return
    dest = uscita.destination
    caster.msg(magia(T("Con la mente vedi: |w{luogo}|n\n{desc}",
                       "In your mind you see: |w{luogo}|n\n{desc}").format(
        luogo=N(dest), desc=attributo_T(dest, "desc") or "")))


######################################################################
# Fase K, sesta tornata: effetti meccanici reali per i 96 incantesimi
# che fino a questa tornata mostravano solo un messaggio di successo
# senza conseguenze (limite dichiarato dalla Fase G in poi). Nessuna
# formula qui e' pubblicata dalla fonte (stesso caso di tutto il resto
# del combattimento, vedi typeclasses/living.py): numeri scelti per
# coerenza di scala con gli incantesimi/skill gia' calibrati. Vedi
# world/effetti.py per i tre meccanismi generici riusati qui
# (modificatori temporanei, stati con scadenza, danno/cura periodici)
# e server/conf/lockfuncs.py per l'invisibilita' vera via lock.
######################################################################

from world.effetti import (
    applica_buff_temporaneo, applica_stato, rimuovi_stato, ha_stato,
    applica_danno_periodico, applica_cura_periodica, rendi_invisibile,
)


def _danno_magico_effettivo(bersaglio, danno):
    """Il danno magico che subisci_danno(fisico=False) togliera' davvero:
    stessa formula di typeclasses/living.py (resistenze magiche, con il
    tetto RIDUZIONE_MASSIMA). Serve ad annunciarlo prima di applicarlo."""
    from typeclasses.living import RIDUZIONE_MASSIMA
    riduzione = (bersaglio.db.riduzione_danno_magico_temp or 0) + (bersaglio.db.riduzione_danno_magico_temp2 or 0)
    riduzione = min(riduzione, RIDUZIONE_MASSIMA)
    if riduzione:
        return max(0, round(danno * (1 - riduzione)))
    return danno


def _infliggi_danno_magico(caster, bersaglio, danno, verbo):
    """Helper condiviso da tutti gli incantesimi d'attacco: applica la
    riduzione della classe armatura (fisica + scudi magici temporanei)
    e dell'eventuale Assorbimento Magico, poi gestisce morte/ingaggio -
    la stessa logica che _effetto_shocking_grasp gia' scriveva a mano,
    centralizzata per non ripeterla in 30 funzioni diverse."""
    # Gli NPC di servizio (NPC.intoccabile) non vengono toccati dagli incantesimi ad area:
    # ne' danno, ne' messaggio (che annuncerebbe un danno inesistente), ne'
    # soprattutto il contrattacco qui sotto, che li faceva entrare in
    # combattimento contro chi aveva lanciato.
    if getattr(bersaglio, "intoccabile", False):
        return 0
    from world.equipment import classe_armatura_totale
    riduzione = (classe_armatura_totale(bersaglio) + (bersaglio.db.bonus_ca_temp or 0)) // 4
    danno_finale = max(1, danno - riduzione)
    if ha_stato(bersaglio, "assorbe_magia"):
        danno_finale = max(1, danno_finale // 2)
    # Audit del 15 dicembre 2026 (MAG-17): la stanza leggeva il danno prima
    # delle resistenze magiche applicate da subisci_danno («per 3 danni» a
    # chi non perdeva nulla). Si annuncia il danno che arriva davvero.
    _annuncia(caster, T("{bersaglio} {verbo} per {danno} danni!", "{bersaglio} {verbo} for {danno} damage!"),
              bersaglio=bersaglio, verbo=verbo, danno=_danno_magico_effettivo(bersaglio, danno_finale))
    morto = bersaglio.subisci_danno(danno_finale, fisico=False)
    if morto:
        from world.combat import gestisci_morte
        gestisci_morte(bersaglio, caster)
    elif not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)
    return danno_finale


def _aggredibile_ad_area(caster, presente):
    """Vero se un incantesimo ad area puo' nuocere a `presente`.

    Analisi del 13 dicembre 2026: gli incantesimi ad area colpivano
    chiunque fosse nella stanza, newbie e protetti compresi, aggirando le
    regole sulle uccisioni fra giocatori (world/pk.py). Chi non si puo'
    aggredire viene semplicemente risparmiato, senza interrompere
    l'incantesimo per gli altri."""
    if presente is caster or not getattr(presente, "vivo", False):
        return False
    if getattr(presente, "intoccabile", False):
        return False
    from world.pk import puo_aggredire
    return puo_aggredire(caster, presente)[0]


def _danno_area(caster, danno_min, danno_max, verbo, includi_caster=False):
    """Colpisce tutti i presenti vivi nella stanza (Fulmine a Catena,
    Richiamo del Fulmine, Soffio di Gas, Terremoto)."""
    stanza = caster.location
    presenti = [o for o in list(stanza.contents) if getattr(o, "vivo", None) is not None]
    for bersaglio in presenti:
        if bersaglio is caster and not includi_caster:
            continue
        if not bersaglio.vivo:
            continue
        if bersaglio is not caster and not _aggredibile_ad_area(caster, bersaglio):
            continue
        danno = random.randint(danno_min, danno_max)
        _infliggi_danno_magico(caster, bersaglio, danno, verbo)


def _ricarica(obj, campo, quantita):
    """Aumenta db.<campo> di quantita, senza superare db.<campo>_max.

    Ritorna i punti effettivamente recuperati, oppure None se l'entita' non
    ha quella riserva. Gli NPC non hanno mana, movimento ne' sanita'
    massimi (nessuno dei 217 presenti nel mondo), e l'audit totale ha
    trovato sei incantesimi che facevano min(bersaglio.db.X_max, ...) senza
    tenerne conto: CAST REFRESH <npc> finiva in un TypeError. Un massimo
    assente vuol dire "questa riserva non esiste", non "zero"."""
    massimo = getattr(obj.db, f"{campo}_max", None)
    if massimo is None:
        return None
    prima = getattr(obj.db, campo) or 0
    dopo = min(massimo, prima + quantita)
    setattr(obj.db, campo, dopo)
    return dopo - prima


def _cura(caster, bersaglio, quantita, nome_incant):
    guarito = _ricarica(bersaglio, "hp", quantita)
    if guarito is None:
        caster.msg(T("{nome} non e' qualcosa che si possa curare.",
                     "{nome} is not something that can be healed.").format(nome=N(bersaglio)))
        return
    if bersaglio is caster:
        _annuncia(caster, T("Una luce calda avvolge {attore}, che recupera {cura} HP.",
                            "A warm light envelops {attore}, who recovers {cura} HP."),
                  attore=caster, cura=guarito)
    else:
        _annuncia(caster, T("{attore} lancia {incantesimo} su {bersaglio}, che recupera {cura} HP.",
                            "{attore} casts {incantesimo} on {bersaglio}, who recovers {cura} HP."),
                  attore=caster, incantesimo=nome_incant, bersaglio=bersaglio, cura=guarito)


def _cura_area(caster, quantita_min, quantita_max, nome_incant):
    """Cura tutti i presenti nella stanza tranne i nemici diretti del
    lanciatore - una euristica piu' ampia del solo gruppo (world/gruppo.py,
    Fase K tredicesima tornata), scelta perche' la fonte non limita
    esplicitamente le cure d'area ai soli compagni di gruppo."""
    stanza = caster.location
    for bersaglio in list(stanza.contents):
        if not getattr(bersaglio, "vivo", None):
            continue
        if bersaglio is caster.db.combat_target or bersaglio.db.combat_target is caster:
            continue
        _cura(caster, bersaglio, random.randint(quantita_min, quantita_max), nome_incant)


# --- incantesimi d'attacco, bersaglio singolo -----------------------

def _effetto_acid_blast(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(15, 25), T("viene ustionato/a da un getto d'acido",
                                                                        "is scorched by a jet of acid"))


def _effetto_acid_breath(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(18, 26), T("viene investito/a da un soffio d'acido",
                                                                        "is engulfed by a breath of acid"))


def _effetto_burning_hands(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(10, 18), T("viene avvolto/a da una vampata di fiamme",
                                                                        "is wreathed in a blast of flame"))


def _effetto_cause_light(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(5, 10), T("viene colpito/a da una fitta di dolore",
                                                                       "is struck by a stab of pain"))


def _effetto_cause_serious(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(12, 20), T("viene colpito/a da un'ondata di dolore",
                                                                        "is struck by a wave of pain"))


def _effetto_cause_critical(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(20, 30), T("viene straziato/a da un dolore atroce",
                                                                        "is racked by excruciating pain"))


def _effetto_harm(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(30, 45), T("viene devastato/a da un dolore insopportabile",
                                                                        "is ravaged by unbearable pain"))


def _effetto_chill_touch(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(8, 14), T("viene raggelato/a da un tocco gelido",
                                                                       "is frozen by an icy touch"))
    applica_buff_temporaneo(bersaglio, "mod_temp_str", -3, 30,
                             T("{bersaglio} riprende la propria Forza.",
                               "{bersaglio} regains their Strength.").format(bersaglio=N(bersaglio)))


def _effetto_colour_spray(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(12, 20), T("viene investito/a da lampi di colore accecanti",
                                                                        "is engulfed by blinding flashes of color"))


def _effetto_demonfire(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(20, 30), T("viene dilaniato/a da un'orda di demoni",
                                                                        "is torn apart by a horde of demons"))


def _effetto_fire_breath(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(18, 26), T("viene investito/a da un soffio infuocato",
                                                                        "is engulfed by a fiery breath"))


def _effetto_frost_breath(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(18, 26), T("viene investito/a da un soffio gelido",
                                                                        "is engulfed by a freezing breath"))


def _effetto_lightning_breath(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(18, 26), T("viene investito/a da un soffio fulminante",
                                                                        "is engulfed by a crackling breath of lightning"))


def _effetto_fireball(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(25, 35), T("viene investito/a da una palla di fuoco",
                                                                        "is engulfed by a fireball"))


def _effetto_lightning_bolt(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(15, 25), T("viene colpito/a da un fulmine crepitante",
                                                                        "is struck by a crackling bolt of lightning"))


def _effetto_magic_missile(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(10, 16), T("viene colpito/a da una raffica di missili magici",
                                                                        "is struck by a volley of magic missiles"))


def _effetto_magefire(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(20, 30), T("viene bruciato/a da energia arcana",
                                                                        "is burned by arcane energy"))
    # confermato dalla fonte: rimuove le protezioni magiche attive sul bersaglio
    bersaglio.db.bonus_colpire = 0
    bersaglio.db.bonus_danno_temp = 0
    bersaglio.db.bonus_ca_temp = 0


def _effetto_energy_drain(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(10, 16), T("sente la propria energia vitale defluire",
                                                                        "feels their life energy draining away"))
    bersaglio.db.mana = max(0, (bersaglio.db.mana or 0) - 15)
    bersaglio.db.move = max(0, (bersaglio.db.move or 0) - 15)
    if bersaglio.db.xp:
        bersaglio.db.xp = max(0, bersaglio.db.xp - 20)


def _effetto_dispel_evil(caster, bersaglio, testo):
    if (bersaglio.db.alignment or 0) >= 0:
        caster.msg(T("{bersaglio} non e' abbastanza malvagio/a perche' l'incantesimo abbia "
                     "effetto.",
                     "{bersaglio} is not evil enough for the spell to take effect.").format(bersaglio=N(bersaglio)))
        return
    _infliggi_danno_magico(caster, bersaglio, random.randint(15, 25), T("viene bruciato/a dalla collera divina",
                                                                        "is burned by divine wrath"))


def _effetto_dispel_good(caster, bersaglio, testo):
    if (bersaglio.db.alignment or 0) <= 0:
        caster.msg(T("{bersaglio} non e' abbastanza benevolo/a perche' l'incantesimo abbia "
                     "effetto.",
                     "{bersaglio} is not good enough for the spell to take effect.").format(bersaglio=N(bersaglio)))
        return
    _infliggi_danno_magico(caster, bersaglio, random.randint(15, 25), T("viene bruciato/a dalla collera divina",
                                                                        "is burned by divine wrath"))


# --- incantesimi d'attacco ad area -----------------------------------

def _effetto_call_lightning(caster, bersaglio, testo):
    # Dal 23 dicembre 2026 vale la condizione della fonte, che la
    # descrizione dell'incantesimo riportava gia' senza che nessuno la
    # controllasse. Semplificazione dichiarata: il fulmine colpisce la
    # stanza, non l'intera area.
    if _manca_il_maltempo(caster):
        return
    caster.location.msg_contents(magia(T("{attore} richiama un fulmine dal cielo!",
                                         "{attore} calls a bolt of lightning down from the sky!").format(attore=N(caster))))
    _danno_area(caster, 15, 25, T("viene colpito/a dal fulmine", "is struck by the lightning"))


def _effetto_chain_lightning(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scatena un fulmine che rimbalza per la stanza!",
                                         "{attore} unleashes a bolt of lightning that bounces around the room!").format(attore=N(caster))))
    _danno_area(caster, 10, 18, T("viene colpito/a dal fulmine a catena", "is struck by the chain lightning"), includi_caster=True)


def _effetto_gas_breath(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} esala una nube di gas tossico!",
                                         "{attore} exhales a cloud of toxic gas!").format(attore=N(caster))))
    _danno_area(caster, 15, 22, T("viene soffocato/a dal gas", "is choked by the gas"))


def _effetto_earthquake(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scatena un violento terremoto!",
                                         "{attore} unleashes a violent earthquake!").format(attore=N(caster))))
    _danno_area(caster, 15, 25, T("viene travolto/a dallo sconquasso", "is swept away by the upheaval"))


# --- guarigione -------------------------------------------------------

def _effetto_cure_serious(caster, bersaglio, testo):
    _cura(caster, bersaglio, random.randint(15, 25), T("Cura Ferita Grave", "Cure Serious"))


def _effetto_cure_critical(caster, bersaglio, testo):
    _cura(caster, bersaglio, random.randint(25, 38), T("Cura Ferita Critica", "Cure Critical"))


def _effetto_heal(caster, bersaglio, testo):
    _cura(caster, bersaglio, random.randint(40, 60), T("Guarigione", "Heal"))


def _effetto_mass_healing(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} irradia energia curativa in ogni direzione!",
                                         "{attore} radiates healing energy in every direction!").format(attore=N(caster))))
    _cura_area(caster, 15, 25, T("Guarigione di Massa", "Mass Healing"))


def _effetto_regeneration(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{bersaglio} inizia a guarire a vista d'occhio.",
                                         "{bersaglio} begins to heal before your very eyes.").format(bersaglio=N(bersaglio))))
    applica_cura_periodica(bersaglio, 5, 10, 10, 6, messaggio_tick=T("Ti senti rigenerare ({danno} HP).",
                                                                     "You feel yourself regenerate ({danno} HP)."))


# --- buff (modificatori temporanei) -----------------------------------

def _effetto_haste(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_dex", 8, 60,
                             T("{bersaglio} rallenta, tornando alla propria velocita' naturale.",
                               "{bersaglio} slows down, returning to their natural speed.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si muove all'improvviso con innaturale rapidita'.",
                                         "{bersaglio} suddenly moves with unnatural swiftness.").format(bersaglio=N(bersaglio))))


def _effetto_strength(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_str", 5, 60,
                             T("{bersaglio} riprende la propria Forza naturale.",
                               "{bersaglio} regains their natural Strength.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("I muscoli di {bersaglio} si gonfiano di forza innaturale.",
                                         "The muscles of {bersaglio} swell with unnatural strength.").format(bersaglio=N(bersaglio))))


def _effetto_weaken(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_str", -6, 30,
                             T("{bersaglio} riprende la propria Forza.",
                               "{bersaglio} regains their Strength.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} sente le proprie forze abbandonarlo/a.",
                                         "{bersaglio} feels their strength abandon them.").format(bersaglio=N(bersaglio))))
    if not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)


def _effetto_age(caster, bersaglio, testo):
    danno = random.randint(4, 8)
    _infliggi_danno_magico(caster, bersaglio, danno, T("invecchia visibilmente, sentendo le ossa scricchiolare",
                                                       "ages visibly, bones creaking"))
    applica_buff_temporaneo(bersaglio, "mod_temp_con", -4, 120,
                             T("{bersaglio} riprende vigore, tornando alla propria eta'.",
                               "{bersaglio} regains their vigor, returning to their true age.").format(bersaglio=N(bersaglio)))


def _effetto_youth(caster, bersaglio, testo):
    rimuovi_stato(bersaglio, "invecchiato")  # per simmetria, se mai impostato altrove
    for script in bersaglio.scripts.get("buff_mod_temp_con"):
        script.delete()
    bersaglio.db.mod_temp_con = 0
    _cura(caster, bersaglio, random.randint(10, 20), T("Giovinezza", "Youth"))
    caster.location.msg_contents(magia(T("{bersaglio} ringiovanisce a vista d'occhio.",
                                         "{bersaglio} grows younger before your very eyes.").format(bersaglio=N(bersaglio))))


def _effetto_harden_skin(caster, bersaglio, testo):
    # Fase K, sesta tornata, correzione: "bersaglio_richiesto" e' False per
    # tutti i buff auto-lanciabili (CmdCast non imposta bersaglio=caster
    # a meno che sia True) - qui il default e' sempre il lanciatore stesso,
    # a meno che sia stato specificato un bersaglio testuale (un alleato).
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 15, 90,
                             T("La pelle indurita di {bersaglio} torna normale.",
                               "The hardened skin of {bersaglio} returns to normal.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("La pelle di {bersaglio} si indurisce come corteccia.",
                                         "The skin of {bersaglio} hardens like bark.").format(bersaglio=N(bersaglio))))


def _effetto_elemental_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 20, 90,
                             T("Lo scudo elementale attorno a {bersaglio} svanisce.",
                               "The elemental shield around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Un velo elementale avvolge {bersaglio}.",
                                         "An elemental veil envelops {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 30, 90,
                             T("Lo scudo magico attorno a {bersaglio} svanisce.",
                               "The magic shield around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Una sfera di energia arcana avvolge {bersaglio}.",
                                         "A sphere of arcane energy envelops {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_lesser_protection(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 10, 90,
                             T("La protezione minore attorno a {bersaglio} svanisce.",
                               "The lesser protection around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Una debole aura protettiva avvolge {bersaglio}.",
                                         "A faint protective aura envelops {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_absorb_magic(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_stato(bersaglio, "assorbe_magia", 90,
                  T("{bersaglio} non e' piu' protetto/a dall'Assorbimento Magico.",
                    "{bersaglio} is no longer protected by Absorb Magic.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si avvolge in un velo che assorbe la magia.",
                                         "{bersaglio} is wrapped in a veil that absorbs magic.").format(bersaglio=N(bersaglio))))


def _effetto_protection_evil(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_stato(bersaglio, "protetto_da_male", 120,
                  # Audit del 15 dicembre 2026 (LIN-11d): inglese piu' naturale
                  T("La Protezione dal Male attorno a {bersaglio} svanisce.",
                    "The protection from evil around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Un'aura sacra avvolge {bersaglio}, respingendo il male.",
                                         "A holy aura envelops {bersaglio}, repelling evil.").format(bersaglio=N(bersaglio))))


def _effetto_protection_good(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_stato(bersaglio, "protetto_da_bene", 120,
                  T("La Protezione dal Bene attorno a {bersaglio} svanisce.",
                    "The Protection Good spell around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Un'aura oscura avvolge {bersaglio}, respingendo il bene.",
                                         "A dark aura envelops {bersaglio}, repelling good.").format(bersaglio=N(bersaglio))))


def _effetto_frenzy(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "bonus_colpire", 20, 60,
                             T("{bersaglio} si calma, uscendo dalla frenesia.",
                               "{bersaglio} calms down, coming out of the frenzy.").format(bersaglio=N(bersaglio)))
    applica_buff_temporaneo(bersaglio, "bonus_danno_temp", 6, 60, None)
    applica_stato(bersaglio, "furia", 60, None)
    caster.location.msg_contents(magia(T("{bersaglio} viene colto/a da una furia insana!",
                                         "{bersaglio} is seized by an insane fury!").format(bersaglio=N(bersaglio))))


def _effetto_fly(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_stato(bersaglio, "vola", 300, T("{bersaglio} ridiscende a terra.",
                                            "{bersaglio} drifts back down to the ground.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si solleva lentamente da terra.",
                                         "{bersaglio} slowly rises off the ground.").format(bersaglio=N(bersaglio))))


def _effetto_water_breathing(caster, bersaglio, testo):
    applica_stato(bersaglio, "respira_in_acqua", 300, T("{bersaglio} non puo' piu' respirare sott'acqua.",
                                                        "{bersaglio} can no longer breathe underwater.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} potra' respirare sott'acqua per un po'.",
                                         "{bersaglio} will be able to breathe underwater for a while.").format(bersaglio=N(bersaglio))))


def _effetto_vocalize(caster, bersaglio, testo):
    applica_stato(bersaglio, "vocalizzato", 300, T("{bersaglio} torna a dover parlare per lanciare incantesimi.",
                                                   "{bersaglio} must once again speak to cast spells.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} ora puo' lanciare incantesimi senza pronunciare parola.",
                                         "{bersaglio} can now cast spells without uttering a word.").format(bersaglio=N(bersaglio))))


# --- debuff / stati negativi -------------------------------------------

def _effetto_blindness(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(2, 5), T("viene accecato/a da un lampo di luce",
                                                                      "is blinded by a flash of light"))
    applica_stato(bersaglio, "cieco", 60, T("{bersaglio} recupera la vista.",
                                            "{bersaglio} can see again.").format(bersaglio=N(bersaglio)))


def _effetto_cure_blindness(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "cieco"):
        caster.msg(T("{bersaglio} non e' accecato/a.",
                     "{bersaglio} is not blinded.").format(bersaglio=N(bersaglio)))
        return
    rimuovi_stato(bersaglio, "cieco")
    caster.location.msg_contents(magia(T("{bersaglio} recupera la vista.",
                                         "{bersaglio} can see again.").format(bersaglio=N(bersaglio))))


def _effetto_curse(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "bonus_colpire", -15, 90,
                             T("La maledizione su {bersaglio} svanisce.",
                               "The curse on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    applica_stato(bersaglio, "maledetto", 90, None)
    caster.location.msg_contents(magia(T("L'anima di {bersaglio} si macchia di una maledizione.",
                                         "The soul of {bersaglio} is stained by a curse.").format(bersaglio=N(bersaglio))))


def _effetto_remove_curse(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "maledetto"):
        caster.msg(T("{bersaglio} non e' maledetto/a.",
                     "{bersaglio} is not cursed.").format(bersaglio=N(bersaglio)))
        return
    rimuovi_stato(bersaglio, "maledetto")
    for script in bersaglio.scripts.get("buff_bonus_colpire"):
        script.delete()
    caster.location.msg_contents(magia(T("La maledizione su {bersaglio} viene spezzata.",
                                         "The curse on {bersaglio} is broken.").format(bersaglio=N(bersaglio))))


def _effetto_mute(caster, bersaglio, testo):
    applica_stato(bersaglio, "muto", 60, T("{bersaglio} ritrova la voce.",
                                           "{bersaglio} finds their voice again.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} scopre di non riuscire piu' a parlare!",
                                         "{bersaglio} discovers they can no longer speak!").format(bersaglio=N(bersaglio))))


def _effetto_sleep(caster, bersaglio, testo):
    applica_stato(bersaglio, "addormentato", 30, T("{bersaglio} si risveglia di soprassalto.",
                                                   "{bersaglio} wakes with a start.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} crolla in un sonno innaturale.",
                                         "{bersaglio} collapses into an unnatural sleep.").format(bersaglio=N(bersaglio))))


# Audit del 15 dicembre 2026 (MAG-11): RECRUIT ha un tetto di seguaci
# (world/seguaci.py), Ammaliare no: con abbastanza mana si comandava con
# ORDER un esercito di PNG. Stesso tetto, contato sui soli ammaliati.
from world.seguaci import MAX_SEGUACI_RECLUTATI as MASSIMO_AMMALIATI  # noqa: E402


def _ammaliati_di(caster):
    """I PNG che caster tiene ammaliati in questo momento."""
    return [s for s in (caster.db.seguaci or [])
            if s is not None and getattr(s, "pk", None) and s.db.padrone is caster
            and ha_stato(s, "ammaliato")]


def _messaggio_troppi_ammaliati():
    return T("Tieni gia' ammaliate {numero} creature: la tua volonta' non ne regge un'altra.",
             "You already hold {numero} creatures entranced: your will cannot bear another.").format(
        numero=MASSIMO_AMMALIATI)


def _effetto_charm_person(caster, bersaglio, testo):
    if bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
        caster.msg(T("Ammaliare funziona solo sulle creature non giocanti.",
                     "Charm Person works only on non-player creatures."))
        return
    ammaliati = _ammaliati_di(caster)
    if bersaglio not in ammaliati and len(ammaliati) >= MASSIMO_AMMALIATI:
        caster.msg(_messaggio_troppi_ammaliati())
        return
    # Fase K, nona tornata: ora si aggancia al vero sistema di seguaci/
    # ORDER (world/seguaci.py) - il bersaglio segue davvero il lanciatore
    # ed e' comandabile con ORDER, non solo "non ostile", per la durata
    # dell'incantesimo (rimosso dai seguaci alla scadenza).
    if bersaglio.db.combat_target is caster:
        bersaglio.ferma_combattimento()
    ostile_prima = bool(bersaglio.db.ostile)
    bersaglio.db.ostile = False
    bersaglio.db.padrone = caster
    seguaci = caster.db.seguaci or []
    if bersaglio not in seguaci:
        seguaci.append(bersaglio)
    caster.db.seguaci = seguaci

    applica_stato(bersaglio, "ammaliato", 180, None)
    _programma(180, _fine_ammaliamento, caster, bersaglio, ostile_prima)
    # Audit del 15 dicembre 2026 (MAG-17): «ora ti segue» arrivava a tutta
    # la stanza; ora il lanciatore e i presenti leggono ciascuno il suo.
    caster.msg(magia(T("Lo sguardo di {bersaglio} si fa vitreo e ammaliato: ora ti segue.",
                       "The gaze of {bersaglio} turns glassy and entranced: now they follow you.").format(bersaglio=N(bersaglio))))
    _annuncia(caster, T("Lo sguardo di {bersaglio} si fa vitreo e ammaliato: ora segue {attore}.",
                        "The gaze of {bersaglio} turns glassy and entranced: now they follow {attore}."),
              exclude=[caster], bersaglio=bersaglio, attore=caster)


def _effetto_calm(caster, bersaglio, testo):
    # A differenza degli altri buff senza bersaglio esplicito, Calma per
    # sua natura serve a placare un NEMICO (riduce la sua furia/capacita'
    # di colpire) - se non specificato, il default sensato e' il proprio
    # avversario attuale, non se stessi.
    bersaglio = bersaglio or caster.db.combat_target
    if not bersaglio:
        caster.msg(T("Non stai combattendo nessuno da calmare.", "You are not fighting anyone to calm."))
        return
    if bersaglio.db.combat_target:
        bersaglio.ferma_combattimento()
    rimuovi_stato(bersaglio, "furia")
    rimuovi_stato(bersaglio, "impaurito")
    applica_buff_temporaneo(bersaglio, "bonus_colpire", -10, 30, None)
    caster.location.msg_contents(magia(T("Un'onda di quiete pervade {bersaglio}, che si calma.",
                                         "A wave of calm washes over {bersaglio}, who settles down.").format(bersaglio=N(bersaglio))))


def _effetto_remove_fear(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "impaurito"):
        caster.msg(T("{bersaglio} non e' impaurito/a.",
                     "{bersaglio} is not frightened.").format(bersaglio=N(bersaglio)))
        return
    rimuovi_stato(bersaglio, "impaurito")
    caster.location.msg_contents(magia(T("{bersaglio} ritrova il coraggio.",
                                         "{bersaglio} finds their courage again.").format(bersaglio=N(bersaglio))))


def _effetto_poison(caster, bersaglio, testo):
    applica_danno_periodico(bersaglio, "avvelenato", 3, 6, 15, 4,
                             messaggio_tick=T("Il veleno ti morde dall'interno ({danno} danni).",
                                              "The poison gnaws at you from within ({danno} damage)."),
                             messaggio_fine=T("{bersaglio} smette di soffrire per il veleno.",
                                              "{bersaglio} stops suffering from the poison.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} viene avvelenato/a!",
                                         "{bersaglio} is poisoned!").format(bersaglio=N(bersaglio))))
    if not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)


def _effetto_cure_poison(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "avvelenato"):
        caster.msg(T("{bersaglio} non e' avvelenato/a.",
                     "{bersaglio} is not poisoned.").format(bersaglio=N(bersaglio)))
        return
    for script in bersaglio.scripts.get("periodico_avvelenato"):
        script.delete()
    rimuovi_stato(bersaglio, "avvelenato")
    caster.location.msg_contents(magia(T("Il veleno abbandona il corpo di {bersaglio}.",
                                         "The poison leaves the body of {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_plague(caster, bersaglio, testo):
    applica_danno_periodico(bersaglio, "malato", 4, 8, 20, 5,
                             messaggio_tick=T("La malattia ti consuma ({danno} danni).",
                                              "The disease consumes you ({danno} damage)."),
                             messaggio_fine=T("{bersaglio} guarisce spontaneamente dalla malattia.",
                                              "{bersaglio} recovers from the disease on their own.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} viene infettato/a da una malattia virulenta!",
                                         "{bersaglio} is infected with a virulent disease!").format(bersaglio=N(bersaglio))))
    if not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)


def _effetto_cure_disease(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "malato"):
        caster.msg(T("{bersaglio} non e' malato/a.",
                     "{bersaglio} is not diseased.").format(bersaglio=N(bersaglio)))
        return
    for script in bersaglio.scripts.get("periodico_malato"):
        script.delete()
    rimuovi_stato(bersaglio, "malato")
    caster.location.msg_contents(magia(T("La malattia abbandona il corpo di {bersaglio}.",
                                         "The disease leaves the body of {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_faerie_fire(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", -20, 60,
                             T("Il bagliore fatato attorno a {bersaglio} svanisce.",
                               "The faerie glow around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Un bagliore fatato avvolge {bersaglio}, rendendolo/a un bersaglio piu' "
                                         "facile.",
                                         "A faerie glow envelops {bersaglio}, making them an easier target.").format(bersaglio=N(bersaglio))))


# --- dissoluzioni / dispel ------------------------------------------

def _dissolvi_tutto(bersaglio):
    # Audit del 15 dicembre 2026 (MAG-4): Dissolvi Magia e Cancellazione
    # lasciavano riduzioni del danno e scudi-riflesso, e non toglievano gli
    # script di scadenza dei potenziamenti, che piu' tardi rimettevano il
    # valore di prima. Prima gli script, poi i campi (come
    # world/effetti.py:rimuovi_tutti_gli_effetti_magici).
    from world.effetti import CAMPI_BUFF_NUMERICI
    campi = list(CAMPI_BUFF_NUMERICI) + [f"mod_temp_{attr}" for attr in ("str", "dex", "con", "int", "wis")]
    for campo in campi:
        for script in bersaglio.scripts.get(f"buff_{campo}"):
            script.delete()
    for campo in campi:
        setattr(bersaglio.db, campo, 0)
    for stato in list((bersaglio.db.stati or {}).keys()):
        for script in bersaglio.scripts.get(f"stato_{stato}"):
            script.delete()
        for script in bersaglio.scripts.get(f"periodico_{stato}"):
            script.delete()
    bersaglio.db.stati = {}


def _effetto_dispel_magic(caster, bersaglio, testo):
    _dissolvi_tutto(bersaglio)
    caster.location.msg_contents(magia(T("Gli effetti magici su {bersaglio} si dissolvono.",
                                         "The magical effects on {bersaglio} dissolve.").format(bersaglio=N(bersaglio))))


def _effetto_cancellation(caster, bersaglio, testo):
    _dissolvi_tutto(bersaglio)
    caster.location.msg_contents(magia(T("Ogni magia attiva su {bersaglio} viene cancellata.",
                                         "Every active magic on {bersaglio} is cancelled.").format(bersaglio=N(bersaglio))))


def _effetto_negate_alignment(caster, bersaglio, testo):
    # Semplificazione dichiarata: nessun oggetto nel porting attuale
    # blocca l'uso in base all'allineamento (nessuna aura-lock
    # implementata), quindi l'effetto e' per ora solo di scena.
    bersaglio.db.allineamento_richiesto = None
    caster.msg(magia(T("Un bagliore neutro avvolge {bersaglio}: qualunque aura legata "
                       "all'allineamento svanisce.",
                       "A neutral glow envelops {bersaglio}: any aura tied to alignment fades "
                       "away.").format(bersaglio=N(bersaglio))))


# --- rilevamento / informazioni ---------------------------------------

def _effetto_detect_hidden(caster, bersaglio, testo):
    applica_stato(caster, "vede_invisibile", 120, T("Non percepisci piu' cio' che e' nascosto.",
                                                    "You no longer perceive what is hidden."))
    caster.msg(magia(T("I tuoi sensi si affinano: percepisci cio' che altri non vedono.",
                       "Your senses sharpen: you perceive what others cannot see.")))


def _effetto_detect_invis(caster, bersaglio, testo):
    applica_stato(caster, "vede_invisibile", 120, T("Non vedi piu' attraverso l'invisibilita'.",
                                                    "You no longer see through invisibility."))
    caster.msg(magia(T("I tuoi occhi si velano di una luce arcana: ora vedi anche l'invisibile.",
                       "Your eyes are veiled with an arcane light: now you see the invisible "
                       "too.")))


def _effetto_faerie_fog(caster, bersaglio, testo):
    stanza = caster.location
    caster.location.msg_contents(magia(T("{attore} libera una nebbia fatata che rivela ogni cosa nascosta!",
                                         "{attore} releases a faerie fog that reveals everything hidden!").format(attore=N(caster))))
    for presente in list(stanza.contents):
        if getattr(presente, "vivo", None) is not None:
            applica_stato(presente, "vede_invisibile", 60, None)


def _effetto_detect_poison(caster, bersaglio, testo):
    cibo = next((o for o in caster.contents if o.db.cibo is not None or o.db.bevanda is not None), None)
    if not cibo:
        caster.msg(T("Non hai cibo o bevande con te da controllare.",
                     "You have no food or drink with you to check."))
        return
    if cibo.db.avvelenato:
        caster.msg(magia(T("{cibo} emana un debole miasma: e' avvelenato/a!",
                           "{cibo} gives off a faint miasma: it is poisoned!").format(cibo=N(cibo))))
    else:
        caster.msg(magia(T("{cibo} sembra sicuro/a da consumare.",
                           "{cibo} seems safe to consume.").format(cibo=N(cibo))))


def _effetto_know_alignment(caster, bersaglio, testo):
    valore = bersaglio.db.alignment or 0
    if valore >= 350:
        etichetta = T("risplende di un'aura benevola", "shines with a benevolent aura")
    elif valore <= -350:
        etichetta = T("e' avvolto/a da un'aura malvagia", "is shrouded in an evil aura")
    else:
        etichetta = T("ha un'aura neutra, ne' buona ne' malvagia",
                      "has a neutral aura, neither good nor evil")
    caster.msg(magia(T("{bersaglio} {etichetta} (allineamento {valore}).",
                       "{bersaglio} {etichetta} (alignment {valore}).").format(bersaglio=N(bersaglio), etichetta=etichetta, valore=valore)))


def _effetto_identify(caster, bersaglio, testo):
    righe = [T("|w{nome}|n", "|w{nome}|n").format(nome=N(bersaglio))]
    if bersaglio.db.tipo_arma:
        righe.append(T("Arma ({v1}): {v2}-{v3} danni, bonus {v4}",
                       "Weapon ({v1}): {v2}-{v3} damage, bonus {v4}").format(v1=bersaglio.db.tipo_arma, v2=bersaglio.db.dado_min, v3=bersaglio.db.dado_max, v4=bersaglio.db.bonus_danno or 0))
    if bersaglio.db.classe_armatura:
        righe.append(T("Armatura: classe {v1}", "Armor: class {v1}").format(v1=bersaglio.db.classe_armatura))
    if bersaglio.db.livello:
        righe.append(T("Livello oggetto: {v1}", "Item level: {v1}").format(v1=bersaglio.db.livello))
    if bersaglio.db.condizione is not None:
        righe.append(T("Condizione: {v1}/100", "Condition: {v1}/100").format(v1=bersaglio.db.condizione))
    if bersaglio.db.marchio:
        righe.append(T("Marchio: {v1}", "Brand: {v1}").format(v1=nome_marchio(bersaglio.db.marchio)))
    if len(righe) == 1:
        righe.append(T("Nessuna proprieta' magica o di combattimento rilevabile.",
                       "No detectable magical or combat properties."))
    caster.msg(unisci("\n", righe))


def _stanza_a_caso(escludi_private=False):
    """Una stanza a caso con una descrizione, scelta nel database.

    Audit del 15 dicembre 2026 (MAG-21): Visione e Teletrasporto caricavano
    e filtravano in Python tutte le stanze del mondo a ogni lancio. Ora la
    scelta la fa SQLite; si scartano in Python solo le poche estratte con la
    descrizione vuota."""
    from typeclasses.rooms import Room

    stanze = Room.objects.filter(db_attributes__db_key="desc")
    if escludi_private:
        # Audit del 15 dicembre 2026 (MAG-10): anche le stanze
        # «fuori portata» (Dreamlands, Biblioteca Yithiana), che si
        # raggiungono solo con una meccanica (il sogno, il rapimento).
        riservate = Room.objects.filter(db_tags__db_key__in=(TAG_STANZA_PRIVATA, TAG_FUORI_PORTATA),
                                        db_tags__db_category=CATEGORIA_RESTRIZIONI_STANZA)
        stanze = stanze.exclude(id__in=riservate.values("id"))
    for stanza in stanze.order_by("?")[:10]:
        if stanza.db.desc:
            return stanza
    return None


def _effetto_vision(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-10): mai le stanze private o fuori portata
    stanza = _stanza_a_caso(escludi_private=True)
    if stanza is None:
        caster.msg(T("Non vedi nulla.", "You see nothing."))
        return
    caster.msg(magia(T("Con la mente scorgi un luogo lontano: |w{stanza}|n\n{v2}",
                       "In your mind you glimpse a distant place: |w{stanza}|n\n{v2}").format(stanza=N(stanza), v2=attributo_T(stanza, "desc"))))


def _effetto_locate_object(caster, bersaglio, testo):
    from evennia.objects.models import ObjectDB
    trovati = list(ObjectDB.objects.filter(db_key__icontains=testo)[:10])
    if not trovati:
        caster.msg(T("Non trovi traccia di '{testo}' da nessuna parte.",
                     "You find no trace of '{testo}' anywhere.").format(testo=testo))
        return
    righe = [T("Oggetti che corrispondono a '{testo}':", "Objects matching '{testo}':").format(testo=testo)]
    for o in trovati:
        luogo = N(o.location) if o.location else T("da nessuna parte (non esiste piu')",
                                                    "nowhere (it no longer exists)")
        righe.append(unisci("", ["  ", N(o), " - ", luogo]))
    caster.msg(unisci("\n", righe))


def _effetto_continual_light(caster, bersaglio, testo):
    # Fase K, sedicesima tornata: ora un vero effetto sulla stanza
    # (world/illuminazione.py) invece di un semplice messaggio di colore
    # - "an arcane ball of light that cannot be extinguished, providing
    # a light source that lasts indefinitely" (helps/continual_light.txt):
    # permanente per davvero, nessun comando per rimuoverlo, coerente
    # con "cannot be extinguished".
    caster.location.db.luce_permanente = True
    caster.location.msg_contents(magia(T("{attore} crea una sfera di luce arcana che non si spegnera' mai.",
                                         "{attore} creates a sphere of arcane light that will never go out.").format(attore=N(caster))))


def _effetto_aura(caster, bersaglio, testo):
    valore = caster.db.alignment or 0
    colore = T("dorata", "golden") if valore >= 350 else T("livida e oscura", "livid and dark") if valore <= -350 else T("grigia e incerta",
                                                                                       "gray and uncertain")
    caster.location.msg_contents(magia(T("Un'aura {colore} circonda {attore}.",
                                         "A {colore} aura surrounds {attore}.").format(colore=colore, attore=N(caster))))


# --- invisibilita' -----------------------------------------------------

def _effetto_invis(caster, bersaglio, testo):
    rendi_invisibile(bersaglio, 300, T("{bersaglio} ridiventa visibile.",
                                       "{bersaglio} becomes visible again.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} svanisce alla vista!",
                                         "{bersaglio} vanishes from sight!").format(bersaglio=N(bersaglio))))


def _effetto_mass_invis(caster, bersaglio, testo):
    stanza = caster.location
    nemico = caster.db.combat_target
    presenti = [caster] + [
        o for o in list(stanza.contents)
        if getattr(o, "vivo", None) and o is not caster and o is not nemico and o.db.combat_target is not caster
    ]
    for personaggio in presenti:
        rendi_invisibile(personaggio, 300, T("{personaggio} ridiventa visibile.",
                                             "{personaggio} becomes visible again.").format(personaggio=N(personaggio)))
    caster.location.msg_contents(magia(T("{attore} e chi gli/le sta vicino svaniscono alla vista!",
                                         "{attore} and those nearby vanish from sight!").format(attore=N(caster))))


def _effetto_remove_invis(caster, bersaglio, testo):
    """La fonte descrive questo incantesimo su un OGGETTO nell'inventario
    ('Rimuove l'invisibilita' da un oggetto...'), ma il nostro porting
    non ha un modo per rendere invisibile un oggetto (nessun incantesimo
    tra i 39 alberi delle professioni lo fa) - reinterpretato per
    lavorare su un personaggio bersaglio, molto piu' utile in pratica e
    coerente con "bersaglio_richiesto" gia' impostato su True."""
    if not bersaglio.db.invisibile:
        caster.msg(T("{bersaglio} non e' invisibile.",
                     "{bersaglio} is not invisible.").format(bersaglio=N(bersaglio)))
        return
    bersaglio.db.invisibile = False
    for script in bersaglio.scripts.get("invis_scadenza"):
        script.delete()
    caster.location.msg_contents(magia(T("{bersaglio} ridiventa visibile.",
                                         "{bersaglio} becomes visible again.").format(bersaglio=N(bersaglio))))


# --- movimento / teletrasporto -----------------------------------------

# Restrizioni delle stanze per la magia di movimento (audit del 15 dicembre
# 2026, MAG-10). Le assegna COSTRUISCIMONDO (marca_stanze_riservate qui
# sotto); lo staff puo' aggiungerle a mano con
#   tag <stanza> = privata:restrizioni_stanza
# - "privata": nessuna ancora (Psichica o Materiale), nessun Varco
#   Dimensionale, nessun richiamo, nessun Teletrasporto o Visione verso di lei.
# - "fuori_portata": Teletrasporto e Visione non la scelgono mai a caso (ci
#   si arriva con una meccanica: il sogno, il rapimento degli Yithiani); e,
#   per decisione dell'utente del 17 dicembre 2026, niente ancore, niente
#   Portale da li', e niente Varco o Evocazione che ci portino da fuori
#   (_ancoraggio_vietato, _arrivo_vietato). Dentro la zona ci si sposta.
#   Eccezione del 22 dicembre 2026: uno Yithiano ancora la sua Biblioteca.
CATEGORIA_RESTRIZIONI_STANZA = "restrizioni_stanza"
TAG_STANZA_PRIVATA = "privata"
TAG_FUORI_PORTATA = "fuori_portata"
# Le zone che si raggiungono solo con una meccanica, per tag di stanza
# (chiave che comincia con il prefisso, nella categoria indicata), oltre a
# tutto cio' che world/dreamlands.py:in_dreamlands riconosce.
ZONE_FUORI_PORTATA = (
    ("start_room", "yithian_library"),       # Biblioteca Yithiana: hub di arrivo
    ("hub_alieno_room", "yithian_library"),  # Biblioteca Yithiana: le sale
    ("start_room", "dylath_"),               # Dylath-Leen (sogno), ufficio taglie compreso
)


def _stanza_privata(stanza):
    return bool(stanza and stanza.tags.get(TAG_STANZA_PRIVATA, category=CATEGORIA_RESTRIZIONI_STANZA))


# Audit del 15 dicembre 2026 (MAG-10), decisione dell'utente del 17 dicembre:
# le stanze fuori portata (Dreamlands, Biblioteca Yithiana) non si ancorano e
# non si raggiungono da fuori con il Varco o con altri incantesimi di
# spostamento: nel sogno si entra solo sognando. Dentro la stessa zona ci si
# sposta come altrove.
def _stanza_fuori_portata(stanza):
    """Vero se la stanza e' fuori portata: il tag di COSTRUISCIMONDO o, se
    manca, la stessa regola che lo assegna."""
    if not stanza:
        return False
    return bool(stanza.tags.get(TAG_FUORI_PORTATA, category=CATEGORIA_RESTRIZIONI_STANZA)) \
        or _e_fuori_portata(stanza)


def _zona_riservata(stanza):
    """La zona fuori portata della stanza ("sogno", "biblioteca", o la
    stanza stessa per un tag messo a mano), None se non e' fuori portata."""
    if not _stanza_fuori_portata(stanza):
        return None
    from world.dreamlands import in_dreamlands
    if in_dreamlands(stanza):
        return "sogno"
    for categoria, prefisso in ZONE_FUORI_PORTATA:
        for tag in stanza.tags.get(category=categoria, return_list=True) or []:
            if isinstance(tag, str) and tag.startswith(prefisso):
                return "biblioteca" if prefisso == "yithian_library" else "sogno"
    return stanza.id


def _ancoraggio_vietato(stanza, caster=None):
    """Ne' Ancora Psichica ne' Ancora Materiale: stanze private e fuori portata.
    Decisione dell'utente del 22 dicembre 2026: con `caster`, uno Yithiano
    puo' ancorare la Biblioteca Yithiana, che e' casa sua. Vale la razza del
    corpo che lancia (come per i cristalli focus). I Portali chiamano senza
    `caster`: un varco farebbe entrare chiunque."""
    if _stanza_privata(stanza):
        return True
    if not _stanza_fuori_portata(stanza):
        return False
    return not (caster is not None and caster.db.race == "yithian"
                and _zona_riservata(stanza) == "biblioteca")


NESSUN_VARCO_DA_QUI = T("Da qui non riesci ad aprire un varco.", "You cannot open a portal from here.")
NESSUN_VARCO_VERSO_ANCORA = T(
    "Il luogo che hai ancorato non ammette varchi: puoi tornarci solo con Parola di Richiamo.",
    "The place you anchored admits no portals: you can return there only with Word of Recall.")


def _rifiuto_portale(caster):
    """Il messaggio di rifiuto di Portale e Portale Divino, o None: ne' da
    una stanza privata o fuori portata, ne' verso un'ancora in una di quelle
    (l'ancora di uno Yithiano nella Biblioteca)."""
    if _ancoraggio_vietato(caster.location):
        return NESSUN_VARCO_DA_QUI
    ancora = caster.db.ancora_psichica
    if ancora and getattr(ancora, "pk", None) and not _ancoraggio_vietato(ancora, caster) \
            and _ancoraggio_vietato(ancora):
        return NESSUN_VARCO_VERSO_ANCORA
    return None


def _arrivo_vietato(destinazione, origine):
    """Vero se la magia di spostamento non puo' portare da `origine` a
    `destinazione`: una stanza privata, o una fuori portata di un'altra zona."""
    if not destinazione:
        return True
    if _stanza_privata(destinazione):
        return True
    zona = _zona_riservata(destinazione)
    return zona is not None and zona != _zona_riservata(origine)


def _dissolvi_ancore_vietate(caster):
    """Un'ancora (Psichica o Materiale) rimasta in una stanza privata o fuori
    portata, anche creata prima di questa regola, si dissolve con un
    messaggio. Ritorna True se ne ha dissolta almeno una."""
    dissolta = False
    for campo in ("ancora_materiale", "ancora_psichica"):
        vecchia = caster.attributes.get(campo)
        if vecchia is not None and getattr(vecchia, "pk", None) and _ancoraggio_vietato(vecchia, caster):
            caster.attributes.remove(campo)
            caster.msg(magia(T("L'ancora che avevi lasciato in {luogo} si dissolve: quel luogo la respinge.",
                               "The anchor you left in {luogo} dissolves: that place repels it.").format(luogo=N(vecchia))))
            dissolta = True
    return dissolta


NON_RAGGIUNGIBILE = T("Non riesci a raggiungere quel luogo.", "You cannot reach that place.")
NON_ANCORABILE = T("Non puoi ancorare questo luogo.", "You cannot anchor this place.")


def _e_stanza_di_servizio(stanza):
    """Una stanza tecnica, fuori dal mondo di gioco: nessuna uscita, nessuna
    entrata e nessun tag di zona. Nel mondo costruito e' solo il Limbo
    (#2, dove Evennia parcheggia chi resta senza stanza)."""
    from evennia.objects.models import ObjectDB
    if stanza.exits or ObjectDB.objects.filter(db_destination=stanza).exists():
        return False
    return not any(cat for _, cat in stanza.tags.all(return_key_and_category=True))


def _e_fuori_portata(stanza):
    from world.dreamlands import in_dreamlands
    if in_dreamlands(stanza):
        return True
    for categoria, prefisso in ZONE_FUORI_PORTATA:
        for tag in stanza.tags.get(category=categoria, return_list=True) or []:
            if isinstance(tag, str) and tag.startswith(prefisso):
                return True
    return False


def marca_stanze_riservate():
    """Fase di COSTRUISCIMONDO (audit del 15 dicembre 2026, MAG-10): marca
    «privata» le stanze di servizio e «fuori_portata» le Dreamlands e la
    Biblioteca Yithiana. Idempotente: aggiunge i tag mancanti, non ne
    toglie mai (un tag messo a mano dallo staff resta). Ritorna
    {"privata": [chiavi], "fuori_portata": [chiavi]} delle sole stanze
    toccate in questa esecuzione."""
    from typeclasses.rooms import Room
    toccate = {TAG_STANZA_PRIVATA: [], TAG_FUORI_PORTATA: []}
    for stanza in Room.objects.all():
        for tag, regola in ((TAG_STANZA_PRIVATA, _e_stanza_di_servizio),
                            (TAG_FUORI_PORTATA, _e_fuori_portata)):
            if regola(stanza) and not stanza.tags.has(tag, category=CATEGORIA_RESTRIZIONI_STANZA):
                stanza.tags.add(tag, category=CATEGORIA_RESTRIZIONI_STANZA)
                toccate[tag].append(stanza.key)
    return toccate


def _stanza_di(obj):
    """La stanza in cui si trova obj, risalendo da tasche e contenitori:
    un oggetto in mano a un personaggio sta, per la magia, nella stanza di
    quel personaggio. None se obj non sta in nessuna stanza."""
    corrente = getattr(obj, "location", None)
    for _ in range(10):
        if corrente is None:
            return None
        if getattr(corrente, "location", 0) is None and not getattr(corrente, "destination", None):
            return corrente
        corrente = corrente.location
    return None


def _effetto_teleport(caster, bersaglio, testo):
    if not hasattr(bersaglio, "subisci_danno") and _stanza_di(bersaglio) is not bersaglio.location:
        # Audit del 15 dicembre 2026 (MAG-6): Teletrasporto cerca in tutto il
        # mondo, e spediva altrove anche un oggetto in tasca a un altro.
        caster.msg(T("L'incantesimo non trova appiglio su qualcosa che qualcuno porta con se'.",
                     "The spell finds no hold on something someone is carrying."))
        return
    destinazione = _stanza_a_caso(escludi_private=True)
    if destinazione is None:
        caster.msg(T("Non funziona.", "It doesn't work."))
        return
    origine = bersaglio.location
    if origine:
        origine.msg_contents(T("{bersaglio} svanisce in un lampo di luce!",
                               "{bersaglio} vanishes in a flash of light!").format(bersaglio=N(bersaglio)), exclude=[bersaglio])
    # Il testo prima di move_to, che mostra gia' la stanza d'arrivo (come nel
    # Varco, nella Parola di Richiamo e nella Magia Onirica): con LOOK si vedeva due volte.
    bersaglio.msg(magia(T("Il mondo si contorce attorno a te... e poi sei altrove.",
                          "The world twists around you... and then you are elsewhere.")))
    bersaglio.move_to(destinazione, quiet=True)


def _effetto_gate(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-6): la destinazione era
    # bersaglio.location anche quando il bersaglio era un oggetto in tasca
    # a qualcuno, e il mago si materializzava DENTRO quel personaggio,
    # da dove ne prendeva l'equipaggiamento. Ora si arriva nella stanza.
    destinazione = _stanza_di(bersaglio)
    # Audit del 15 dicembre 2026 (MAG-10): niente Varco verso una stanza
    # fuori portata da fuori (si raggiungeva un amico che sogna)
    if not destinazione or _arrivo_vietato(destinazione, caster.location):
        caster.msg(NON_RAGGIUNGIBILE)
        return
    origine = caster.location
    if origine:
        origine.msg_contents(T("{attore} svanisce in un varco dimensionale!",
                               "{attore} vanishes through a dimensional gate!").format(attore=N(caster)), exclude=[caster])
    caster.msg(magia(T("Ti materializzi accanto a {bersaglio}.",
                       "You materialize next to {bersaglio}.").format(bersaglio=N(bersaglio))))
    caster.move_to(destinazione, quiet=True)


def _effetto_psychic_anchor(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-10): ne' private ne' fuori portata
    if _ancoraggio_vietato(caster.location, caster):
        caster.msg(NON_ANCORABILE)
        return
    caster.db.ancora_psichica = caster.location
    caster.msg(magia(T("Lasci un'impronta psichica in questo luogo: potrai tornarci con Parola "
                       "di Richiamo.",
                       "You leave a psychic imprint on this place: you can return here with "
                       "Word of Recall.")))


def _effetto_word_of_recall(caster, bersaglio, testo):
    # Fase K, decima tornata: se e' presente un'Ancora Materiale, ha la
    # precedenza su quella Psichica (confermato dalla fonte) e non si
    # consuma all'uso - ma un recall azzera SEMPRE l'ancora psichica,
    # anche quando si e' usata quella materiale (confermato dalla fonte).
    # Audit del 15 dicembre 2026 (MAG-10): un'ancora in una stanza diventata
    # privata dopo l'ancoraggio non riporta piu' li': si dissolve, e vale
    # quella psichica (se c'e' e se e' valida).
    # Decisione dell'utente del 17 dicembre: anche le ancore rimaste in una
    # stanza fuori portata (Dreamlands, Biblioteca Yithiana), comprese quelle
    # create prima nel database in esercizio.
    _dissolvi_ancore_vietate(caster)
    ancora = caster.db.ancora_materiale or caster.db.ancora_psichica
    if not ancora or not ancora.pk:
        caster.msg(T("Non hai ancora ancorato nessun luogo.", "You have not anchored any place yet."))
        return
    origine = caster.location
    if origine:
        origine.msg_contents(T("{attore} svanisce, richiamato/a verso la propria ancora!",
                               "{attore} vanishes, recalled to their anchor!").format(attore=N(caster)), exclude=[caster])
    caster.msg(magia(T("Vieni trasportato/a verso il luogo che avevi ancorato.",
                       "You are carried to the place you anchored.")))
    caster.db.ancora_psichica = None
    caster.move_to(ancora, quiet=True)


def _effetto_portal(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-10): ancora rimasta in una stanza
    # diventata privata o fuori portata dopo l'ancoraggio si dissolve; e da
    # una stanza riservata non si apre un varco, che da fuori porterebbe
    # dentro chiunque lo attraversi.
    _dissolvi_ancore_vietate(caster)
    rifiuto = _rifiuto_portale(caster)
    if rifiuto:
        caster.msg(rifiuto)
        return
    ancora = caster.db.ancora_psichica
    if not ancora or not ancora.pk:
        caster.msg(T("Devi prima ancorare un luogo con Ancora Psichica per aprire un varco "
                     "verso di esso.",
                     "You must first anchor a place with Psychic Anchor to open a portal to "
                     "it."))
        return
    from evennia.utils import create, delay
    origine = caster.location
    andata = _crea("typeclasses.exits.Exit", T("un varco arcano", "an arcane gate"), location=origine, destination=ancora,
    )
    ritorno = _crea("typeclasses.exits.Exit", T("un varco arcano", "an arcane gate"), location=ancora, destination=origine,
    )
    caster.location.msg_contents(magia(T("{attore} apre un varco arcano scintillante!",
                                         "{attore} opens a shimmering arcane portal!").format(attore=N(caster))))

    _programma(120, _chiudi_varchi, andata, ritorno)


def _effetto_pass_door(caster, bersaglio, testo):
    # Fase K, nona tornata: ora ha un vero effetto - vedi world/porte.py e
    # server/conf/lockfuncs.py:porta_aperta() (lock "traverse" delle
    # uscite chiuse), che controllano proprio questo stato.
    applica_stato(caster, "attraversa_porte", 60, T("Non riesci piu' ad attraversare le porte chiuse.",
                                                    "You can no longer pass through closed doors."))
    caster.msg(magia(T("Il tuo corpo si fa etereo: potrai attraversare porte chiuse per un po'.",
                       "Your body becomes ethereal: you can pass through closed doors for a "
                       "while.")))


def _effetto_ventriloquate(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{bersaglio} dice, \"{testo}\"",
                                         "{bersaglio} says, \"{testo}\"").format(bersaglio=N(bersaglio), testo=testo)))
    caster.msg(magia(T("(in realta' sei stato/a tu a dirlo, gettando la voce)",
                       "(actually it was you who said it, throwing your voice)")))


# --- possessione (riusa world/yithian.py) -------------------------------

def _tenta_possessione(caster, npc, consente_forti):
    from world.yithian import possibilita_successo_mindtransfer
    if not npc or not npc.is_typeclass("typeclasses.npcs.NPC", exact=False):
        caster.msg(T("Puoi possedere solo un NPC.", "You can only possess an NPC."))
        return
    if npc.db.yithian_originale or npc.account:
        caster.msg(T("{npc} e' gia' occupato/a da qualcun altro.",
                     "{npc} is already occupied by someone else.").format(npc=N(npc)))
        return
    from world.pk import e_intoccabile, messaggio_intoccabile
    if e_intoccabile(npc):
        caster.msg(messaggio_intoccabile(npc))
        return
    if npc.mente_custodita:
        # Audit del 15 dicembre 2026 (MAG-7)
        caster.msg(T("La mente di {npc} e' saldamente custodita: non riesci a entrarvi.",
                     "{npc}'s mind is firmly guarded: you cannot get in.").format(npc=N(npc)))
        return
    if not consente_forti and npc.livello_per_equip() > caster.livello_per_equip():
        caster.msg(T("{npc} e' troppo forte: ti servirebbe Possessione Maggiore.",
                     "{npc} is too strong: you would need Greater Possession.").format(npc=N(npc)))
        return
    percentuale = possibilita_successo_mindtransfer(caster, npc)
    if random.uniform(0, 100) > percentuale:
        caster.msg(T("Il tentativo di possedere {npc} fallisce.",
                     "The attempt to possess {npc} fails.").format(npc=N(npc)))
        if npc.livello_per_equip() > caster.livello_per_equip():
            npc.db.ostile = True
            caster.location.msg_contents(magia(T("{npc} si risveglia furioso/a e attacca {attore}!",
                                                 "{npc} awakens in a fury and attacks {attore}!").format(npc=N(npc), attore=N(caster))))
            npc.avvia_combattimento(caster)
        return
    sessioni = caster.sessions.get()
    if not sessioni:
        return
    account = caster.account
    npc.db.yithian_originale = caster  # campo condiviso con MINDTRANSFER, vedi world/yithian.py
    npc.locks.add(f"puppet:id({account.id}) or perm(Developer)")
    caster.db.mente_altrove = npc  # il corpo resta nella stanza (MAG-7)
    caster.msg(magia(T("La tua mente scivola nel corpo di {npc}.",
                       "Your mind slips into the body of {npc}.").format(npc=N(npc))))
    account.puppet_object(sessioni[0], npc)


def _effetto_lesser_possession(caster, bersaglio, testo):
    _tenta_possessione(caster, bersaglio, consente_forti=False)


def _effetto_greater_possession(caster, bersaglio, testo):
    _tenta_possessione(caster, bersaglio, consente_forti=True)


# --- evocazioni ----------------------------------------------------------

# Audit del 15 dicembre 2026 (MAG-3): gli evocati si accumulavano senza
# tetto (8 famigli dopo 6 lanci) e ucciderli dava esperienza. Ora al
# massimo MASSIMO_EVOCATI vivi per lanciatore: oltre, il piu' vecchio
# svanisce. L'esperienza non si da' piu' (typeclasses/npcs.py).
MASSIMO_EVOCATI = 3


def _fai_posto_agli_evocati(caster):
    vivi = [e for e in (caster.db.evocati or []) if e is not None and e.pk]
    while len(vivi) >= MASSIMO_EVOCATI:
        vecchio = vivi.pop(0)
        luogo = vecchio.location
        if luogo:
            luogo.msg_contents(magia(T("{nome} svanisce: il legame con chi l'ha evocato/a si scioglie.",
                                       "{nome} fades away: the bond with whoever summoned it dissolves.").format(nome=N(vecchio))))
        vecchio.delete()
    return vivi


def _crea_alleato_temporaneo(caster, nome, livello, hp, skills, secondi_vita, bersaglio_iniziale=None):
    from evennia.utils import create, delay
    vivi = _fai_posto_agli_evocati(caster)
    alleato = _crea("typeclasses.npcs.NPC", nome, location=caster.location)
    caster.db.evocati = vivi + [alleato]
    imposta_bilingue(alleato, "desc", T("Un'entita' evocata da {attore}.",
                        "An entity summoned by {attore}.").format(attore=N(caster)))
    alleato.db.livello = livello
    alleato.db.hp_max = hp
    alleato.db.hp = hp
    alleato.db.alignment = caster.db.alignment or 0
    alleato.db.skills = dict(skills)
    alleato.db.ostile = False
    alleato.db.evocato_da = caster
    if bersaglio_iniziale and getattr(bersaglio_iniziale, "vivo", False):
        alleato.avvia_combattimento(bersaglio_iniziale)
    _programma(secondi_vita, _elimina_se_esiste, alleato)
    return alleato


def _effetto_summon_familier(caster, bersaglio, testo):
    valore = caster.db.alignment or 0
    if valore >= 350:
        nome = T("uno spirito guardiano luminoso", "a luminous guardian spirit")
    elif valore <= -350:
        nome = T("un famiglio dalle forme contorte", "a familiar of twisted shape")
    else:
        nome = T("un famiglio dall'aspetto mutevole", "a familiar of shifting appearance")
    _crea_alleato_temporaneo(caster, nome, caster.livello_per_equip(), 30,
                              {"hand_to_hand": 40}, 1800)
    caster.location.msg_contents(magia(T("{attore} evoca {nome}, che si materializza al suo fianco.",
                                         "{attore} summons {nome}, which materializes at their side.").format(attore=N(caster), nome=nome)))


def _effetto_holy_word(caster, bersaglio, testo):
    nemico = caster.db.combat_target
    _crea_alleato_temporaneo(caster, T("un angelo vendicatore", "an avenging angel"), caster.livello_per_equip() + 5, 60,
                              {"sword": 60, "hand_to_hand": 50}, 120, bersaglio_iniziale=nemico)
    caster.location.msg_contents(magia(T("{attore} evoca un angelo vendicatore in un lampo di luce sacra!",
                                         "{attore} summons an avenging angel in a flash of holy light!").format(attore=N(caster))))


def _effetto_summon(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-10): nessuno viene trascinato da fuori
    # in una stanza privata o fuori portata (nel sogno si entra sognando)
    if _arrivo_vietato(caster.location, bersaglio.location):
        caster.msg(T("{bersaglio} non puo' essere richiamato/a fin qui.",
                     "{bersaglio} cannot be summoned all the way here.").format(bersaglio=N(bersaglio)))
        return
    from world.yithian import possibilita_successo_mindtransfer
    percentuale = possibilita_successo_mindtransfer(caster, bersaglio)
    if random.uniform(0, 100) > percentuale:
        caster.msg(magia(T("{bersaglio} resiste al richiamo.",
                           "{bersaglio} resists the summons.").format(bersaglio=N(bersaglio))))
        return
    origine = bersaglio.location
    if origine:
        origine.msg_contents(T("{bersaglio} svanisce, richiamato/a altrove!",
                               "{bersaglio} vanishes, summoned elsewhere!").format(bersaglio=N(bersaglio)), exclude=[bersaglio])
    bersaglio.move_to(caster.location, quiet=True)
    bersaglio.msg(magia(T("Vieni improvvisamente trasportato/a accanto a {attore}!",
                          "You are suddenly carried to the side of {attore}!").format(attore=N(caster))))
    caster.location.msg_contents(magia(T("{bersaglio} si materializza davanti a {attore}.",
                                         "{bersaglio} materializes before {attore}.").format(bersaglio=N(bersaglio), attore=N(caster))), exclude=[bersaglio])


# --- incantamento oggetti (riusa lo spirito di world/forgiatura.py) -------

def _effetto_enchant_weapon(caster, bersaglio, testo):
    from world.equipment import arma_equipaggiata
    arma = arma_equipaggiata(caster)
    if not arma:
        caster.msg(T("Devi impugnare un'arma per incantarla.", "You must wield a weapon to enchant it."))
        return
    tentativi = (arma.db.tentativi_incantamento or 0)
    rischio = max(5, 40 - caster.skill_rating("enchant_weapon") // 3 + tentativi * 5)
    if random.randint(1, 100) <= rischio:
        arma.db.condizione = max(0, _condizione(arma) - random.randint(15, 30))
        caster.location.msg_contents(magia(T("L'incantesimo destabilizza {arma}, danneggiandola!",
                                             "The spell destabilizes {arma}, damaging it!").format(arma=N(arma))))
        return
    arma.db.livello = (arma.db.livello or 1) + 1
    arma.db.bonus_danno = (arma.db.bonus_danno or 0) + 1
    arma.db.tentativi_incantamento = tentativi + 1
    caster.location.msg_contents(magia(T("{arma} risplende per un istante: e' piu' potente di prima!",
                                         "{arma} glows for an instant: it is more powerful than before!").format(arma=N(arma))))


def _effetto_enchant_armor(caster, bersaglio, testo):
    equip = caster.db.equip or {}
    corazza = next((o for o in equip.values() if o and o.db.classe_armatura), None)
    if not corazza:
        caster.msg(T("Devi indossare un'armatura per incantarla.", "You must wear armor to enchant it."))
        return
    tentativi = (corazza.db.tentativi_incantamento or 0)
    rischio = max(5, 40 - caster.skill_rating("enchant_armor") // 3 + tentativi * 5)
    if random.randint(1, 100) <= rischio:
        corazza.db.condizione = max(0, _condizione(corazza) - random.randint(15, 30))
        caster.location.msg_contents(magia(T("L'incantesimo destabilizza {corazza}, danneggiandola!",
                                             "The spell destabilizes {corazza}, damaging it!").format(corazza=N(corazza))))
        return
    corazza.db.livello = (corazza.db.livello or 1) + 1
    corazza.db.classe_armatura = (corazza.db.classe_armatura or 0) + 1
    corazza.db.tentativi_incantamento = tentativi + 1
    caster.location.msg_contents(magia(T("{corazza} risplende per un istante: e' piu' resistente di prima!",
                                         "{corazza} glows for an instant: it is sturdier than before!").format(corazza=N(corazza))))


def _effetto_brand(caster, bersaglio, testo):
    from world.equipment import arma_equipaggiata
    arma = bersaglio if getattr(bersaglio, "db", None) and bersaglio.db.tipo_arma else arma_equipaggiata(caster)
    if not arma or not arma.db.tipo_arma:
        caster.msg(T("Devi indicare un'arma da marchiare.", "You must name a weapon to brand."))
        return
    if arma.db.marchio:
        caster.msg(T("{arma} porta gia' il marchio {v2}.",
                     "{arma} already bears the brand of {v2}.").format(arma=N(arma), v2=nome_marchio(arma.db.marchio)))
        return
    if random.randint(1, 100) <= 20:
        caster.location.msg_contents(magia(T("L'energia del marchio va fuori controllo: {arma} viene distrutta!",
                                             "The energy of the brand spins out of control: {arma} is destroyed!").format(arma=N(arma))))
        arma.delete()
        return
    marchio = random.choice(list(MARCHI))
    arma.db.marchio = marchio
    arma.db.bonus_danno = (arma.db.bonus_danno or 0) + 2
    caster.location.msg_contents(magia(T("{arma} arde per un istante e ne emerge marchiata di {marchio}.",
                                         "{arma} blazes for an instant and emerges branded with {marchio}.").format(arma=N(arma), marchio=nome_marchio(marchio))))


# --- creazione di oggetti --------------------------------------------

def _crea_oggetto_consumabile(location, key, desc, cibo=None, bevanda=None):
    from evennia.utils import create
    oggetto = _crea("typeclasses.objects.Object", key, location=location)
    imposta_bilingue(oggetto, "desc", desc)
    if cibo is not None:
        oggetto.db.cibo = cibo
    if bevanda is not None:
        oggetto.db.bevanda = bevanda
    return oggetto


def _effetto_create_food(caster, bersaglio, testo):
    _crea_oggetto_consumabile(caster, T("un fagotto di frutta e verdura", "a bundle of fruit and vegetables"),
                               T("Frutta e verdura fresca, appena creata dal nulla.",
                                 "Fresh fruit and vegetables, just created out of nothing."), cibo=20)
    caster.location.msg_contents(magia(T("{attore} forma un fagotto di cibo dal nulla.",
                                         "{attore} forms a bundle of food out of nothing.").format(attore=N(caster))))


def _effetto_create_buffet(caster, bersaglio, testo):
    numero = 2 + caster.skill_rating("create_buffet") // 30
    for _ in range(numero):
        _crea_oggetto_consumabile(caster, T("un fagotto di frutta e verdura",
                                            "a bundle of fruit and vegetables"),
                                   T("Frutta e verdura fresca, appena creata dal nulla.",
                                     "Fresh fruit and vegetables, just created out of nothing."), cibo=20)
    caster.location.msg_contents(magia(T("{attore} fa apparire un intero banchetto dal nulla!",
                                         "{attore} conjures an entire banquet out of nothing!").format(attore=N(caster))))


def _effetto_create_water(caster, bersaglio, testo):
    if not getattr(bersaglio, "db", None) or bersaglio.db.tipo_arma or bersaglio.db.classe_armatura:
        caster.msg(T("Ti serve un contenitore vuoto.", "You need an empty container."))
        return
    bersaglio.db.bevanda = 15
    caster.msg(magia(T("{bersaglio} si riempie d'acqua limpida.",
                       "{bersaglio} fills with clear water.").format(bersaglio=N(bersaglio))))


def _effetto_create_spring(caster, bersaglio, testo):
    from evennia.utils import delay
    sorgente = _crea_oggetto_consumabile(
        caster.location, T("una sorgente scintillante", "a sparkling spring"),
        T("Una sorgente magica d'acqua limpida, sgorgata dal nulla.",
          "A magical spring of clear water, welling up out of nothing."), bevanda=999,
    )
    caster.location.msg_contents(magia(T("{attore} evoca una sorgente d'acqua scintillante dal terreno.",
                                         "{attore} calls forth a sparkling spring of water from the ground.").format(attore=N(caster))))
    _programma(600, _elimina_se_esiste, sorgente)


# Audit del 15 dicembre 2026 (MAG-19): la pozione di Crea Pozione portava
# db.pozione_spell, ma nessuno lo leggeva e non si poteva bere. Ora si beve
# con DRINK (world/sopravvivenza.py:bevi chiama effetto_pozione) e libera
# l'incantesimo su chi la beve. Entrano in una pozione solo gli incantesimi
# che hanno senso su se stessi: niente ostili, niente che chieda un testo o
# un oggetto, e niente di quelli qui sotto (bersagli lontani o PNG).
POZIONI_ESCLUSE = {
    "create_potion", "gate", "summon", "summon_old", "teleport", "incognito",
    "animate_weapon", "charm_person", "lesser_possession", "greater_possession",
    # Audit del 15 dicembre 2026 (MAG-12): non piu' ostile, ma si offre solo a un altro
    "wolfbite",
}


def _adatto_a_pozione(spell_id):
    voce = SPELLS.get(spell_id)
    return bool(voce) and spell_id not in POZIONI_ESCLUSE and not voce.get("ostile") \
        and not voce.get("richiede_testo") and not voce.get("solo_oggetti")


def effetto_pozione(personaggio, spell_id):
    """Libera su chi beve l'incantesimo racchiuso in una pozione (DRINK).
    Programmata con un breve ritardo da bevi(), per arrivare dopo «Bevi
    ...»; gli errori si registrano subito (MAG-20)."""
    try:
        if not getattr(personaggio, "pk", None) or personaggio.location is None:
            return
        if not _adatto_a_pozione(spell_id):
            personaggio.msg(T("La pozione ha un sapore amaro, ma non succede nulla.",
                              "The potion tastes bitter, but nothing happens."))
            return
        personaggio.msg(magia(T("La pozione libera dentro di te {incantesimo}.",
                                "The potion releases {incantesimo} within you.").format(
            incantesimo=nome_incantesimo(spell_id))))
        bersaglio = personaggio if SPELLS[spell_id].get("bersaglio_richiesto") else None
        _esegui_effetto(spell_id, personaggio, bersaglio, None)
    except Exception:
        _segnala_errore(f"effetto_pozione({spell_id!r})", personaggio)  # non tradurre


def _effetto_create_potion(caster, bersaglio, testo):
    conosciuti = [sid for sid, dati in SPELLS.items()
                  if dati["skill_richiesta"] in (caster.db.skills or {}) and _adatto_a_pozione(sid)]
    spell_id = random.choice(conosciuti) if conosciuti else None
    nome_effetto = nome_incantesimo(spell_id) if spell_id else T("un effetto sconosciuto",
                                                                 "an unknown effect")
    pozione = _crea("typeclasses.objects.Object", T("una pozione magica", "a magic potion"), location=caster)
    imposta_bilingue(pozione, "desc", T("Un liquido dai riflessi cangianti. Sembra contenere l'incantesimo "
                        "{nome_effetto}.",
                        "A liquid with shimmering, shifting hues. It seems to contain the spell "
                        "{nome_effetto}.").format(nome_effetto=nome_effetto))
    pozione.db.pozione_spell = spell_id
    pozione.db.bevanda = 1  # si beve con DRINK (MAG-19)
    caster.msg(magia(T("Mescoli erbe e ingredienti: ottieni {pozione}!",
                       "You mix herbs and ingredients: you obtain {pozione}!").format(pozione=N(pozione))))


# --- famiglia Controllo del Corpo (Fase K, settima tornata) ------------

def _effetto_asceticism(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_stato(bersaglio, "ascetismo", 600,
                  T("{bersaglio} torna ad avvertire fame e sete.",
                    "{bersaglio} feels hunger and thirst again.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} non sentira' piu' fame ne' sete per un po'.",
                                         "{bersaglio} will not feel hunger or thirst for a while.").format(bersaglio=N(bersaglio))))


def _effetto_burden_of_blubber(caster, bersaglio, testo):
    applica_stato(bersaglio, "obeso", 300, None)
    applica_buff_temporaneo(bersaglio, "mod_temp_dex", -6, 300,
                             T("{bersaglio} ritrova la propria agilita'.",
                               "{bersaglio} regains their agility.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si gonfia improvvisamente di grasso!",
                                         "{bersaglio} suddenly swells with fat!").format(bersaglio=N(bersaglio))))


def _effetto_slender_lines(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "obeso"):
        caster.msg(T("{bersaglio} non soffre di questo problema.",
                     "{bersaglio} does not suffer from this problem.").format(bersaglio=N(bersaglio)))
        return
    rimuovi_stato(bersaglio, "obeso")
    for script in bersaglio.scripts.get("buff_mod_temp_dex"):
        script.delete()
    bersaglio.db.mod_temp_dex = 0
    caster.location.msg_contents(magia(T("{bersaglio} perde all'istante ogni traccia di grasso in eccesso.",
                                         "{bersaglio} instantly loses every trace of excess fat.").format(bersaglio=N(bersaglio))))


def _effetto_burning_thirst(caster, bersaglio, testo):
    bersaglio.db.sete = min(100, (bersaglio.db.sete or 0) + 70)
    caster.location.msg_contents(magia(T("{bersaglio} sente la gola seccarsi all'improvviso!",
                                         "{bersaglio} feels their throat suddenly go dry!").format(bersaglio=N(bersaglio))))


def _effetto_gnawing_hunger(caster, bersaglio, testo):
    bersaglio.db.appetito = min(100, (bersaglio.db.appetito or 0) + 70)
    caster.location.msg_contents(magia(T("Una fame feroce assale improvvisamente {bersaglio}!",
                                         "A ferocious hunger suddenly seizes {bersaglio}!").format(bersaglio=N(bersaglio))))


def _effetto_change_size(caster, bersaglio, testo):
    bersaglio = caster
    if testo and testo.strip().lower() in ("maggiore", "grande", "larger"):
        applica_buff_temporaneo(bersaglio, "mod_temp_str", 4, 180,
                                 T("{bersaglio} torna alla propria taglia normale.",
                                   "{bersaglio} returns to their normal size.").format(bersaglio=N(bersaglio)))
        applica_buff_temporaneo(bersaglio, "mod_temp_dex", -2, 180, None)
        caster.location.msg_contents(magia(T("{bersaglio} cresce visibilmente di taglia!",
                                             "{bersaglio} visibly grows in size!").format(bersaglio=N(bersaglio))))
    else:
        applica_buff_temporaneo(bersaglio, "mod_temp_dex", 4, 180,
                                 T("{bersaglio} torna alla propria taglia normale.",
                                   "{bersaglio} returns to their normal size.").format(bersaglio=N(bersaglio)))
        applica_buff_temporaneo(bersaglio, "mod_temp_str", -2, 180, None)
        caster.location.msg_contents(magia(T("{bersaglio} si rimpicciolisce visibilmente!",
                                             "{bersaglio} visibly shrinks!").format(bersaglio=N(bersaglio))))


def _effetto_free_grog(caster, bersaglio, testo):
    applica_stato(bersaglio, "ubriaco", 180, None)
    applica_buff_temporaneo(bersaglio, "bonus_colpire", -10, 180,
                             T("{bersaglio} torna sobrio/a.",
                               "{bersaglio} sobers up.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} barcolla, improvvisamente ubriaco/a fradicio/a!",
                                         "{bersaglio} staggers, suddenly blind drunk!").format(bersaglio=N(bersaglio))))


def _effetto_ghastly_sobriety(caster, bersaglio, testo):
    if ha_stato(bersaglio, "ubriaco"):
        rimuovi_stato(bersaglio, "ubriaco")
        for script in bersaglio.scripts.get("buff_bonus_colpire"):
            script.delete()
        bersaglio.db.bonus_colpire = 0
    applica_buff_temporaneo(bersaglio, "bonus_colpire", -3, 120,
                             T("{bersaglio} smaltisce finalmente il mal di testa.",
                               "{bersaglio} finally gets over the headache.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} torna di colpo sobrio/a - con un terribile mal di testa.",
                                         "{bersaglio} suddenly sobers up - with a terrible headache.").format(bersaglio=N(bersaglio))))


def _effetto_hallucinate(caster, bersaglio, testo):
    applica_stato(bersaglio, "allucinato", 60,
                  T("{bersaglio} smette finalmente di vedere cose che non ci sono.",
                    "{bersaglio} finally stops seeing things that are not there.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Lo sguardo di {bersaglio} si perde in visioni che nessun altro vede.",
                                         "The gaze of {bersaglio} is lost in visions no one else can see.").format(bersaglio=N(bersaglio))))
    # "bringing figments of their imagination to life": un giocatore ne vede
    # subito una (mondo vivo, 23 dicembre 2026: world/allucinazioni.py)
    if bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
        from world.allucinazioni import provoca
        provoca(bersaglio, grado=2)


def _effetto_relax(caster, bersaglio, testo):
    applica_stato(bersaglio, "rilassato", 180,
                  T("{bersaglio} torna alla propria normale fragilita' mentale.",
                    "{bersaglio} returns to their usual mental frailty.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si distende, piu' resistente all'orrore.",
                                         "{bersaglio} relaxes, more resistant to horror.").format(bersaglio=N(bersaglio))))


# --- meteo -------------------------------------------------------------

def _effetto_control_weather(caster, bersaglio, testo):
    # Dal 23 dicembre 2026 cambia il tempo dell'intera area, come nella
    # fonte ("the current weather conditions"), e lo vede chiunque sia
    # all'aperto: vedi world/meteo.py. Prima segnava solo la stanza.
    from world import meteo

    area = meteo.area_di(caster.location)
    if area is None:
        caster.msg(magia(T("Tendi le mani verso l'alto, ma qui non c'e' un cielo che possa obbedirti.",
                           "You raise your hands, but there is no sky here to obey you.")))
        return
    peggio = (testo or "").strip().lower() in ("peggiore", "peggio", "worse")
    caster.location.msg_contents(
        magia(T("{attore} alza le mani e parla al cielo, che ascolta.",
                "{attore} raises their hands and speaks to the sky, and it listens.")),
        mapping={"attore": caster})
    cambiato = meteo.peggiora(area) if peggio else meteo.migliora(area)
    if not cambiato:
        caster.msg(magia(T("Il tempo e' gia' come lo volevi: restera' cosi' ancora per un po'.",
                           "The weather is already as you wanted it: it will stay that way a little longer.")))
    elif meteo.area_aperta(caster.location) is None:
        caster.msg(magia(T("Da qui non lo vedi, ma la' fuori il tempo e' cambiato.",
                           "You cannot see it from here, but outside the weather has changed.")))


def _manca_il_maltempo(caster):
    """Per gli incantesimi che scendono dal cielo (helps/call_lightning.txt
    e helps/acid_rain.txt): serve essere all'aperto, e col maltempo. Se
    manca qualcosa lo dice a chi lancia e ritorna vero."""
    from world import meteo

    area = meteo.area_aperta(caster.location)
    if area is None:
        caster.msg(T("Devi essere all'aperto perche' questo incantesimo funzioni.",
                     "You must be outdoors for this spell to work."))
        return True
    if not meteo.maltempo(area):
        caster.msg(T("Il cielo e' troppo tranquillo: serve il maltempo perche' questo incantesimo funzioni.",
                     "The sky is too calm: this spell needs bad weather to work."))
        return True
    return False


# ==========================================================================
# Fase K, ottava tornata: i "fratelli" delle famiglie di incantesimi
# Necromanzia/Magia Divina/Magia Onirica/Magia Mentale/Via della Natura/
# Via del Duellante/Taumaturgia/Magia degli Antichi - vedi world/spells.py
# per la nota introduttiva e i riferimenti alla fonte di ciascuno.
# ==========================================================================

# --- Necromanzia ----------------------------------------------------------

def _crea_non_morto_obbediente(caster, cadavere, nome):
    """Base condivisa di Anima Morto/Mummifica: rianima un cadavere in un
    servo obbediente, riusando lo stesso schema di alleato temporaneo gia'
    scritto per Familiare/Parola Sacra invece di duplicarlo. Durata lunga
    (2 ore) perche' qui non e' un evocato "di supporto" ma un vero servitore."""
    if not cadavere or not cadavere.is_typeclass("typeclasses.objects.Corpse", exact=False):
        caster.msg(T("Puoi lanciare questo incantesimo solo su un cadavere.",
                     "You can cast this spell only on a corpse."))
        return
    origine = N(cadavere)  # audit del 15 dicembre 2026 (MAG-17): nome nelle due lingue
    cadavere.delete()
    rating = caster.skill_rating("necromancy")
    servo = _crea_alleato_temporaneo(
        caster, nome, caster.livello_per_equip(), 40 + rating,
        {"hand_to_hand": 30 + rating // 2}, 7200,
    )
    servo.db.non_morto = True  # Fase K, decima tornata: bersaglio valido per Esorcismo/Benedizione Oscura
    caster.location.msg_contents(magia(T("{origine} si rialza come {servo}, totalmente obbediente a {attore}.",
                                         "{origine} rises again as {servo}, utterly obedient to {attore}.").format(origine=origine, servo=N(servo), attore=N(caster))))


def _effetto_animate_dead(caster, bersaglio, testo):
    _crea_non_morto_obbediente(caster, bersaglio, T("uno zombie senz'anima", "a soulless zombie"))


def _effetto_mummify(caster, bersaglio, testo):
    _crea_non_morto_obbediente(caster, bersaglio, T("una mummia bendata", "a bandaged mummy"))


def _effetto_lich(caster, bersaglio, testo):
    # La fonte stessa segnala questo incantesimo come disabilitato
    # ("NOTE: This spell is currently disabled") - onorato qui invece di
    # implementarlo comunque: diventare Lich resta possibile solo tramite
    # il comando SUBRACE riservato allo staff (world/sottorazze.py).
    caster.msg(
        T("Inizi a pronunciare il rituale, ma qualcosa blocca l'incantesimo a "
          "meta': questo potere resta oltre la tua portata per ora.",
          "You begin to intone the ritual, but something blocks the spell halfway: "
          "this power remains beyond your reach for now.")
    )


def _effetto_darkness(caster, bersaglio, testo):
    # Fase K, sedicesima tornata: ora un vero effetto sulla STANZA
    # (world/illuminazione.py), non piu' un "cieco" applicato a tutti i
    # presenti (semplificazione della sesta tornata, di prima che
    # esistesse un sistema di illuminazione) - questo e' cio' che rende
    # INFRAVISIONE davvero utile contro Oscurita', come conferma la
    # fonte (guides_advice.txt: "The room is affected by magical
    # darkness. Get the spell infravision").
    applica_stato(caster.location, "buio_magico", 30, None)
    caster.location.msg_contents(magia(
        T("{attore} scatena un'ondata di oscurita' magica: la stanza sprofonda nel "
          "buio piu' totale!",
          "{attore} unleashes a wave of magical darkness: the room sinks into "
          "utter blackness!").format(attore=N(caster))
    ))


def _effetto_desecrate(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} profana la stanza: un'aura malvagia impregna ogni cosa!",
                                         "{attore} desecrates the room: an evil aura permeates everything!").format(attore=N(caster))))
    for presente in list(caster.location.contents):
        if not _aggredibile_ad_area(caster, presente):
            continue
        if (presente.db.alignment or 0) > 100:
            danno = random.randint(8, 16)
            presente.msg(pericolo(T("Il terreno sconsacrato ti brucia l'anima per {danno} danni!",
                                    "The desecrated ground burns your soul for {danno} damage!").format(danno=danno)))
            morto = presente.subisci_danno(danno, fisico=False)
            if morto:
                from world.combat import gestisci_morte
                gestisci_morte(presente, caster)


def _effetto_soul_blade(caster, bersaglio, testo):
    from evennia.utils import create
    spada = _crea("typeclasses.objects.Object", T("una lama dell'anima", "a soul blade"), location=caster)
    imposta_bilingue(spada, "desc", T("Una spada forgiata dalla stessa essenza spirituale di chi l'ha evocata.",
                      "A sword forged from the very spiritual essence of the one who summoned "
                      "it."))
    spada.db.slot = "arma"
    spada.db.tipo_arma = "sword"
    spada.db.dado_min = 2
    spada.db.dado_max = 8
    rating = caster.skill_rating("necromancy")
    spada.db.bonus_danno = 1 + rating // 25
    spada.db.livello = caster.livello_per_equip()
    from world.equipment import CONDIZIONE_INIZIALE
    spada.db.condizione = CONDIZIONE_INIZIALE
    caster.msg(magia(T("Dal tuo stesso spirito prende forma {spada}.",
                       "From your own spirit, {spada} takes shape.").format(spada=N(spada))))


def _effetto_doppelganger(caster, bersaglio, testo):
    sosia = _crea_alleato_temporaneo(
        caster, T("un sosia non-morto di {attore}", "an undead double of {attore}").format(attore=N(caster)), caster.livello_per_equip(), 35,
        {"hand_to_hand": 35}, 3600,
    )
    sosia.db.non_morto = True
    caster.location.msg_contents(magia(T("{attore} plasma dalla propria ombra {sosia}.",
                                         "{attore} shapes {sosia} from their own shadow.").format(attore=N(caster), sosia=N(sosia))))


def _effetto_spring_of_blood(caster, bersaglio, testo):
    from evennia.utils import create, delay
    fontana = _crea("typeclasses.objects.Object", T("una sorgente di sangue fresco", "a spring of fresh blood"), location=caster.location)
    imposta_bilingue(fontana, "desc", T("Un magico zampillo di sangue fresco, che presto si prosciughera'.",
                        "A magical spurt of fresh blood, which will soon run dry."))
    fontana.db.bevanda = 25
    _programma(600, _elimina_se_esiste, fontana)
    caster.location.msg_contents(magia(T("{attore} evoca {fontana}, che presto si prosciughera'.",
                                         "{attore} calls forth {fontana}, which will soon run dry.").format(attore=N(caster), fontana=N(fontana))))


def _effetto_fist_of_azathoth(caster, bersaglio, testo):
    rating = caster.skill_rating("necromancy")
    probabilita_morte_istantanea = min(15, 3 + rating // 15)
    if random.uniform(0, 100) <= probabilita_morte_istantanea:
        caster.location.msg_contents(magia(
            T("{attore} scandisce il Pugno di Azathoth: {bersaglio} viene annientato/a "
              "all'istante!",
              "{attore} intones the Fist of Azathoth: {bersaglio} is annihilated "
              "instantly!").format(attore=N(caster), bersaglio=N(bersaglio))
        ))
        morto = bersaglio.subisci_danno(bersaglio.db.hp_max or 999, fisico=False)
        if morto:
            from world.combat import gestisci_morte
            gestisci_morte(bersaglio, caster)
        return
    danno = random.randint(25, 45)
    _infliggi_danno_magico(caster, bersaglio, danno, T("e' investito/a dal Pugno di Azathoth",
                                                       "is struck by the Fist of Azathoth"))


def _effetto_unrest(caster, bersaglio, testo):
    cadaveri = [o for o in caster.location.contents if o.is_typeclass("typeclasses.objects.Corpse", exact=False)]
    if not cadaveri:
        caster.msg(T("L'aura di inquietudine si diffonde, ma non ci sono cadaveri da "
                     "risvegliare qui.",
                     "The aura of unease spreads, but there are no corpses to awaken here."))
        return
    caster.location.msg_contents(magia(T("{attore} diffonde un'aura maligna: l'aria stessa sembra fremere di "
                                         "malvagita'!",
                                         "{attore} spreads a malign aura: the very air seems to quiver with "
                                         "wickedness!").format(attore=N(caster))))
    for cadavere in cadaveri:
        if random.randint(1, 100) <= 40:
            origine = N(cadavere)  # audit del 15 dicembre 2026 (MAG-17)
            cadavere.delete()
            mostro = _crea_alleato_temporaneo(
                caster, T("uno zombie rianimato spontaneamente", "a spontaneously reanimated zombie"), caster.livello_per_equip(), 30,
                {"hand_to_hand": 25}, 1800,
            )
            mostro.db.ostile = True
            mostro.db.evocato_da = None
            # risponde a chi li ha scatenati: regole PK (world/pk.py:responsabile)
            # e niente esperienza a chi li uccide (audit del 15 dicembre 2026, MAG-5)
            mostro.db.scatenato_da = caster
            caster.location.msg_contents(magia(T("{origine} si rialza da solo/a come {mostro}, ostile a chiunque!",
                                                 "{origine} rises on its own as {mostro}, hostile to everyone!").format(origine=origine, mostro=N(mostro))))


# --- Magia Divina -----------------------------------------------------

def _effetto_mortalize(caster, bersaglio, testo):
    if not (bersaglio.account and bersaglio.account.check_permstring("Builder")):
        # Audit del 15 dicembre 2026 (LIN-11f): lo staff e' «Immortale», non «Antico»
        caster.msg(T("{bersaglio} non e' un Immortale: l'incantesimo non ha alcun effetto.",
                     "{bersaglio} is not an Immortal: the spell has no effect.").format(bersaglio=N(bersaglio)))
        return
    # Nessuna vera invulnerabilita' da staff esiste in questo porting (il
    # combattimento non controlla mai i permessi): l'incantesimo resta
    # percio' un marcatore narrativo pronto per un futuro sistema, non ha
    # una conseguenza meccanica aggiuntiva da rimuovere - semplificazione
    # dichiarata esplicitamente.
    applica_stato(bersaglio, "mortalizzato", 300, T("{bersaglio} riacquista la propria natura divina.",
                                                    "{bersaglio} regains their divine nature.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} pronuncia Mortalizza su {bersaglio}: per un momento, sembra "
                                         "piu' fragile.",
                                         "{attore} pronounces Mortalize on {bersaglio}: for a moment, they seem "
                                         "more fragile.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_summon_old(caster, bersaglio, testo):
    if _arrivo_vietato(caster.location, bersaglio.location):
        # Audit del 15 dicembre 2026 (MAG-10): come Evocazione
        caster.msg(T("{bersaglio} non puo' essere richiamato/a fin qui.",
                     "{bersaglio} cannot be summoned all the way here.").format(bersaglio=N(bersaglio)))
        return
    if not (bersaglio.account and bersaglio.account.check_permstring("Builder")):
        # Audit del 15 dicembre 2026 (LIN-11f): lo staff e' «Immortale», non «Antico»
        caster.msg(T("{bersaglio} non e' un Immortale: l'incantesimo non ha alcun effetto.",
                     "{bersaglio} is not an Immortal: the spell has no effect.").format(bersaglio=N(bersaglio)))
        return
    origine = bersaglio.location
    if origine:
        origine.msg_contents(T("{bersaglio} svanisce in un lampo, richiamato/a altrove!",
                               "{bersaglio} vanishes in a flash, summoned elsewhere!").format(bersaglio=N(bersaglio)), exclude=[bersaglio])
    bersaglio.move_to(caster.location, quiet=True)
    bersaglio.msg(magia(T("Vieni improvvisamente trascinato/a accanto a {attore}!",
                          "You are suddenly dragged to the side of {attore}!").format(attore=N(caster))))
    caster.location.msg_contents(magia(T("{bersaglio} si materializza davanti a {attore}.",
                                         "{bersaglio} materializes before {attore}.").format(bersaglio=N(bersaglio), attore=N(caster))), exclude=[bersaglio])


def _effetto_soul_guard(caster, bersaglio, testo):
    # world/esperienza.py legge db.alignment per il moltiplicatore XP, ma
    # nessuna azione di gioco lo MODIFICA mai dinamicamente in questo
    # porting (resta fisso al valore di creazione) - non esiste quindi
    # ancora nulla da proteggere per davvero: come per Mortalizza, un
    # marcatore pronto per un futuro sistema di deriva d'allineamento,
    # semplificazione dichiarata esplicitamente.
    applica_stato(bersaglio, "anima_protetta", 1800, T("La Guardia dell'Anima di {bersaglio} svanisce.",
                                                       "The Soul Guard of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} avvolge l'anima di {bersaglio} in un velo protettivo.",
                                         "{attore} wraps the soul of {bersaglio} in a protective veil.").format(attore=N(caster), bersaglio=N(bersaglio))))


# --- Magia Onirica (si aggancia a world/dreamlands.py) ---------------------
# Il testo viene prima di move_to, che mostra gia' la stanza d'arrivo: rifare
# at_look qui la faceva comparire due volte (corretto il 23 dicembre 2026).

def _effetto_trance(caster, bersaglio, testo):
    # world/dreamlands.py:CmdDream legge questo stato per un bonus reale
    # alla probabilita' di sognare (BONUS_TRANCE) - prima non veniva mai
    # controllato da nessuna parte (gap trovato dall'audit).
    applica_stato(bersaglio, "trance", 600, T("L'effetto di Trance su {bersaglio} svanisce.",
                                              "The effect of Trance on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    bersaglio.msg(onirico(T("La tua mente si affina: sognare ti sembra ora piu' facile e naturale.",
                            "Your mind sharpens: dreaming now seems easier and more natural.")))


def _effetto_true_dreaming(caster, bersaglio, testo):
    from world.dreamlands import get_crocevia
    crocevia = get_crocevia()
    if not crocevia:
        caster.msg(T("Il sogno non prende forma: le Dreamlands non sono ancora state "
                     "costruite.",
                     "The dream does not take shape: the Dreamlands have not been built yet."))
        return
    caster.location.msg_contents(onirico(T("{bersaglio} si dissolve in vortici di colore, trascinato/a nel proprio "
                                           "sogno!",
                                           "{bersaglio} dissolves into swirls of color, drawn into their own dream!").format(bersaglio=N(bersaglio))), exclude=[bersaglio])
    bersaglio.msg(onirico(T("Il mondo si dissolve: sei altrove, in un luogo che esiste solo perche' "
                            "lo sogni.",
                            "The world dissolves: you are elsewhere, in a place that exists only "
                            "because you dream it.")))
    bersaglio.move_to(crocevia, quiet=True, move_type="teleport")


def _effetto_rude_awakening(caster, bersaglio, testo):
    from world.dreamlands import in_dreamlands
    if not in_dreamlands(bersaglio.location):
        caster.msg(T("{bersaglio} non sta sognando.",
                     "{bersaglio} is not dreaming.").format(bersaglio=N(bersaglio)))
        return
    destinazione = bersaglio.db.recall_room or bersaglio.db.respawn_room
    if not destinazione:
        caster.msg(onirico(T("{bersaglio} si sveglia di soprassalto, ma non ha un posto dove tornare.",
                             "{bersaglio} wakes with a start, but has nowhere to return to.").format(bersaglio=N(bersaglio))))
        return
    bersaglio.msg(onirico(T("Vieni strappato/a bruscamente dal sogno, il cuore che batte forte.",
                            "You are torn abruptly from the dream, your heart pounding.")))
    bersaglio.move_to(destinazione, quiet=True, move_type="teleport")
    caster.location.msg_contents(magia(T("{attore} pronuncia Risveglio Brusco: {bersaglio} scompare di colpo.",
                                         "{attore} pronounces Rude Awakening: {bersaglio} suddenly disappears.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_recurring_dream(caster, bersaglio, testo):
    from world.dreamlands import in_dreamlands, get_crocevia
    if in_dreamlands(bersaglio.location):
        caster.msg(T("{bersaglio} sta gia' sognando.",
                     "{bersaglio} is already dreaming.").format(bersaglio=N(bersaglio)))
        return
    destinazione = bersaglio.db.ultimo_sogno or get_crocevia()
    if not destinazione:
        caster.msg(T("Il sogno non prende forma: le Dreamlands non sono ancora state "
                     "costruite.",
                     "The dream does not take shape: the Dreamlands have not been built yet."))
        return
    caster.location.msg_contents(onirico(T("{bersaglio} scivola via, riportato/a nel proprio sogno di prima!",
                                           "{bersaglio} slips away, carried back into their previous dream!").format(bersaglio=N(bersaglio))), exclude=[bersaglio])
    bersaglio.msg(onirico(T("Il sogno ricomincia esattamente da dove l'avevi lasciato.",
                            "The dream begins again exactly where you left it.")))
    bersaglio.move_to(destinazione, quiet=True, move_type="teleport")


def _effetto_enchanted_sleep(caster, bersaglio, testo):
    from world.dreamlands import get_crocevia
    crocevia = get_crocevia()
    applica_stato(bersaglio, "addormentato", 60, T("{bersaglio} si risveglia.",
                                                   "{bersaglio} wakes up.").format(bersaglio=N(bersaglio)))
    if crocevia:
        bersaglio.msg(onirico(T("Sprofondi in un sonno profondissimo e ti ritrovi subito immerso/a in un "
                                "sogno sicuro e tranquillo.",
                                "You sink into the deepest sleep and at once find yourself immersed in a "
                                "safe, peaceful dream.")))
        bersaglio.move_to(crocevia, quiet=True, move_type="teleport")
    else:
        bersaglio.msg(onirico(T("Sprofondi in un sonno profondissimo e senza sogni.",
                                "You sink into the deepest, dreamless sleep.")))
    caster.location.msg_contents(magia(T("{attore} lancia Sonno Incantato su {bersaglio}.",
                                         "{attore} casts Enchanted Sleep on {bersaglio}.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_accursed_sleep(caster, bersaglio, testo):
    from world.dreamlands import get_crocevia
    crocevia = get_crocevia()
    applica_stato(bersaglio, "addormentato", 60, T("{bersaglio} si risveglia di soprassalto.",
                                                   "{bersaglio} wakes with a start.").format(bersaglio=N(bersaglio)))
    applica_stato(bersaglio, "impaurito", 90, None)
    if crocevia:
        bersaglio.msg(orrore(T("Sprofondi in un sonno immediato e ti ritrovi intrappolato/a in un "
                               "incubo terribile!",
                               "You sink instantly into sleep and find yourself trapped in a terrible "
                               "nightmare!")))
        bersaglio.move_to(crocevia, quiet=True, move_type="teleport")
    else:
        bersaglio.msg(orrore(T("Sprofondi in un sonno immediato, tormentato/a da un incubo terribile.",
                               "You sink instantly into sleep, tormented by a terrible nightmare.")))
    caster.location.msg_contents(magia(T("{attore} lancia Sonno Maledetto su {bersaglio}!",
                                         "{attore} casts Accursed Sleep on {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))


# --- Magia Mentale ---------------------------------------------------------

def _effetto_astral_walk(caster, bersaglio, testo):
    if ha_stato(caster, "astrale"):
        caster.msg(T("Sei gia' distaccato/a nel tuo corpo astrale.",
                     "You are already detached in your astral body."))
        return
    applica_stato(caster, "astrale", 3600, None)
    caster.msg(magia(
        T("Ti distacchi dal tuo corpo fisico: puoi ancora muoverti e guardarti "
          "attorno, ma la maggior parte delle creature non puo' piu' colpirti - "
          "salvo Esplosione Astrale. Usa RETURN per tornare al tuo corpo.",
          "You detach from your physical body: you can still move and look around, "
          "but most creatures can no longer strike you - except with Astral Blast. "
          "Use RETURN to go back to your body.")
    ))


def _effetto_astral_blast(caster, bersaglio, testo):
    if not ha_stato(bersaglio, "astrale"):
        caster.msg(T("{bersaglio} non e' in forma astrale: questo incantesimo non ha effetto.",
                     "{bersaglio} is not in astral form: this spell has no effect.").format(bersaglio=N(bersaglio)))
        return
    danno = random.randint(10, 20)
    caster.location.msg_contents(magia(T("{attore} scaglia un'Esplosione Astrale contro il corpo astrale di "
                                         "{bersaglio}!",
                                         "{attore} hurls an Astral Blast at the astral body of {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))
    morto = bersaglio.subisci_danno(danno, fisico=False)
    if morto:
        from world.combat import gestisci_morte
        gestisci_morte(bersaglio, caster)


def _effetto_mind_meld(caster, bersaglio, testo):
    danno = random.randint(8, 16)
    _infliggi_danno_magico(caster, bersaglio, danno, T("si contorce sotto un colpo psionico",
                                                       "writhes under a psionic blow"))
    applica_buff_temporaneo(bersaglio, "mod_temp_int", -5, 120,
                             T("La mente di {bersaglio} torna limpida.",
                               "The mind of {bersaglio} clears again.").format(bersaglio=N(bersaglio)))


# --- Via della Natura -------------------------------------------------

def _effetto_create_seed(caster, bersaglio, testo):
    from evennia.utils import create
    seme = _crea("typeclasses.objects.Object", T("il seme di un albero", "the seed of a tree"), location=caster)
    imposta_bilingue(seme, "desc", T("Un piccolo seme che pulsa di energia vitale. Nessun terreno coltivabile "
          "esiste ancora in questo mondo per piantarlo davvero (nessun comando "
          "PLANT): per ora resta un oggetto vero ma di scena.",
          "A small seed pulsing with life energy. No arable land exists yet in "
          "this world to truly plant it (there is no PLANT command): for now it "
          "remains a real but decorative object."))
    caster.msg(magia(T("Fai germogliare dal nulla {seme}.",
                       "You make {seme} sprout out of nothing.").format(seme=N(seme))))


# Audit del 15 dicembre 2026 (MAG-2): un albero prosciugato ha bisogno di
# tempo per tornare a dare vitalita'.
RIPOSO_ALBERO_SECONDI = 600


def _effetto_drain_vitality(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-2): valeva come albero qualunque
    # oggetto con "albero" nel nome, compreso il seme di Crea Seme, che si
    # porta in tasca e non si consuma: 8 di mana spesi, 15-30 ricavati,
    # all'infinito. Ora solo un albero vero (db.albero), che poi riposa.
    import time

    if not (getattr(bersaglio, "db", None) and bersaglio.db.albero):
        caster.msg(T("{bersaglio} non e' un albero: non c'e' vitalita' da drenare.",
                     "{bersaglio} is not a tree: there is no vitality to drain.").format(bersaglio=N(bersaglio)))
        return
    adesso = time.time()
    if (bersaglio.db.prosciugato_fino_a or 0) > adesso:
        caster.msg(T("{bersaglio} e' ancora esausto/a: non c'e' vitalita' da drenare, per ora.",
                     "{bersaglio} is still exhausted: there is no vitality to drain, for now.").format(bersaglio=N(bersaglio)))
        return
    bersaglio.db.prosciugato_fino_a = adesso + RIPOSO_ALBERO_SECONDI
    quantita = random.randint(15, 30)
    quantita = _ricarica(caster, "mana", quantita) or 0
    caster.location.msg_contents(magia(T("{attore} drena {quantita} mana da {bersaglio}, che appassisce "
                                         "leggermente.",
                                         "{attore} drains {quantita} mana from {bersaglio}, which withers "
                                         "slightly.").format(attore=N(caster), quantita=quantita, bersaglio=N(bersaglio))))


def _effetto_insect_curse(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scatena sciami di insetti che infestano la stanza!",
                                         "{attore} unleashes swarms of insects that infest the room!").format(attore=N(caster))))
    for presente in list(caster.location.contents):
        if not _aggredibile_ad_area(caster, presente):
            continue
        applica_danno_periodico(presente, "punto_da_insetti", 1, 4, 15, 4,
                                 messaggio_tick=T("Gli insetti ti pungono ovunque, infliggendoti {danno} danni.",
                                                  "The insects sting you everywhere, dealing {danno} damage."))


def _rifiuto_morso_di_lupo(caster, bersaglio):
    """Audit del 15 dicembre 2026 (MAG-12): Morso di Lupo senza bersaglio
    prendeva il lanciatore («licantropo a volonta'») e funzionava sui PNG.
    Ora vale solo su un altro giocatore, mai su se stessi ne' sui PNG.
    Decisione dell'utente del 17 dicembre: il consenso non e' piu' il gruppo
    (FOLLOW e GROUP) ma un'offerta da accettare con WERE ACCEPT, come per
    BESTOW ed EMBRACE (CMB-14, world/sottorazze.py:offri_morso_di_lupo).
    Ritorna il messaggio di rifiuto, o None se il morso si puo' offrire."""
    if bersaglio is None or bersaglio is caster:
        return T("Non puoi mordere te stesso/a: il morso del lupo si riceve da un altro.",
                 "You cannot bite yourself: the wolf's bite is received from another.")
    if not bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
        return T("Il Morso di Lupo attecchisce solo su un altro giocatore.",
                 "Wolfbite takes hold only on another player.")
    if bersaglio.db.sottorazza:
        from world.sottorazze import NOMI_SOTTORAZZA
        return T("{bersaglio} e' gia' {v2}: il morso non avrebbe effetto.",
                 "{bersaglio} is already a {v2}: the bite would have no effect.").format(
            bersaglio=N(bersaglio), v2=NOMI_SOTTORAZZA.get(bersaglio.db.sottorazza, bersaglio.db.sottorazza))
    return None


def _effetto_wolfbite(caster, bersaglio, testo):
    from world.sottorazze import offri_morso_di_lupo
    rifiuto = _rifiuto_morso_di_lupo(caster, bersaglio)
    if rifiuto:
        caster.msg(rifiuto)
        return
    # Audit del 15 dicembre 2026 (MAG-12): il morso diventa un'offerta; il
    # bersaglio diventa Licantropo solo se accetta (WERE ACCEPT).
    caster.location.msg_contents(magia(T("{attore} offre a {bersaglio} il morso del lupo.",
                                         "{attore} offers {bersaglio} the wolf's bite.").format(
        attore=N(caster), bersaglio=N(bersaglio))))
    ok, messaggio = offri_morso_di_lupo(caster, bersaglio)
    caster.msg(messaggio)


# --- Via del Duellante ------------------------------------------------

def _effetto_magical_duel(caster, bersaglio, testo):
    applica_stato(caster, "duello_magico", 300, T("Il tuo Duello Magico si conclude.",
                                                  "Your Magical Duel comes to an end."))
    applica_stato(bersaglio, "duello_magico", 300, T("Il tuo Duello Magico si conclude.",
                                                     "Your Magical Duel comes to an end."))
    caster.avvia_combattimento(bersaglio)
    bersaglio.avvia_combattimento(caster)
    caster.location.msg_contents(magia(
        T("{attore} sfida {bersaglio} a un Duello Magico! (usa DUEL OFF/DEF <mana> "
          "per modificare il tuo assetto)",
          "{attore} challenges {bersaglio} to a Magical Duel! (use DUEL OFF/DEF "
          "<mana> to change your stance)").format(attore=N(caster), bersaglio=N(bersaglio))
    ))


def _effetto_mental_shield(caster, bersaglio, testo):
    applica_buff_temporaneo(caster, "bonus_ca_temp", 15, 120,
                             T("Lo Scudo Mentale di {attore} svanisce.",
                               "The Mental Shield of {attore} fades.").format(attore=N(caster)))
    caster.msg(magia(T("Un'aura mistica ti avvolge, pronta ad assorbire attacchi mentali e "
                       "magici.",
                       "A mystic aura envelops you, ready to absorb mental and magical attacks.")))


def _effetto_psi_twister(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scatena uno Psi Twister: un'onda mentale travolge la stanza!",
                                         "{attore} unleashes a Psi Twister: a mental wave sweeps through the room!").format(attore=N(caster))))
    _danno_area(caster, 10, 18, T("viene travolto/a dallo Psi Twister", "is swept away by the Psi Twister"))


def _effetto_telekinesis(caster, bersaglio, testo):
    if not testo:
        caster.msg(T("Uso: cast telecinesi <oggetto> <direzione>",
                     "Usage: cast telekinesis <object> <direction>"))
        return
    parti = testo.rsplit(" ", 1)
    if len(parti) != 2:
        caster.msg(T("Uso: cast telecinesi <oggetto> <direzione>",
                     "Usage: cast telekinesis <object> <direction>"))
        return
    nome_oggetto, direzione = parti
    direzione = direzione.lower()
    uscita = None
    for e in caster.location.exits:
        nomi = [e.key.lower()] + [a.lower() for a in e.aliases.all()]
        if direzione in nomi:
            uscita = e
            break
    if not uscita or not uscita.destination:
        caster.msg(T("Non c'e' nessuna uscita verso '{direzione}'.",
                     "There is no exit toward '{direzione}'.").format(direzione=direzione))
        return
    oggetto = uscita.destination.search(nome_oggetto, quiet=True)
    oggetto = oggetto[0] if oggetto else None
    if not oggetto:
        caster.msg(T("Non vedi '{nome_oggetto}' in quella direzione.",
                     "You do not see '{nome_oggetto}' in that direction.").format(nome_oggetto=nome_oggetto))
        return
    if not oggetto.access(caster, "get", default=True):
        caster.msg(T("{oggetto} non puo' essere spostato con la telecinesi.",
                     "{oggetto} cannot be moved with telekinesis.").format(oggetto=N(oggetto)))
        return
    oggetto.move_to(caster.location, quiet=True)
    caster.location.msg_contents(magia(T("{oggetto} fluttua improvvisamente nella stanza, spinto/a dalla mente di "
                                         "{attore}.",
                                         "{oggetto} suddenly floats into the room, pushed by the mind of {attore}.").format(oggetto=N(oggetto), attore=N(caster))))


def _effetto_terror_of_the_old(caster, bersaglio, testo):
    caster.location.msg_contents(magia(
        T("{attore} evoca l'immagine spettrale di Hastur l'Innominabile davanti a "
          "{bersaglio}!",
          "{attore} conjures the spectral image of Hastur the Unspeakable before "
          "{bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))
    ))
    applica_stato(bersaglio, "impaurito", 60, T("L'immagine di Hastur svanisce: {bersaglio} si riprende dal terrore.",
                                                "The image of Hastur fades: {bersaglio} recovers from the terror.").format(bersaglio=N(bersaglio)))


def _effetto_wrath_of_cthugha(caster, bersaglio, testo):
    danno = random.randint(30, 55)
    if random.randint(1, 100) <= 8:
        caster.msg(pericolo(T("La palla di fuoco ti sfugge di mano ed esplode troppo presto!",
                              "The fireball slips from your hands and explodes too soon!")))
        _infliggi_danno_magico(bersaglio, caster, danno // 2, T("viene ustionato/a dalla propria stessa magia",
                                                                "is scorched by their own magic"))
        return
    _infliggi_danno_magico(caster, bersaglio, danno, T("viene avvolto/a da una palla di fuoco",
                                                       "is engulfed by a fireball"))


def _effetto_wrath_of_ithaqua(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scaglia una gigantesca palla di neve contro {bersaglio}!",
                                         "{attore} hurls a gigantic snowball at {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))
    applica_stato(bersaglio, "paralizzato", 20, T("{bersaglio} si riprende dallo stordimento gelido.",
                                                  "{bersaglio} recovers from the icy daze.").format(bersaglio=N(bersaglio)))


# --- Taumaturgia + Personalizza Arma -----------------------------------

def _condizione(oggetto):
    """Condizione attuale di un oggetto, 100 se non e' mai stata fissata.

    Analisi del 13 dicembre 2026: qui si scriveva
    (oggetto.db.condizione or 100), ma 0 - un oggetto rotto - e' "falso"
    in Python e diventava 100. Un incantesimo che doveva danneggiare
    un'arma gia' rotta la riportava cosi' al 70-95%."""
    valore = oggetto.db.condizione
    return 100 if valore is None else valore


def _programma(secondi, funzione, *args):
    """Programma la fine di un effetto temporaneo in modo che sopravviva
    ai riavvii del server.

    Analisi del 13 dicembre 2026: questi effetti usavano delay() semplice,
    che vive solo in memoria. A ogni reload o riavvio la callback andava
    persa e l'effetto "temporaneo" restava per sempre: portali aperti fra
    due zone, alleati evocati, PNG ammaliati, armi infuocate, cambi di
    sesso, oggetti creati per magia.

    Con persistent=True il TaskHandler di Evennia salva il compito nel
    database e lo esegue al riavvio, subito se nel frattempo e' scaduto.
    La condizione e' che callback e argomenti siano serializzabili: per
    questo le callback sono funzioni di modulo (non funzioni annidate) e
    gli argomenti oggetti del database o valori semplici. Un oggetto
    cancellato nel frattempo arriva come None: ogni callback lo prevede."""
    from evennia.utils import delay
    # Audit del 15 dicembre 2026 (MAG-20): la callback passa da _richiama,
    # che registra subito un eventuale errore. Si salva il nome della
    # funzione (modulo e nome, due stringhe) e non la funzione stessa:
    # il compito resta serializzabile.
    delay(secondi, _richiama, funzione.__module__, funzione.__name__, *args, persistent=True)


def _richiama(modulo, nome, *args):
    """Esegue una callback programmata con _programma, registrando subito
    gli errori (MAG-20) invece di lasciarli a Twisted."""
    try:
        import importlib
        funzione = getattr(importlib.import_module(modulo), nome)
        funzione(*args)
    except Exception:
        # solo il log: sono fini di effetti, spesso senza un lanciatore presente
        _segnala_errore(f"{modulo}.{nome}")


def _esiste(obj):
    return obj is not None and getattr(obj, "pk", None)


def _fine_ammaliamento(caster, bersaglio, ostile_prima=None):
    """Fine di Ammaliare. Uno dei due puo' non esistere piu' (il
    lanciatore morto in PERMAPK o cancellato, il bersaglio ucciso): prima
    dell'audit totale la callback si schiantava scrivendo su un
    lanciatore cancellato. Restituisce al PNG l'ostilita' che aveva:
    prima restava docile per sempre."""
    if not _esiste(bersaglio):
        return
    bersaglio.db.padrone = None
    if ostile_prima is not None:
        bersaglio.db.ostile = ostile_prima
    if _esiste(caster):
        caster.db.seguaci = [s for s in (caster.db.seguaci or []) if s is not bersaglio]
        caster.msg(magia(T("{bersaglio} torna diffidente nei tuoi confronti.",
                           "{bersaglio} grows wary of you again.").format(bersaglio=N(bersaglio))))


def _chiudi_varchi(*uscite):
    """Chiude i varchi di Portale e Portale Divino."""
    for uscita in uscite:
        if _esiste(uscita):
            if uscita.location:
                uscita.location.msg_contents(magia(T("{uscita} si richiude e svanisce.",
                                                     "{uscita} closes and vanishes.").format(uscita=N(uscita))))
            uscita.delete()


def _fine_blade_of_fury(arma):
    if _esiste(arma):
        arma.db.bonus_danno = max(0, (arma.db.bonus_danno or 0) - 4)


def _fine_cambio_sesso(bersaglio, originale):
    if _esiste(bersaglio):
        bersaglio.db.genere = originale


def _elimina_se_esiste(obj):
    """Cancellazione programmata con delay(), a prova di oggetto gia' sparito.

    Prima dell'audit totale qui c'erano cinque delay(N, oggetto.delete): se
    nel frattempo l'oggetto era gia' stato cancellato - un alleato evocato
    ucciso in combattimento, il cibo creato per magia e poi MANGIATO prima
    dei suoi 30 minuti di vita - la callback provava a cancellarlo una
    seconda volta e Evennia sollevava "This object was already deleted!",
    finendo nel log come "Unhandled error in Deferred"."""
    try:
        if obj is not None and obj.pk:
            obj.delete()
    except Exception:
        pass


def e_oggetto_inanimato(obj):
    """Vero solo per un oggetto vero e proprio: non un personaggio, non un
    NPC, non una stanza, non un'uscita.

    Tutti e quattro discendono dalle classi base di Evennia, quindi il
    controllo si fa su quelle e non sui nostri typeclass: resta valido
    anche per un typeclass aggiunto in futuro."""
    from evennia import DefaultCharacter, DefaultRoom, DefaultExit
    if obj is None or not getattr(obj, "pk", None):
        return False
    return not isinstance(obj, (DefaultCharacter, DefaultRoom, DefaultExit))


def _rischio_distrugge_oggetto(caster, oggetto, skill_id, rischio_base=35):
    """Rischio condiviso da Anima Arma/Consistenza/Permanenza/Universalita'/
    Personalizza Arma (confermato dalla fonte per tutti: "carries a chance
    of destroying the object"), stesso schema gia' visto in
    _effetto_enchant_weapon/enchant_armor: il rischio scende con la skill.

    DIFETTO GRAVE CORRETTO (audit totale): qui si chiamava oggetto.delete()
    senza controllare che cosa fosse l'oggetto. Quattro incantesimi -
    Consistenza, Permanenza, Universalita', Lama della Furia - non
    verificavano il tipo del bersaglio, e hanno bersaglio_richiesto=True:
    CAST CONSISTENCE senza argomenti mirava al lanciatore stesso, e
    CAST CONSISTENCE <nome> a qualunque giocatore presente. Con una
    probabilita' fra il 5 e il 35% il personaggio veniva CANCELLATO DAL
    DATABASE, senza tiro salvezza ne' protezione PK. L'audit l'ha scoperto
    perche' il personaggio di prova e' sparito a meta' della corsa.

    La regola vera sta ora a monte (il flag "solo_oggetti" in SPELLS,
    verificato da lancia_incantesimo prima di scalare il mana); questo e'
    l'ultimo argine, per qualunque percorso futuro che arrivi qui senza
    passare di la': un essere vivente, una stanza o un'uscita non vengono
    mai cancellati, e l'incantesimo fallisce senza effetto."""
    if not e_oggetto_inanimato(oggetto):
        from evennia.utils import logger
        logger.log_warn(
            f"_rischio_distrugge_oggetto: rifiutata la distruzione di "
            f"{getattr(oggetto, 'key', oggetto)!r} (non e' un oggetto inanimato); "
            f"lanciatore {getattr(caster, 'key', caster)!r}, skill {skill_id}.")
        caster.msg(T("Questo incantesimo agisce solo sugli oggetti.", "This spell works only on objects."))
        return True
    if oggetto.db.indistruttibile:
        # Audit del 15 dicembre 2026 (MAG-19): Permanenza scriveva
        # db.indistruttibile e nessuno lo leggeva. Ora un oggetto reso
        # permanente non si rompe piu' ne' per magia ne' con l'uso.
        return False
    rischio = max(5, rischio_base - caster.skill_rating(skill_id) // 3)
    if random.randint(1, 100) <= rischio:
        caster.location.msg_contents(magia(T("L'energia sfugge al controllo: {oggetto} viene distrutto!",
                                             "The energy escapes your control: {oggetto} is destroyed!").format(oggetto=N(oggetto))))
        oggetto.delete()
        return True
    return False


def _effetto_animate_weapon(caster, bersaglio, testo):
    if not bersaglio.db.personalizzata_da:
        caster.msg(T("{bersaglio} non e' stata personalizzata: Anima Arma non puo' "
                     "richiamarla.",
                     "{bersaglio} has not been personalized: Animate Weapon cannot recall it.").format(bersaglio=N(bersaglio)))
        return
    if bersaglio.db.personalizzata_da != caster:
        caster.msg(T("{bersaglio} e' stata personalizzata da qualcun altro/a.",
                     "{bersaglio} has been personalized by someone else.").format(bersaglio=N(bersaglio)))
        return
    if _rischio_distrugge_oggetto(caster, bersaglio, "taumathurgy"):
        return
    origine = bersaglio.location
    bersaglio.move_to(caster, quiet=True)
    caster.msg(magia(T("{bersaglio} vola verso di te attraverso lo spazio e ti si materializza "
                       "in mano.",
                       "{bersaglio} flies toward you through space and materializes in your "
                       "hand.").format(bersaglio=N(bersaglio))))
    if origine and origine != caster.location:
        origine.msg_contents(T("{bersaglio} svanisce improvvisamente.",
                               "{bersaglio} suddenly vanishes.").format(bersaglio=N(bersaglio)))


def _effetto_consistence(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-19): scriveva db.non_deperibile, che
    # nessuno legge, con il rischio di distruggere l'oggetto per nulla.
    # Nel gioco deperiscono solo i cadaveri (CorpseDecayScript): ora
    # Consistenza fa ripartire da capo il loro conto alla rovescia, e su
    # ogni altro oggetto si ferma prima del rischio, dicendo perche'.
    decadimenti = list(bersaglio.scripts.get("decadimento")) if e_oggetto_inanimato(bersaglio) else []
    if not decadimenti:
        caster.msg(T("{bersaglio} non sta deperendo: non c'e' nulla da stabilizzare.",
                     "{bersaglio} is not decaying: there is nothing to stabilize.").format(bersaglio=N(bersaglio)))
        return
    if _rischio_distrugge_oggetto(caster, bersaglio, "taumathurgy"):
        return
    for script in decadimenti:
        script.delete()
    bersaglio.scripts.add("typeclasses.scripts.CorpseDecayScript", key="decadimento")
    caster.msg(magia(T("{bersaglio} smette di deteriorarsi: la decomposizione ricomincia da capo.",
                       "{bersaglio} stops deteriorating: its decay starts over from the beginning.").format(bersaglio=N(bersaglio))))


def _effetto_permanence(caster, bersaglio, testo):
    if _rischio_distrugge_oggetto(caster, bersaglio, "taumathurgy"):
        return
    # Audit del 15 dicembre 2026 (MAG-19): ora letto da world/equipment.py
    # (degrada), da _rischio_distrugge_oggetto e dagli incantesimi che
    # corrodono l'equipaggiamento.
    bersaglio.db.indistruttibile = True
    caster.msg(magia(T("{bersaglio} risplende per un istante: e' ora praticamente "
                       "indistruttibile.",
                       "{bersaglio} glows for an instant: it is now practically indestructible.").format(bersaglio=N(bersaglio))))


def _effetto_recharge(caster, bersaglio, testo):
    if bersaglio.db.cariche_max is None:
        caster.msg(T("{bersaglio} non e' il genere di oggetto che si ricarica a cariche.",
                     "{bersaglio} is not the kind of object that recharges with charges.").format(bersaglio=N(bersaglio)))
        return
    if _rischio_distrugge_oggetto(caster, bersaglio, "taumathurgy", rischio_base=15):
        return
    bersaglio.db.cariche = bersaglio.db.cariche_max
    caster.msg(magia(T("{bersaglio} torna a brillare di energia: le sue cariche sono di nuovo "
                       "piene.",
                       "{bersaglio} shines with energy again: its charges are full once more.").format(bersaglio=N(bersaglio))))


def _effetto_universality(caster, bersaglio, testo):
    if _rischio_distrugge_oggetto(caster, bersaglio, "taumathurgy"):
        return
    # Nessuna restrizione di zona esiste in questo porting da rimuovere:
    # l'incantesimo non ha un effetto meccanico reale, resta di scena -
    # semplificazione dichiarata esplicitamente (vedi world/spells.py).
    caster.msg(magia(T("{bersaglio} risplende per un istante, come se potesse esistere ovunque.",
                       "{bersaglio} glows for an instant, as if it could exist anywhere.").format(bersaglio=N(bersaglio))))


def _effetto_personalize_weapon(caster, bersaglio, testo):
    if not bersaglio.db.tipo_arma:
        caster.msg(T("{bersaglio} non e' un'arma.",
                     "{bersaglio} is not a weapon.").format(bersaglio=N(bersaglio)))
        return
    if _rischio_distrugge_oggetto(caster, bersaglio, "enchant_weapon"):
        return
    bersaglio.db.personalizzata_da = caster
    caster.msg(magia(T("Imbui {bersaglio} con parte della tua stessa forza vitale: solo tu "
                       "potrai richiamarla con Anima Arma.",
                       "You imbue {bersaglio} with part of your own life force: only you will "
                       "be able to recall it with Animate Weapon.").format(bersaglio=N(bersaglio))))


# --- Magia degli Antichi -----------------------------------------------

def _effetto_armor_of_ygolonac(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "riduzione_danno_temp", 0.75, 180,
                             T("L'Armatura di Ygolonac di {bersaglio} svanisce.",
                               "The Armor of Ygolonac on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} avvolge {bersaglio} in uno scudo arcano che respinge i colpi "
                                         "fisici.",
                                         "{attore} wraps {bersaglio} in an arcane shield that repels physical "
                                         "blows.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_curse_of_the_hunter(caster, bersaglio, testo):
    if bersaglio.livello_per_equip() <= caster.livello_per_equip():
        caster.msg(T("{bersaglio} non e' abbastanza forte da giustificare la Maledizione del "
                     "Cacciatore.",
                     "{bersaglio} is not strong enough to warrant the Curse of the Hunter.").format(bersaglio=N(bersaglio)))
        return
    orrore = _crea_alleato_temporaneo(
        caster, T("un Orrore Cacciatore", "a Hunting Horror"), caster.livello_per_equip() + 10, 80,
        {"hand_to_hand": 70}, 300, bersaglio_iniziale=bersaglio,
    )
    caster.location.msg_contents(magia(T("{attore} evoca {orrore}, scagliandolo contro {bersaglio}!",
                                         "{attore} summons {orrore}, hurling it against {bersaglio}!").format(attore=N(caster), orrore=N(orrore), bersaglio=N(bersaglio))))


# --- Fase K, nona tornata: clerical_magic/elemental_combat/protective_magic,
# mancate per una svista durante l'audit della ottava tornata (stesso
# identico pattern "requires the X skill" di quella tornata - vedi la nota
# in cima a world/spells.py). ---

# Audit del 15 dicembre 2026 (MAG-19): il simbolo sacro di Simbolo
# Clericale ora conta: chi lo porta con se' (in inventario o indossato)
# infligge con Esorcismo questo multiplo del danno.
MOLTIPLICATORE_ESORCISMO_CON_SIMBOLO = 1.25


def _ha_simbolo_clericale(personaggio):
    return any(o.db.simbolo_clericale for o in personaggio.contents)


def _effetto_clerical_symbol(caster, bersaglio, testo):
    if not e_oggetto_inanimato(bersaglio):
        # Audit del 15 dicembre 2026 (MAG-19): si poteva «consacrare» anche
        # un personaggio; lancia_incantesimo ora lo rifiuta prima (solo_oggetti)
        caster.msg(T("Questo incantesimo agisce solo sugli oggetti.", "This spell works only on objects."))
        return
    bersaglio.db.simbolo_clericale = True
    caster.location.msg_contents(magia(T("{attore} consacra {bersaglio}, trasformandolo/a in un simbolo sacro.",
                                         "{attore} consecrates {bersaglio}, turning it into a holy symbol.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_revenge_of_cthugha(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", -0.5, 120,
                             T("{bersaglio} non e' piu' vulnerabile al fuoco.",
                               "{bersaglio} is no longer vulnerable to fire.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} maledice {bersaglio}, rendendolo/a vulnerabile al fuoco.",
                                         "{attore} curses {bersaglio}, making them vulnerable to fire.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_revenge_of_ithaqua(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", -0.5, 120,
                             T("{bersaglio} non e' piu' vulnerabile al freddo.",
                               "{bersaglio} is no longer vulnerable to cold.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} maledice {bersaglio}, rendendolo/a vulnerabile al freddo.",
                                         "{attore} curses {bersaglio}, making them vulnerable to cold.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_revenge_of_yog(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", -0.5, 120,
                             T("{bersaglio} non e' piu' vulnerabile al fulmine.",
                               "{bersaglio} is no longer vulnerable to lightning.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} maledice {bersaglio}, rendendolo/a vulnerabile al fulmine.",
                                         "{attore} curses {bersaglio}, making them vulnerable to lightning.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_revenge_of_tsathoggua(caster, bersaglio, testo):
    # Unica delle quattro Vendette a colpire il danno FISICO (armi), non
    # quello magico - la fonte lo specifica esplicitamente ("to weapons").
    applica_buff_temporaneo(bersaglio, "riduzione_danno_temp", -0.5, 120,
                             T("{bersaglio} non e' piu' vulnerabile alle armi.",
                               "{bersaglio} is no longer vulnerable to weapons.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} maledice {bersaglio}, rendendolo/a vulnerabile alle armi.",
                                         "{attore} curses {bersaglio}, making them vulnerable to weapons.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_globe_of_protection(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 45, 120,
                             T("Il Globo di Protezione attorno a {bersaglio} svanisce.",
                               "The Globe of Protection around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Una sfera di energia protettiva avvolge {bersaglio}, migliorandone "
                                         "drasticamente la classe armatura.",
                                         "A sphere of protective energy envelops {bersaglio}, drastically "
                                         "improving their armor class.").format(bersaglio=N(bersaglio))))


def _effetto_sanctuary(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "riduzione_danno_temp", 0.5, 120,
                             None)
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", 0.5, 120,
                             T("Il Santuario attorno a {bersaglio} svanisce.",
                               "The Sanctuary around {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} avvolge {bersaglio} in un Santuario che dimezza ogni danno "
                                         "subito.",
                                         "{attore} wraps {bersaglio} in a Sanctuary that halves all damage taken.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_armor(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 15, 120,
                             T("L'Incantesimo d'Armatura su {bersaglio} svanisce.",
                               "The Armor spell on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{attore} rinforza magicamente l'armatura di {bersaglio}.",
                                         "{attore} magically reinforces the armor of {bersaglio}.").format(attore=N(caster), bersaglio=N(bersaglio))))


# ==========================================================================
# Fase K, decima tornata: ~74 incantesimi scoperti tramite l'indice
# completo ALLSPELLS (helps/allspells.txt) - vedi la nota introduttiva in
# world/spells.py. Organizzati per famiglia come le pagine sorgente.
# ==========================================================================

def _e_non_morto(bersaglio):
    return bool(
        getattr(bersaglio, "db", None)
        and (bersaglio.db.non_morto or bersaglio.db.sottorazza in ("lich", "vampire"))
    )


# -- Pelle Indurita: i quattro livelli veri --

def _effetto_bark_skin(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 8, 90, T("Pelle di Corteccia di {bersaglio} svanisce.",
                                                                 "The Bark Skin of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("La pelle di {bersaglio} si indurisce come corteccia.",
                                         "The skin of {bersaglio} hardens like bark.").format(bersaglio=N(bersaglio))))


def _effetto_stone_skin(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    # Audit del 15 dicembre 2026 (LIN-11d): «{bersaglio}'s Stone Skin fades», e l'articolo in italiano
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 16, 90, T("La Pelle di Pietra di {bersaglio} svanisce.",
                                                                  "{bersaglio}'s Stone Skin fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("La pelle di {bersaglio} si indurisce come pietra.",
                                         "The skin of {bersaglio} hardens like stone.").format(bersaglio=N(bersaglio))))


def _effetto_iron_skin(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 24, 90, T("Pelle di Ferro di {bersaglio} svanisce.",
                                                                  "The Iron Skin of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("La pelle di {bersaglio} si indurisce come ferro.",
                                         "The skin of {bersaglio} hardens like iron.").format(bersaglio=N(bersaglio))))


def _effetto_steel_skin(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 32, 90, T("Pelle d'Acciaio di {bersaglio} svanisce.",
                                                                  "The Steel Skin of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("La pelle di {bersaglio} si indurisce come acciaio.",
                                         "The skin of {bersaglio} hardens like steel.").format(bersaglio=N(bersaglio))))


# -- Benedizione: le due sorelle --

def _effetto_dark_blessing(caster, bersaglio, testo):
    if _e_non_morto(bersaglio):
        applica_buff_temporaneo(bersaglio, "bonus_colpire", 15, 120, T("La Benedizione Oscura su {bersaglio} svanisce.",
                                                                       "The Dark Blessing on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
        caster.location.msg_contents(magia(T("Un'aura oscura avvolge {bersaglio}, che colpira' con piu' facilita'.",
                                             "A dark aura envelops {bersaglio}, who will strike more easily.").format(bersaglio=N(bersaglio))))
    else:
        danno = random.randint(10, 18)
        _infliggi_danno_magico(caster, bersaglio, danno, T("viene bruciato/a dalla Benedizione Oscura",
                                                           "is burned by the Dark Blessing"))


def _effetto_bestow_blessing(caster, bersaglio, testo):
    bersaglio.db.benedizione = True
    if not bersaglio.db.bevanda:
        bersaglio.db.bevanda = 15
    caster.location.msg_contents(magia(T("{attore} pone una benedizione su {bersaglio}: chi vi berra' ne trarra' "
                                         "beneficio.",
                                         "{attore} places a blessing on {bersaglio}: whoever drinks from it will "
                                         "benefit.").format(attore=N(caster), bersaglio=N(bersaglio))))


# -- Frenesia --

def _effetto_blade_of_fury(caster, bersaglio, testo):
    # "Avvolge un'arma in fiamme magiche" (world/spells.py): senza questo
    # controllo si poteva lanciare su qualunque oggetto - e prima
    # dell'audit totale anche su un personaggio, con il rischio di
    # cancellarlo (vedi _rischio_distrugge_oggetto).
    if not e_oggetto_inanimato(bersaglio) or not bersaglio.db.tipo_arma:
        caster.msg(T("{v1} non e' un'arma.",
                     "{v1} is not a weapon.").format(v1=N(bersaglio) if bersaglio else T("Quello", "That")))  # MAG-17
        return
    if _rischio_distrugge_oggetto(caster, bersaglio, "frenzy", rischio_base=20):
        return
    bersaglio.db.bonus_danno = (bersaglio.db.bonus_danno or 0) + 4
    _programma(90, _fine_blade_of_fury, bersaglio)
    caster.location.msg_contents(magia(T("{bersaglio} arde di fiamme furiose, infliggendo molto piu' danno!",
                                         "{bersaglio} blazes with furious flames, dealing far more damage!").format(bersaglio=N(bersaglio))))


# -- Scudo Elementale: scudi-riflesso, benedizioni di immunita', parole di
# resistenza. Semplificazione dichiarata: la fonte impone "un solo scudo/
# una sola benedizione/una sola parola alla volta", ma i campi che
# rappresentano questi effetti (riflesso_danno_temp, riduzione_danno_temp/
# _magico_temp) sono condivisi anche da OGNI altro incantesimo difensivo
# gia' costruito (Pelle Indurita, Armatura di Ygolonac, Santuario...) - un
# tentativo iniziale di applicare l'esclusivita' rimuovendo "il buff
# precedente sullo stesso campo" cancellava per errore anche quei buff
# non correlati (bug trovato testando: Scudo di Mana aveva AZZERATO Pelle
# di Pietra/Ferro/Acciaio attive). Qui i tre livelli si limitano quindi a
# sommarsi tra loro come qualunque altro buff, invece di sostituirsi. --

def _effetto_fire_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riflesso_danno_temp", 5, 120, T("Lo Scudo di Fuoco di {bersaglio} svanisce.",
                                                                        "The Fire Shield of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Fiamme guizzano attorno a {bersaglio}.",
                                         "Flames flicker around {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_frost_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riflesso_danno_temp", 5, 120, T("Lo Scudo di Gelo di {bersaglio} svanisce.",
                                                                        "The Frost Shield of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Schegge di ghiaccio orbitano attorno a {bersaglio}.",
                                         "Shards of ice orbit around {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_lightning_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riflesso_danno_temp", 5, 120, T("Lo Scudo di Fulmine di {bersaglio} svanisce.",
                                                                        "The Lightning Shield of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Scintille elettriche crepitano attorno a {bersaglio}.",
                                         "Electric sparks crackle around {bersaglio}.").format(bersaglio=N(bersaglio))))


# Audit del 15 dicembre 2026 (MAG-4): le Benedizioni elementali davano una
# riduzione 1.0, cioe' l'immunita' totale a ogni danno fisico o magico (il
# porting non distingue fuoco, freddo, fulmine): due insieme rendevano
# invulnerabili. Ora dimezzano, e ne vale una sola alla volta, come dice
# la loro descrizione.
RIDUZIONE_BENEDIZIONE = 0.5


def _togli_altra_benedizione(bersaglio, campo):
    """Una sola Benedizione elementale alla volta: se ne e' attiva una su
    un altro campo, viene tolta (il campo torna al valore di prima)."""
    precedente = bersaglio.db.benedizione_elementale
    if precedente and precedente != campo:
        for script in bersaglio.scripts.get(f"buff_{precedente}"):
            if script.is_active and script.db.valore_precedente is not None:
                setattr(bersaglio.db, precedente, script.db.valore_precedente)
            script.delete()
    bersaglio.db.benedizione_elementale = campo


def _effetto_blessing_of_cthugha(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    _togli_altra_benedizione(bersaglio, "riduzione_danno_magico_temp")
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", RIDUZIONE_BENEDIZIONE, 120, T("La Benedizione di Cthugha su {bersaglio} svanisce.",
                                                                                  "The Blessing of Cthugha on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa immune al fuoco.",
                                         "{bersaglio} becomes immune to fire.").format(bersaglio=N(bersaglio))))


def _effetto_blessing_of_ithaqua(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    _togli_altra_benedizione(bersaglio, "riduzione_danno_magico_temp")
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", RIDUZIONE_BENEDIZIONE, 120, T("La Benedizione di Ithaqua su {bersaglio} svanisce.",
                                                                                  "The Blessing of Ithaqua on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa immune al freddo.",
                                         "{bersaglio} becomes immune to cold.").format(bersaglio=N(bersaglio))))


def _effetto_blessing_of_yog(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    _togli_altra_benedizione(bersaglio, "riduzione_danno_magico_temp")
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp", RIDUZIONE_BENEDIZIONE, 120, T("La Benedizione di Yog su {bersaglio} svanisce.",
                                                                                  "The Blessing of Yog on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa immune al fulmine.",
                                         "{bersaglio} becomes immune to lightning.").format(bersaglio=N(bersaglio))))


def _effetto_blessing_of_tsathoggua(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    _togli_altra_benedizione(bersaglio, "riduzione_danno_temp")
    applica_buff_temporaneo(bersaglio, "riduzione_danno_temp", RIDUZIONE_BENEDIZIONE, 120, T("La Benedizione di Tsathoggua su {bersaglio} svanisce.",
                                                                           "The Blessing of Tsathoggua on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa immune alle armi.",
                                         "{bersaglio} becomes immune to weapons.").format(bersaglio=N(bersaglio))))


def _effetto_word_of_cthugha(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp2", 0.4, 120, T("La Parola di Cthugha su {bersaglio} svanisce.",
                                                                                   "The Word of Cthugha on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa resistente al fuoco.",
                                         "{bersaglio} becomes resistant to fire.").format(bersaglio=N(bersaglio))))


def _effetto_word_of_ithaqua(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp2", 0.4, 120, T("La Parola di Ithaqua su {bersaglio} svanisce.",
                                                                                   "The Word of Ithaqua on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa resistente al freddo.",
                                         "{bersaglio} becomes resistant to cold.").format(bersaglio=N(bersaglio))))


def _effetto_word_of_yog(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riduzione_danno_magico_temp2", 0.4, 120, T("La Parola di Yog su {bersaglio} svanisce.",
                                                                                   "The Word of Yog on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa resistente al fulmine.",
                                         "{bersaglio} becomes resistant to lightning.").format(bersaglio=N(bersaglio))))


def _effetto_word_of_tsathoggua(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    applica_buff_temporaneo(bersaglio, "riduzione_danno_temp2", 0.4, 120, T("La Parola di Tsathoggua su {bersaglio} svanisce.",
                                                                            "The Word of Tsathoggua on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} diventa resistente alle armi.",
                                         "{bersaglio} becomes resistant to weapons.").format(bersaglio=N(bersaglio))))


# -- Magia del Soffio: manca solo Stordente --

def _effetto_stun_breath(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} esala un soffio concussivo contro {bersaglio}!",
                                         "{attore} exhales a concussive breath at {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))
    applica_stato(bersaglio, "paralizzato", 15, T("{bersaglio} si riprende dallo stordimento.",
                                                  "{bersaglio} recovers from the daze.").format(bersaglio=N(bersaglio)))


# -- Via dell'Evocatore --

def _effetto_call_pet(caster, bersaglio, testo):
    # un seguace cancellato diventa None: vedi world/seguaci.py.
    seguaci = [s for s in (caster.db.seguaci or []) if s is not None and s.pk]
    caster.db.seguaci = seguaci
    lontani = [s for s in seguaci if s.location != caster.location]
    if not lontani:
        caster.msg(T("Nessuno dei tuoi seguaci e' perso o separato da te.",
                     "None of your followers is lost or separated from you."))
        return
    for seguace in lontani:
        seguace.move_to(caster.location, quiet=True)
    caster.location.msg_contents(magia(T("{attore} richiama a se' {v2}.",
                                         "{attore} calls {v2} back to their side.").format(attore=N(caster), v2=unisci(", ", [N(s) for s in lontani]))))


def _effetto_create_figurine(caster, bersaglio, testo):
    seguaci = caster.db.seguaci or []
    if bersaglio not in seguaci:
        caster.msg(T("{bersaglio} non e' un tuo seguace.",
                     "{bersaglio} is not one of your followers.").format(bersaglio=N(bersaglio)))
        return
    # Audit del 15 dicembre 2026 (MAG-11): move_to(None) senza to_none=True
    # non spostava nulla, e il PNG restava nella stanza mentre la statuetta
    # nasceva lo stesso (e con USE lo si richiamava poi da ovunque). Ora
    # prima si toglie il PNG dal mondo, e solo se ci si riesce nasce la
    # statuetta.
    if not bersaglio.move_to(None, to_none=True, quiet=True) or bersaglio.location is not None:
        caster.msg(T("{bersaglio} resiste alla trasformazione.",
                     "{bersaglio} resists the transformation.").format(bersaglio=N(bersaglio)))
        return
    figurina = _crea("typeclasses.objects.Object", T("una statuetta di {nome}", "a figurine of {nome}").format(nome=N(bersaglio)), location=caster)
    imposta_bilingue(figurina, "desc", T("Una piccola statuetta, comoda da trasportare. USE per farla tornare in "
                         "vita.",
                         "A small figurine, easy to carry. USE it to bring it back to life."))
    figurina.db.seguace_racchiuso = bersaglio
    caster.db.seguaci = [s for s in seguaci if s is not bersaglio]
    caster.msg(magia(T("{bersaglio} si rimpicciolisce e si trasforma in {figurina}.",
                       "{bersaglio} shrinks and turns into {figurina}.").format(bersaglio=N(bersaglio), figurina=N(figurina))))


def _effetto_dimensional_pouch(caster, bersaglio, testo):
    caster.msg(magia(T("Uno squarcio si apre nello spazio, dandoti accesso immediato al tuo "
                       "armadietto:",
                       "A rift opens in space, giving you immediate access to your locker:")))
    caster.execute_cmd("armadietto")


def _effetto_elder_watcher(caster, bersaglio, testo):
    guardiano = _crea_alleato_temporaneo(
        caster, T("un Guardiano degli Antichi", "an Elder Watcher"), caster.livello_per_equip() + 10, 90,
        {"hand_to_hand": 60}, 600,
    )
    guardiano.db.evocato_da = None
    guardiano.db.ostile = True
    guardiano.db.attacca_a_vista = True
    guardiano.db.guardiano_elder = caster
    caster.location.msg_contents(magia(T("{attore} evoca {guardiano} a sorvegliare la stanza!",
                                         "{attore} summons {guardiano} to watch over the room!").format(attore=N(caster), guardiano=N(guardiano))))


def _effetto_summon_spirit(caster, bersaglio, testo):
    spirito = _crea_alleato_temporaneo(
        caster, T("uno spirito arcano evocato", "a summoned arcane spirit"), caster.livello_per_equip(), 40,
        {"hand_to_hand": 30, "magic_missile": 40}, 900,
    )
    caster.location.msg_contents(magia(T("{attore} evoca {spirito}, senziente e capace di lanciare incantesimi.",
                                         "{attore} summons {spirito}, sentient and able to cast spells.").format(attore=N(caster), spirito=N(spirito))))


_OGGETTI_CREAZIONE_MINORE = {"boat": T("una barca", "a boat"), "barca": T("una barca", "a boat"), "bag": T("una sacca", "a bag"), "sacca": T("una sacca",
                                                                                                       "a bag"), "tool": T("una vanga",
                                                                                                                            "a spade"), "vanga": T("una vanga",
                                                                                                                                                  "a spade")}
_OGGETTI_CREAZIONE_MAGGIORE = {"anvil": T("un'incudine", "an anvil"), "incudine": T("un'incudine", "an anvil"), "amber": T("una scaglia d'ambra",
                                                                                             "a shard of amber"), "ambra": T("una scaglia d'ambra",
                                                                                                                             "a shard of amber"), "chains": T("delle catene",
                                                                                                                                                              "some chains"), "catene": T("delle catene",
                                                                                                                                                                                        "some chains"), "shield": T("uno scudo",
                                                                                                                                                                                                                  "a shield"), "scudo": T("uno scudo",
                                                                                                                                                                                                                                        "a shield")}


def _effetto_lesser_creation(caster, bersaglio, testo):
    scelta = _OGGETTI_CREAZIONE_MINORE.get((testo or "").strip().lower())
    if not scelta:
        caster.msg(T("Scegli tra: barca, sacca, vanga.", "Choose from: boat, bag, tool."))
        return
    from evennia.utils import create, delay
    oggetto = _crea("typeclasses.objects.Object", scelta, location=caster)
    imposta_bilingue(oggetto, "desc", T("{v1}, formata dal nulla. Non e' permanente.",
                        "{v1}, formed out of nothing. It is not permanent.").format(v1=scelta.capitalize()))
    _programma(1800, _elimina_se_esiste, oggetto)
    caster.msg(magia(T("Formi dal nulla {scelta}.", "You form {scelta} out of nothing.").format(scelta=scelta)))


def _effetto_greater_creation(caster, bersaglio, testo):
    scelta = _OGGETTI_CREAZIONE_MAGGIORE.get((testo or "").strip().lower())
    if not scelta:
        caster.msg(T("Scegli tra: incudine, ambra, catene, scudo.",
                     "Choose from: anvil, amber, chains, shield."))
        return
    from evennia.utils import create, delay
    oggetto = _crea("typeclasses.objects.Object", scelta, location=caster)
    imposta_bilingue(oggetto, "desc", T("{v1}, formata dal nulla. Non e' permanente.",
                        "{v1}, formed out of nothing. It is not permanent.").format(v1=scelta.capitalize()))
    if scelta.per("it") == "un'incudine":  # non tradurre
        oggetto.db.incudine = True
    _programma(1800, _elimina_se_esiste, oggetto)
    caster.msg(magia(T("Formi dal nulla {scelta}.", "You form {scelta} out of nothing.").format(scelta=scelta)))


# -- Magia del Caos --

def _effetto_cause_riot(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} scatena le forze del caos: la follia si diffonde nell'aria!",
                                         "{attore} unleashes the forces of chaos: madness spreads through the air!").format(attore=N(caster))))
    for npc in list(caster.location.contents):
        # gli NPC di servizio non si uniscono alla sommossa: altrimenti il
        # bottegaio diventerebbe per sempre ostile e aggressivo a vista
        if getattr(npc, "intoccabile", False):
            continue
        # Audit del 15 dicembre 2026 (MAG-5): la Rivolta rendeva aggressivi
        # per sempre anche le guardie protette, gli evocati e i seguaci
        # altrui. Ora li risparmia, dura DURATA_RIVOLTA secondi e, finche'
        # dura, i rivoltosi rispondono a chi li ha scatenati (regole PK).
        if npc.db.protetto or any(getattr(npc.db, a, None) is not None
                                  for a in ("padrone", "evocato_da", "guardiano_elder", "scatenato_da")):
            continue
        if npc.is_typeclass("typeclasses.npcs.NPC", exact=False) and getattr(npc, "vivo", False):
            prima = (bool(npc.db.ostile), bool(npc.db.attacca_a_vista))
            npc.db.ostile = True
            npc.db.attacca_a_vista = True
            npc.db.scatenato_da = caster
            _programma(DURATA_RIVOLTA, _fine_rivolta, npc, prima[0], prima[1])


DURATA_RIVOLTA = 120


def _fine_rivolta(npc, ostile_prima, a_vista_prima):
    if npc is None or not _esiste(npc):
        return
    npc.db.ostile = ostile_prima
    npc.db.attacca_a_vista = a_vista_prima
    npc.db.scatenato_da = None


def _effetto_change_sex(caster, bersaglio, testo):
    originale = bersaglio.db.genere or "m"
    bersaglio.db.genere = "f" if originale == "m" else "m"
    caster.location.msg_contents(magia(T("{attore} muta temporaneamente il genere di {bersaglio}!",
                                         "{attore} temporarily changes the sex of {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))
    _programma(180, _fine_cambio_sesso, bersaglio, originale)


def _effetto_chaos(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} apre un canale verso le pure forze del caos: la stanza intera "
                                         "viene lacerata!",
                                         "{attore} opens a channel to the pure forces of chaos: the whole room is "
                                         "torn apart!").format(attore=N(caster))))
    _danno_area(caster, 15, 28, T("viene ferito/a dal Caos", "is wounded by the Chaos"), includi_caster=True)


def _effetto_entropy(caster, bersaglio, testo):
    oggetti = [o for o in (bersaglio.db.equip or {}).values() if o]
    if not oggetti:
        caster.msg(T("{bersaglio} non indossa o impugna nulla da danneggiare.",
                     "{bersaglio} is not wearing or wielding anything to damage.").format(bersaglio=N(bersaglio)))
        return
    for oggetto in oggetti:
        if oggetto.db.indistruttibile:  # Permanenza (audit del 15 dicembre 2026, MAG-19)
            continue
        oggetto.db.condizione = max(0, _condizione(oggetto) - random.randint(15, 30))
    caster.location.msg_contents(magia(T("Un campo di energia avvolge {bersaglio}, corrodendo il suo "
                                         "equipaggiamento.",
                                         "A field of energy envelops {bersaglio}, corroding their equipment.").format(bersaglio=N(bersaglio))))


# -- singoli --

def _effetto_acid_rain(caster, bersaglio, testo):
    if _manca_il_maltempo(caster):
        return
    caster.location.msg_contents(magia(T("{attore} scatena una pioggia acida sull'intera area!",
                                         "{attore} unleashes an acid rain over the whole area!").format(attore=N(caster))))
    _danno_area(caster, 15, 25, T("viene ustionato/a dalla pioggia acida", "is scorched by the acid rain"))
    for presente in list(caster.location.contents):
        # Audit del 15 dicembre 2026 (MAG-16): la corrosione toccava anche
        # l'equipaggiamento di newbie e mercanti, che il danno risparmiava.
        if presente is not caster and not _aggredibile_ad_area(caster, presente):
            continue
        for oggetto in (getattr(presente, "db", None) and presente.db.equip or {}).values():
            # Permanenza rende l'oggetto immune (MAG-19)
            if oggetto and not oggetto.db.indistruttibile:
                oggetto.db.condizione = max(0, _condizione(oggetto) - random.randint(5, 15))


def _effetto_agony(caster, bersaglio, testo):
    danno = random.randint(20, 32)
    _infliggi_danno_magico(caster, bersaglio, danno, T("e' scosso/a da un dolore agonizzante",
                                                       "is wracked by agonizing pain"))


def _effetto_fear(caster, bersaglio, testo):
    if bersaglio.db.combat_target is not caster and caster.db.combat_target is not bersaglio:
        caster.msg(T("Puoi lanciare Paura solo su chi e' impegnato in combattimento con te.",
                     "You can cast Fear only on someone engaged in combat with you."))
        return
    applica_stato(bersaglio, "impaurito", 60, T("{bersaglio} si riprende dalla paura.",
                                                "{bersaglio} recovers from the fear.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} viene colto/a da un terrore incontrollabile!",
                                         "{bersaglio} is seized by uncontrollable terror!").format(bersaglio=N(bersaglio))))


def _effetto_paralysis(caster, bersaglio, testo):
    applica_stato(bersaglio, "paralizzato", 30, T("{bersaglio} torna a potersi muovere.",
                                                  "{bersaglio} can move again.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} si irrigidisce, incapace di fare altro che difendersi.",
                                         "{bersaglio} stiffens, unable to do anything but defend.").format(bersaglio=N(bersaglio))))


def _effetto_confuse_hunters(caster, bersaglio, testo):
    # Semplificazione dichiarata: nessun sistema di inseguimento/tracciamento
    # dei mostri in fuga esiste ancora in questo porting - lo stato resta
    # pronto per quando esistera'.
    applica_stato(caster, "traccia_nascosta", 300, T("Le tue tracce tornano visibili.",
                                                     "Your tracks become visible again."))
    caster.msg(magia(T("Copri le tue tracce con un velo magico.",
                       "You cover your tracks with a magical veil.")))


def _effetto_consecrate_doll(caster, bersaglio, testo):
    bambola_vuota = next((o for o in caster.contents if o.db.bambola_vuota), None)
    if not bambola_vuota:
        caster.msg(T("Devi tenere in mano una bambola voodoo vuota.",
                     "You must be holding an empty voodoo doll."))
        return
    capelli = next((o for o in caster.contents if o.db.capelli_di is bersaglio), None)
    if not capelli:
        caster.msg(T("Devi prima tagliare dei capelli di {bersaglio} con CUT.",
                     "You must first cut some of the hair of {bersaglio} with CUT.").format(bersaglio=N(bersaglio)))
        return
    bambola_vuota.delete()
    capelli.delete()
    from evennia.utils import create
    bambola = _crea("typeclasses.objects.Object", T("una bambola voodoo di {nome}", "a voodoo doll of {nome}").format(nome=N(bersaglio)), location=caster)
    imposta_bilingue(bambola, "desc", T("Una bambola personalizzata, legata a {bersaglio} da un filo invisibile.",
                        "A personalized doll, bound to {bersaglio} by an invisible thread.").format(bersaglio=N(bersaglio)))
    bambola.db.bambola_di = bersaglio
    bambola.db.integrita = 100
    # chi l'ha consacrata: solo lui o lei puo' usarla (audit del 15 dicembre 2026, MAG-9)
    bambola.db.creata_da = caster
    caster.msg(magia(T("Combini capelli e bambola: {bambola} e' ora pronta.",
                       "You combine hair and doll: {bambola} is now ready.").format(bambola=N(bambola))))


def _effetto_counter_magic(caster, bersaglio, testo):
    # Semplificazione dichiarata: a differenza di Cancellazione/Dissolvere
    # la Magia (che rimuovono tutto insieme), la fonte descrive Contromagia
    # come mirata a un singolo effetto per nome - qui, non avendo un
    # registro di effetti "nominabili" dal giocatore, si rimuove un solo
    # effetto scelto a caso tra quelli attivi invece di tutti insieme.
    stati = list((bersaglio.db.stati or {}).keys())
    if stati:
        rimuovi_stato(bersaglio, random.choice(stati))
        caster.location.msg_contents(magia(T("{attore} dissolve un singolo effetto magico su {bersaglio}.",
                                             "{attore} dispels a single magical effect on {bersaglio}.").format(attore=N(caster), bersaglio=N(bersaglio))))
    else:
        caster.msg(T("{bersaglio} non ha effetti magici rimuovibili in questo modo.",
                     "{bersaglio} has no magical effects that can be removed this way.").format(bersaglio=N(bersaglio)))


def _effetto_dispel_room(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} tenta di dissolvere ogni effetto magico nella stanza.",
                                         "{attore} tries to dispel every magical effect in the room.").format(attore=N(caster))))
    for presente in list(caster.location.contents):
        if getattr(presente, "vivo", False):
            _dissolvi_tutto(presente)


def _effetto_create_grimoire(caster, bersaglio, testo):
    from evennia.utils import create
    libro = _crea("typeclasses.objects.Object", T("un grimorio", "a grimoire"), location=caster)
    imposta_bilingue(libro, "desc", T("Un libro magico su cui annotare le Discipline scoperte in giro per il "
                      "mondo.",
                      "A magic book in which to record the Disciplines discovered around the "
                      "world."))
    caster.msg(magia(T("{libro} si materializza tra le tue mani.",
                       "{libro} materializes in your hands.").format(libro=N(libro))))


def _effetto_curse_of_the_mummy(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "bonus_colpire", -25, 120, T("La Maledizione della Mummia su {bersaglio} svanisce.",
                                                                    "The Curse of the Mummy on {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    applica_stato(bersaglio, "maledetto", 120, None)
    caster.location.msg_contents(magia(T("L'anima di {bersaglio} si macchia di un'antica maledizione.",
                                         "The soul of {bersaglio} is stained by an ancient curse.").format(bersaglio=N(bersaglio))))


def _trova_uscita_portale(caster, testo):
    from world.porte import trova_uscita
    return trova_uscita(caster, (testo or "").strip()) if testo else None


def _effetto_destroy_portal(caster, bersaglio, testo):
    if not bersaglio or "varco arcano" not in getattr(bersaglio, "key", ""):  # non tradurre
        caster.msg(T("Non e' un portale.", "That is not a portal."))
        return
    stanza = bersaglio.location
    bersaglio.delete()
    if stanza:
        stanza.msg_contents(T("Un portale si richiude e svanisce.", "A portal closes and vanishes."))


def _effetto_dispel_portals(caster, bersaglio, testo):
    chiusi = 0
    for uscita in list(caster.location.exits):
        if "varco arcano" in uscita.key:  # non tradurre
            uscita.delete()
            chiusi += 1
    caster.location.msg_contents(magia(T("{attore} dissolve {chiusi} portali nella stanza.",
                                         "{attore} dispels {chiusi} portals in the room.").format(attore=N(caster), chiusi=chiusi) if chiusi else T("{attore} non trova portali da dissolvere.",
                                                                                                                "{attore} finds no portals to dispel.").format(attore=N(caster))))


def _effetto_divine_portal(caster, bersaglio, testo):
    if (caster.db.fame or 0) < 10:
        caster.msg(T("Ti servono almeno 10 punti Fama per questo incantesimo.",
                     "You need at least 10 Fame points for this spell."))
        return
    # Audit del 15 dicembre 2026 (MAG-10): come il Portale
    _dissolvi_ancore_vietate(caster)
    rifiuto = _rifiuto_portale(caster)
    if rifiuto:
        caster.msg(rifiuto)
        return
    ancora = caster.db.ancora_psichica
    if not ancora or not ancora.pk:
        caster.msg(T("Devi prima ancorare un luogo con Ancora Psichica per aprire un varco "
                     "verso di esso.",
                     "You must first anchor a place with Psychic Anchor to open a portal to "
                     "it."))
        return
    caster.db.fame -= 10
    from evennia.utils import create, delay
    origine = caster.location
    andata = _crea("typeclasses.exits.Exit", T("un varco arcano", "an arcane gate"), location=origine, destination=ancora)
    ritorno = _crea("typeclasses.exits.Exit", T("un varco arcano", "an arcane gate"), location=ancora, destination=origine)
    caster.location.msg_contents(magia(T("{attore} apre un Portale Divino, capace di attraversare i confini di "
                                         "zona!",
                                         "{attore} opens a Divine Portal, able to cross zone boundaries!").format(attore=N(caster))))

    _programma(120, _chiudi_varchi, andata, ritorno)


def _effetto_personalize_portal(caster, bersaglio, testo):
    if not bersaglio or "varco arcano" not in getattr(bersaglio, "key", ""):  # non tradurre
        caster.msg(T("Non e' un portale.", "That is not a portal."))
        return
    bersaglio.locks.add(f"traverse:id({caster.id}) or perm(Builder)")
    caster.msg(magia(T("{bersaglio} e' ora personalizzato: solo tu puoi attraversarlo.",
                       "{bersaglio} is now personalized: only you can pass through it.").format(bersaglio=N(bersaglio))))


def _aura_allineamento(personaggio):
    valore = personaggio.db.alignment or 0
    if valore > 100:
        return "verde"
    if valore < -100:
        return "rossa"
    return None


def _effetto_detect_evil(caster, bersaglio, testo):
    righe = []
    for presente in caster.location.contents:
        if getattr(presente, "vivo", False) and (presente.db.alignment or 0) < -100:
            righe.append(T("  {presente} e' avvolto/a da un'aura rossa.",
                           "  {presente} is surrounded by a red aura.").format(presente=N(presente)))
    caster.msg(unisci("\n", righe) if righe else T("Non percepisci nessuna aura malvagia nei dintorni.",
                                                "You sense no evil aura nearby."))


def _effetto_detect_good(caster, bersaglio, testo):
    righe = []
    for presente in caster.location.contents:
        if getattr(presente, "vivo", False) and (presente.db.alignment or 0) > 100:
            righe.append(T("  {presente} e' avvolto/a da un'aura verde.",
                           "  {presente} is surrounded by a green aura.").format(presente=N(presente)))
    caster.msg(unisci("\n", righe) if righe else T("Non percepisci nessuna aura benevola nei dintorni.",
                                                "You sense no benevolent aura nearby."))


def _effetto_exorcism(caster, bersaglio, testo):
    if not _e_non_morto(bersaglio):
        caster.msg(T("{bersaglio} non e' non-morto/a: l'Esorcismo non ha alcun effetto.",
                     "{bersaglio} is not undead: the Exorcism has no effect.").format(bersaglio=N(bersaglio)))
        return
    danno = random.randint(35, 55)
    if _ha_simbolo_clericale(caster):  # MAG-19
        danno = round(danno * MOLTIPLICATORE_ESORCISMO_CON_SIMBOLO)
    _infliggi_danno_magico(caster, bersaglio, danno, T("viene investito/a da una raffica di energia sacra",
                                                       "is struck by a blast of holy energy"))


def _effetto_farsight(caster, bersaglio, testo):
    stanza = bersaglio.location if bersaglio else caster.location
    righe = [T("Vista Lunga da {stanza}:", "Farsight from {stanza}:").format(stanza=N(stanza))]
    for uscita in stanza.exits:
        if uscita.destination:
            altre_uscite = [N(u) for u in uscita.destination.exits]
            righe.append(T("  verso {uscita}: {v2} (uscite: {v3})",
                           "  toward {uscita}: {v2} (exits: {v3})").format(uscita=N(uscita), v2=N(uscita.destination), v3=unisci(", ", altre_uscite) if altre_uscite else T("nessuna", "none")))
    caster.msg(unisci("\n", righe))


def _effetto_fatigue(caster, bersaglio, testo):
    bersaglio.db.move = max(0, (bersaglio.db.move or 0) - random.randint(50, 100))
    applica_buff_temporaneo(bersaglio, "mod_temp_str", -4, 60, T("{bersaglio} riprende la propria Forza.",
                                                                 "{bersaglio} regains their Strength.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} sente la propria vitalita' prosciugarsi.",
                                         "{bersaglio} feels their vitality drain away.").format(bersaglio=N(bersaglio))))
    if not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)


def _effetto_flamestrike(caster, bersaglio, testo):
    danno = random.randint(35, 55)
    _infliggi_danno_magico(caster, bersaglio, danno, T("viene investito/a da una colonna di fuoco",
                                                       "is engulfed by a column of fire"))


def _effetto_giant_strength(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_str", 9, 60, T("{bersaglio} riprende la propria Forza naturale.",
                                                                "{bersaglio} regains their natural Strength.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} sente la forza di un gigante scorrere nelle proprie membra.",
                                         "{bersaglio} feels the strength of a giant flow through their limbs.").format(bersaglio=N(bersaglio))))


def _effetto_godlike_strength(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_str", 14, 60, T("{bersaglio} riprende la propria Forza naturale.",
                                                                 "{bersaglio} regains their natural Strength.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} sente una forza quasi divina scorrere nelle proprie membra.",
                                         "{bersaglio} feels an almost divine strength flow through their limbs.").format(bersaglio=N(bersaglio))))


def _effetto_heatstrike(caster, bersaglio, testo):
    from world.equipment import arma_equipaggiata
    arma = arma_equipaggiata(bersaglio)
    if not arma:
        caster.msg(T("{bersaglio} non impugna nessuna arma da colpire.",
                     "{bersaglio} is not wielding any weapon to strike.").format(bersaglio=N(bersaglio)))
        return
    if not arma.db.indistruttibile:  # Permanenza (audit del 15 dicembre 2026, MAG-19)
        arma.db.condizione = max(0, _condizione(arma) - random.randint(15, 30))
    caster.location.msg_contents(magia(T("{attore} dirige un getto di calore contro l'arma di {bersaglio}!",
                                         "{attore} directs a blast of heat at the weapon of {bersaglio}!").format(attore=N(caster), bersaglio=N(bersaglio))))
    if not arma.db.nodrop and random.randint(1, 100) <= 25:
        # Stesso difetto e stessa correzione di DISARM
        # (world/mosse_speciali.py): lo slot svuotato a mano lasciava
        # l'arma segnata come indossata.
        from world.equipment import togli_se_indossato
        togli_se_indossato(bersaglio, arma)
        arma.move_to(bersaglio.location, quiet=True)
        caster.location.msg_contents(magia(T("{arma} cade a terra, troppo rovente per essere impugnata!",
                                             "{arma} falls to the ground, too hot to hold!").format(arma=N(arma))))


def _effetto_incognito(caster, bersaglio, testo):
    if caster.db.maschera:
        caster.db.maschera = None
        caster.db.maschera_en = None
        caster.location.msg_contents(magia(T("L'illusione attorno a {attore} svanisce.",
                                             "The illusion around {attore} fades.").format(attore=N(caster))))
        return
    caster.db.maschera = bersaglio.key
    caster.db.maschera_en = nome_per(bersaglio, "en")
    caster.msg(magia(T("Assumi l'aspetto di {bersaglio}, ovunque esso si trovi realmente.",
                       "You take on the appearance of {bersaglio}, wherever they truly are.").format(bersaglio=N(bersaglio))))


def _effetto_metamorphosis(caster, bersaglio, testo):
    # La fonte segnala esplicitamente questo incantesimo come disabilitato
    # ("THIS SPELL HAS BEEN TEMPORARILY DISABLED") - onorato come Lich/Metamorfosi.
    caster.msg(T("Inizi a mutare forma, ma l'incantesimo si blocca a meta': questo potere "
                 "resta oltre la tua portata per ora.",
                 "You begin to change shape, but the spell stalls halfway: this power "
                 "remains beyond your reach for now."))


def _effetto_infravision(caster, bersaglio, testo):
    # Fase K, sedicesima tornata: rimossa la vecchia "cura" dello stato
    # "cieco" - era un rattoppo per la versione precedente di Oscurita'
    # (che accecava tutti invece di scurire davvero la stanza, vedi
    # _effetto_darkness); ora che Oscurita' non tocca piu' "cieco",
    # curarlo qui sarebbe scorretto (Infravisione non e' una cura per
    # Accecamento, la fonte non lo suggerisce in nessun modo).
    caster.msg(magia(T("{bersaglio} potra' vedere anche nell'oscurita' piu' totale.",
                       "{bersaglio} will be able to see even in the deepest darkness.").format(bersaglio=N(bersaglio))))
    applica_stato(bersaglio, "vede_al_buio", 600, T("{bersaglio} non vede piu' al buio.",
                                                    "{bersaglio} can no longer see in the dark.").format(bersaglio=N(bersaglio)))


_MESSAGGI_ORACOLO = [
    T("'Cio' che cerchi giace dove l'ombra e' piu' lunga.'",
      "'What you seek lies where the shadow is longest.'"),
    T("'Non tutte le porte si aprono con una chiave.'", "'Not every door opens with a key.'"),
    T("'Il tempo scorre diversamente per chi ha visto troppo.'",
      "'Time flows differently for those who have seen too much.'"),
    T("'Guarda oltre cio' che sembra, non cio' che e'.'", "'Look beyond what seems, not at what is.'"),
]


def _effetto_lesser_oracle(caster, bersaglio, testo):
    caster.msg(magia(T("Uno spirito oracolare appare per un istante, sussurrando: {v1}",
                       "An oracular spirit appears for an instant, whispering: {v1}").format(v1=random.choice(_MESSAGGI_ORACOLO))))


def _effetto_mage_light(caster, bersaglio, testo):
    # Fase K, sedicesima tornata: ora un vero effetto sulla stanza
    # (world/illuminazione.py), tramite lo stesso schema stato-con-
    # scadenza gia' usato per Oscurita' - prima impostava solo un flag
    # (db.meteo_luce_temp) mai letto da nessuno, e usava evennia.utils.delay
    # (non persistente: si sarebbe perso a un reload del server). 1800
    # secondi (30 minuti) e' la stessa durata gia' scelta in
    # precedenza per "a very long-lasting source of light"
    # (helps/continual_light.txt) - nessuna fonte da' un numero esatto.
    applica_stato(caster.location, "luce_magica", 1800, None)
    caster.msg(magia(T("Raccogli la luce attorno a te in una piccola sfera luminosa.",
                       "You gather the light around you into a small glowing sphere.")))


def _effetto_zap(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(4, 8), T("viene colpito/a da un fascio di energia viola",
                                                                      "is struck by a beam of violet energy"))


def _effetto_magic_zapper(caster, bersaglio, testo):
    _infliggi_danno_magico(caster, bersaglio, random.randint(20, 32), T("viene crivellato/a da una raffica di energia",
                                                                        "is riddled by a volley of energy"))


def _effetto_magical_campfire(caster, bersaglio, testo):
    ripristino = 15
    # il lanciatore puo' essere un NPC posseduto da uno Yithiano, senza
    # mana ne' movimento: _ricarica ignora le riserve che non ha.
    # Audit del 15 dicembre 2026 (MAG-2): il Falo' rendeva anche 15 mana a
    # fronte di un costo di 8-15: mana infinito, lancio dopo lancio. Ora
    # ristora corpo e gambe, non la magia.
    _ricarica(caster, "hp", ripristino)
    _ricarica(caster, "move", ripristino * 2)
    caster.location.msg_contents(magia(T("{attore} accende un falo' arcano, recuperando immediatamente le forze.",
                                         "{attore} kindles an arcane campfire, instantly recovering their "
                                         "strength.").format(attore=N(caster))))


def _effetto_mana_shield(caster, bersaglio, testo):
    bersaglio = bersaglio or caster
    # Semplificazione dichiarata: la fonte impone "non si possono avere
    # entrambi Scudo di Mana e Scudo Magico attivi insieme", ma
    # bonus_ca_temp e' condiviso da troppi altri incantesimi difensivi per
    # azzerarlo in sicurezza (vedi nota su Scudo Elementale piu' sopra) -
    # qui si somma semplicemente come qualunque altro buff.
    applica_buff_temporaneo(bersaglio, "bonus_ca_temp", 15, 90, T("Lo Scudo di Mana di {bersaglio} svanisce.",
                                                                  "The Mana Shield of {bersaglio} fades.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("Una debole sfera di energia avvolge {bersaglio}.",
                                         "A faint sphere of energy envelops {bersaglio}.").format(bersaglio=N(bersaglio))))


def _effetto_mana_storage(caster, bersaglio, testo):
    mana_totale = caster.db.mana or 0
    if mana_totale <= 0:
        caster.msg(T("Non hai mana da immagazzinare.", "You have no mana to store."))
        return
    pillola_valore = max(1, mana_totale // 5)
    caster.db.mana = 0
    from evennia.utils import create
    pillola = _crea("typeclasses.objects.Object", T("una pillola di mana", "a mana pill"), location=caster)
    imposta_bilingue(pillola, "desc", T("Una piccola pillola che pulsa di energia arcana repressa.",
                        "A small pill pulsing with pent-up arcane energy."))
    pillola.db.mana_ripristino = pillola_valore
    caster.msg(magia(T("Consumi tutto il tuo mana per creare {pillola} (ripristinera' "
                       "{pillola_valore} mana).",
                       "You consume all your mana to create {pillola} (it will restore "
                       "{pillola_valore} mana).").format(pillola=N(pillola), pillola_valore=pillola_valore)))


def _effetto_mana_transfer(caster, bersaglio, testo):
    quantita = min(caster.db.mana or 0, 20)
    if quantita <= 0:
        caster.msg(T("Non hai mana da trasferire.", "You have no mana to transfer."))
        return
    if bersaglio.db.mana_max is None:
        caster.msg(T("{bersaglio} non ha alcuna riserva di mana da colmare.",
                     "{bersaglio} has no mana reserve to fill.").format(bersaglio=N(bersaglio)))
        return
    caster.db.mana -= quantita
    _ricarica(bersaglio, "mana", quantita)
    caster.location.msg_contents(magia(T("{attore} trasferisce parte del proprio mana a {bersaglio}.",
                                         "{attore} transfers part of their mana to {bersaglio}.").format(attore=N(caster), bersaglio=N(bersaglio))))


def _effetto_material_anchor(caster, bersaglio, testo):
    # Audit del 15 dicembre 2026 (MAG-10): come l'Ancora Psichica, niente
    # ancore nelle stanze private. E il nome della stanza nella lingua di
    # chi legge (MAG-17), non la chiave italiana.
    # Decisione dell'utente del 17 dicembre: anche le stanze fuori portata
    if _ancoraggio_vietato(caster.location, caster):
        caster.msg(NON_ANCORABILE)
        return
    caster.db.ancora_materiale = caster.location
    caster.msg(magia(T("Crei un'ancora materiale permanente in {v1}.",
                       "You create a permanent material anchor in {v1}.").format(v1=N(caster.location))))


def _effetto_power_word(caster, bersaglio, testo):
    # Confermato dalla fonte: "By itself, it does nothing" - nessuna quest
    # di questo porting controlla ancora una parola/stanza specifica.
    caster.msg(T("Pronunci '{testo}', ma per ora non succede nulla.",
                 "You pronounce '{testo}', but for now nothing happens.").format(testo=testo))


def _effetto_primal_scream(caster, bersaglio, testo):
    danno = random.randint(18, 30)
    caster.location.msg_contents(magia(T("{attore} emette un urlo arcano assordante!",
                                         "{attore} lets out a deafening arcane scream!").format(attore=N(caster))))
    _infliggi_danno_magico(caster, bersaglio, danno, T("viene scosso/a dall'urlo", "is shaken by the scream"))


def _effetto_refresh(caster, bersaglio, testo):
    _ricarica(bersaglio, "move", random.randint(20, 40))
    from world.effetti import rimuovi_stato
    rimuovi_stato(bersaglio, "affaticato")
    caster.location.msg_contents(magia(T("{bersaglio} si sente un po' piu' riposato/a.",
                                         "{bersaglio} feels a little more rested.").format(bersaglio=N(bersaglio))))


def _effetto_restore_limb(caster, bersaglio, testo):
    _cura(caster, bersaglio, random.randint(15, 25), T("Ripristina Arto", "Restore Limb"))


def _effetto_silence(caster, bersaglio, testo):
    caster.location.msg_contents(magia(T("{attore} ammutolisce l'intera stanza!",
                                         "{attore} silences the entire room!").format(attore=N(caster))))
    for presente in list(caster.location.contents):
        # Audit del 15 dicembre 2026 (MAG-16): risparmia newbie e intoccabili
        # (il lanciatore resta coinvolto, come prima)
        if presente is not caster and not _aggredibile_ad_area(caster, presente):
            continue
        if getattr(presente, "vivo", False):
            applica_stato(presente, "muto", 45, T("{presente} ritrova la voce.",
                                                  "{presente} finds their voice again.").format(presente=N(presente)))


def _effetto_slow(caster, bersaglio, testo):
    applica_buff_temporaneo(bersaglio, "mod_temp_dex", -8, 60, T("{bersaglio} riprende la propria velocita' naturale.",
                                                                 "{bersaglio} regains their natural speed.").format(bersaglio=N(bersaglio)))
    caster.location.msg_contents(magia(T("{bersaglio} rallenta innaturalmente.",
                                         "{bersaglio} slows down unnaturally.").format(bersaglio=N(bersaglio))))
    if not bersaglio.db.combat_target and bersaglio is not caster:
        bersaglio.avvia_combattimento(caster)


def _effetto_step_lightly(caster, bersaglio, testo):
    _ricarica(bersaglio, "move", random.randint(60, 100))
    caster.location.msg_contents(magia(T("{bersaglio} si sente molto piu' riposato/a.",
                                         "{bersaglio} feels much more rested.").format(bersaglio=N(bersaglio))))


def _effetto_true_invis(caster, bersaglio, testo):
    applica_stato(caster, "vera_invisibilita", 900, None)
    rendi_invisibile(caster, 900, T("{attore} ridiventa visibile.",
                                    "{attore} becomes visible again.").format(attore=N(caster)))
    caster.msg(magia(T("Ti dissolvi quasi completamente: nemmeno chi sa Rilevare l'Invisibile "
                       "potra' vederti, nemmeno in combattimento.",
                       "You dissolve almost completely: not even those who cast Detect Invis "
                       "will see you, not even in combat.")))


def _effetto_true_sight(caster, bersaglio, testo):
    applica_stato(caster, "vede_attraverso_maschere", 300, T("Non riesci piu' a vedere attraverso le illusioni.",
                                                             "You can no longer see through illusions."))
    caster.msg(magia(T("I tuoi occhi si affinano: per un po' vedrai attraverso ogni illusione, "
                       "inclusa quella di {bersaglio}.",
                       "Your eyes sharpen: for a while you will see through every illusion, "
                       "including that of {bersaglio}.").format(bersaglio=N(bersaglio))))


_EFFETTI = {
    "cure_light": _effetto_cure_light,
    "shocking_grasp": _effetto_shocking_grasp,
    "bless": _effetto_bless,
    "detect_magic": _effetto_detect_magic,
    "mask_self": _effetto_mask_self,
    "clairvoyance": _effetto_clairvoyance,

    "acid_blast": _effetto_acid_blast,
    "acid_breath": _effetto_acid_breath,
    "burning_hands": _effetto_burning_hands,
    "cause_light": _effetto_cause_light,
    "cause_serious": _effetto_cause_serious,
    "cause_critical": _effetto_cause_critical,
    "harm": _effetto_harm,
    "chill_touch": _effetto_chill_touch,
    "colour_spray": _effetto_colour_spray,
    "demonfire": _effetto_demonfire,
    "fire_breath": _effetto_fire_breath,
    "frost_breath": _effetto_frost_breath,
    "lightning_breath": _effetto_lightning_breath,
    "fireball": _effetto_fireball,
    "lightning_bolt": _effetto_lightning_bolt,
    "magic_missile": _effetto_magic_missile,
    "magefire": _effetto_magefire,
    "energy_drain": _effetto_energy_drain,
    "dispel_evil": _effetto_dispel_evil,
    "dispel_good": _effetto_dispel_good,

    "call_lightning": _effetto_call_lightning,
    "chain_lightning": _effetto_chain_lightning,
    "gas_breath": _effetto_gas_breath,
    "earthquake": _effetto_earthquake,

    "cure_serious": _effetto_cure_serious,
    "cure_critical": _effetto_cure_critical,
    "heal": _effetto_heal,
    "mass_healing": _effetto_mass_healing,
    "regeneration": _effetto_regeneration,

    "haste": _effetto_haste,
    "strength": _effetto_strength,
    "weaken": _effetto_weaken,
    "age": _effetto_age,
    "youth": _effetto_youth,
    "harden_skin": _effetto_harden_skin,
    "elemental_shield": _effetto_elemental_shield,
    "shield": _effetto_shield,
    "lesser_protection": _effetto_lesser_protection,
    "absorb_magic": _effetto_absorb_magic,
    "protection_evil": _effetto_protection_evil,
    "protection_good": _effetto_protection_good,
    "frenzy": _effetto_frenzy,
    "fly": _effetto_fly,
    "water_breathing": _effetto_water_breathing,
    "vocalize": _effetto_vocalize,

    "blindness": _effetto_blindness,
    "cure_blindness": _effetto_cure_blindness,
    "curse": _effetto_curse,
    "remove_curse": _effetto_remove_curse,
    "mute": _effetto_mute,
    "sleep": _effetto_sleep,
    "charm_person": _effetto_charm_person,
    "calm": _effetto_calm,
    "remove_fear": _effetto_remove_fear,
    "poison": _effetto_poison,
    "cure_poison": _effetto_cure_poison,
    "plague": _effetto_plague,
    "cure_disease": _effetto_cure_disease,
    "faerie_fire": _effetto_faerie_fire,

    "dispel_magic": _effetto_dispel_magic,
    "cancellation": _effetto_cancellation,
    "negate_alignment": _effetto_negate_alignment,

    "detect_hidden": _effetto_detect_hidden,
    "detect_invis": _effetto_detect_invis,
    "faerie_fog": _effetto_faerie_fog,
    "detect_poison": _effetto_detect_poison,
    "know_alignment": _effetto_know_alignment,
    "identify": _effetto_identify,
    "vision": _effetto_vision,
    "locate_object": _effetto_locate_object,
    "continual_light": _effetto_continual_light,
    "aura": _effetto_aura,

    "invis": _effetto_invis,
    "mass_invis": _effetto_mass_invis,
    "remove_invis": _effetto_remove_invis,

    "teleport": _effetto_teleport,
    "gate": _effetto_gate,
    "psychic_anchor": _effetto_psychic_anchor,
    "word_of_recall": _effetto_word_of_recall,
    "portal": _effetto_portal,
    "pass_door": _effetto_pass_door,
    "ventriloquate": _effetto_ventriloquate,

    "lesser_possession": _effetto_lesser_possession,
    "greater_possession": _effetto_greater_possession,

    "summon_familier": _effetto_summon_familier,
    "holy_word": _effetto_holy_word,
    "summon": _effetto_summon,

    "enchant_weapon": _effetto_enchant_weapon,
    "enchant_armor": _effetto_enchant_armor,
    "brand": _effetto_brand,

    "create_food": _effetto_create_food,
    "create_buffet": _effetto_create_buffet,
    "create_water": _effetto_create_water,
    "create_spring": _effetto_create_spring,
    "create_potion": _effetto_create_potion,

    "control_weather": _effetto_control_weather,

    "asceticism": _effetto_asceticism,
    "burden_of_blubber": _effetto_burden_of_blubber,
    "slender_lines": _effetto_slender_lines,
    "burning_thirst": _effetto_burning_thirst,
    "gnawing_hunger": _effetto_gnawing_hunger,
    "change_size": _effetto_change_size,
    "free_grog": _effetto_free_grog,
    "ghastly_sobriety": _effetto_ghastly_sobriety,
    "hallucinate": _effetto_hallucinate,
    "relax": _effetto_relax,

    "animate_dead": _effetto_animate_dead,
    "lich": _effetto_lich,
    "darkness": _effetto_darkness,
    "mummify": _effetto_mummify,
    "desecrate": _effetto_desecrate,
    "soul_blade": _effetto_soul_blade,
    "doppelganger": _effetto_doppelganger,
    "spring_of_blood": _effetto_spring_of_blood,
    "fist_of_azathoth": _effetto_fist_of_azathoth,
    "unrest": _effetto_unrest,

    "mortalize": _effetto_mortalize,
    "summon_old": _effetto_summon_old,
    "soul_guard": _effetto_soul_guard,

    "trance": _effetto_trance,
    "true_dreaming": _effetto_true_dreaming,
    "rude_awakening": _effetto_rude_awakening,
    "recurring_dream": _effetto_recurring_dream,
    "enchanted_sleep": _effetto_enchanted_sleep,
    "accursed_sleep": _effetto_accursed_sleep,

    "astral_walk": _effetto_astral_walk,
    "astral_blast": _effetto_astral_blast,
    "mind_meld": _effetto_mind_meld,

    "create_seed": _effetto_create_seed,
    "drain_vitality": _effetto_drain_vitality,
    "insect_curse": _effetto_insect_curse,
    "wolfbite": _effetto_wolfbite,

    "magical_duel": _effetto_magical_duel,
    "mental_shield": _effetto_mental_shield,
    "psi_twister": _effetto_psi_twister,
    "telekinesis": _effetto_telekinesis,
    "terror_of_the_old": _effetto_terror_of_the_old,
    "wrath_of_cthugha": _effetto_wrath_of_cthugha,
    "wrath_of_ithaqua": _effetto_wrath_of_ithaqua,

    "animate_weapon": _effetto_animate_weapon,
    "consistence": _effetto_consistence,
    "permanence": _effetto_permanence,
    "recharge": _effetto_recharge,
    "universality": _effetto_universality,
    "personalize_weapon": _effetto_personalize_weapon,

    "armor_of_ygolonac": _effetto_armor_of_ygolonac,
    "curse_of_the_hunter": _effetto_curse_of_the_hunter,

    "clerical_symbol": _effetto_clerical_symbol,
    "revenge_of_cthugha": _effetto_revenge_of_cthugha,
    "revenge_of_ithaqua": _effetto_revenge_of_ithaqua,
    "revenge_of_tsathoggua": _effetto_revenge_of_tsathoggua,
    "revenge_of_yog": _effetto_revenge_of_yog,
    "globe_of_protection": _effetto_globe_of_protection,
    "sanctuary": _effetto_sanctuary,
    "armor": _effetto_armor,

    "bark_skin": _effetto_bark_skin,
    "stone_skin": _effetto_stone_skin,
    "iron_skin": _effetto_iron_skin,
    "steel_skin": _effetto_steel_skin,

    "dark_blessing": _effetto_dark_blessing,
    "bestow_blessing": _effetto_bestow_blessing,

    "blade_of_fury": _effetto_blade_of_fury,

    "fire_shield": _effetto_fire_shield,
    "frost_shield": _effetto_frost_shield,
    "lightning_shield": _effetto_lightning_shield,
    "blessing_of_cthugha": _effetto_blessing_of_cthugha,
    "blessing_of_ithaqua": _effetto_blessing_of_ithaqua,
    "blessing_of_yog": _effetto_blessing_of_yog,
    "blessing_of_tsathoggua": _effetto_blessing_of_tsathoggua,
    "word_of_cthugha": _effetto_word_of_cthugha,
    "word_of_ithaqua": _effetto_word_of_ithaqua,
    "word_of_yog": _effetto_word_of_yog,
    "word_of_tsathoggua": _effetto_word_of_tsathoggua,

    "stun_breath": _effetto_stun_breath,

    "call_pet": _effetto_call_pet,
    "create_figurine": _effetto_create_figurine,
    "dimensional_pouch": _effetto_dimensional_pouch,
    "elder_watcher": _effetto_elder_watcher,
    "summon_spirit": _effetto_summon_spirit,
    "lesser_creation": _effetto_lesser_creation,
    "greater_creation": _effetto_greater_creation,

    "cause_riot": _effetto_cause_riot,
    "change_sex": _effetto_change_sex,
    "chaos": _effetto_chaos,
    "entropy": _effetto_entropy,

    "acid_rain": _effetto_acid_rain,
    "agony": _effetto_agony,
    "fear": _effetto_fear,
    "paralysis": _effetto_paralysis,
    "confuse_hunters": _effetto_confuse_hunters,
    "consecrate_doll": _effetto_consecrate_doll,
    "counter_magic": _effetto_counter_magic,
    "dispel_room": _effetto_dispel_room,
    "create_grimoire": _effetto_create_grimoire,
    "curse_of_the_mummy": _effetto_curse_of_the_mummy,
    "destroy_portal": _effetto_destroy_portal,
    "dispel_portals": _effetto_dispel_portals,
    "divine_portal": _effetto_divine_portal,
    "personalize_portal": _effetto_personalize_portal,
    "detect_evil": _effetto_detect_evil,
    "detect_good": _effetto_detect_good,
    "exorcism": _effetto_exorcism,
    "farsight": _effetto_farsight,
    "fatigue": _effetto_fatigue,
    "flamestrike": _effetto_flamestrike,
    "giant_strength": _effetto_giant_strength,
    "godlike_strength": _effetto_godlike_strength,
    "heatstrike": _effetto_heatstrike,
    "incognito": _effetto_incognito,
    "metamorphosis": _effetto_metamorphosis,
    "infravision": _effetto_infravision,
    "lesser_oracle": _effetto_lesser_oracle,
    "mage_light": _effetto_mage_light,
    "zap": _effetto_zap,
    "magic_zapper": _effetto_magic_zapper,
    "magical_campfire": _effetto_magical_campfire,
    "mana_shield": _effetto_mana_shield,
    "mana_storage": _effetto_mana_storage,
    "mana_transfer": _effetto_mana_transfer,
    "material_anchor": _effetto_material_anchor,
    "power_word": _effetto_power_word,
    "primal_scream": _effetto_primal_scream,
    "refresh": _effetto_refresh,
    "restore_limb": _effetto_restore_limb,
    "silence": _effetto_silence,
    "slow": _effetto_slow,
    "step_lightly": _effetto_step_lightly,
    "true_invis": _effetto_true_invis,
    "true_sight": _effetto_true_sight,
}
