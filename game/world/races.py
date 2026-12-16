"""
Registro delle razze giocabili di CthulhuMUD ITA Redux.

Le 6 razze catalogate dal sito originale. Nessun bonus numerico diretto:
i modificatori di attributo dipendono dalla professione di partenza scelta
(vedi world/professions_newbie.py), non dalla razza in se'.
"""

from world.lingua import T

RACES = {
    "human": {
        "nome": T("Umano", "Human"),
        "nome_plurale": T("Umani", "Humans"),
        "descrizione": T(
            "Discendenti delle scimmie, orgogliosi di progressi tecnologici "
            "minuscoli. Razza raccomandata a chi e' nuovo al gioco.",
            "Descendants of apes, proud of their tiny technological "
            "advances. The race recommended for those new to the game.",
        ),
        "difficolta": T("consigliata ai nuovi giocatori", "recommended for new players"),
    },
    "deep_one": {
        "nome": T("Profondo", "Deep One"),
        "nome_plurale": T("Profondi", "Deep Ones"),
        "descrizione": T(
            "Razza anfibia al servizio di Padre Dagon e Madre Hydra, con forti "
            "legami anche con Cthulhu. Ignota nelle acque dolci, vive in citta' "
            "sommerse come Y'ha-nthlei; spesso impiega gli Shoggoth come servitori.",
            "An amphibious race serving Father Dagon and Mother Hydra, with strong "
            "ties to Cthulhu as well. Unknown in fresh water, they dwell in sunken "
            "cities such as Y'ha-nthlei, and often keep Shoggoths as servants.",
        ),
        "difficolta": T("normale", "normal"),
    },
    "mi_go": {
        "nome": T("Mi-Go", "Mi-Go"),
        "nome_plurale": T("Mi-Go", "Mi-Go"),
        "descrizione": T(
            "\"Funghi di Yuggoth\", specie interstellare in cerca di minerali rari. "
            "Grandi ingegneri e chirurghi: si narra di cervelli umani spediti vivi "
            "su Yuggoth per lavorare come schiavi nelle miniere.",
            "The \"Fungi from Yuggoth\", an interstellar species seeking rare minerals. "
            "Great engineers and surgeons: it is said that human brains are shipped "
            "alive to Yuggoth to toil as slaves in the mines.",
        ),
        "difficolta": T("normale", "normal"),
    },
    "shuggoth": {
        "nome": T("Shoggoth", "Shoggoth"),
        "nome_plurale": T("Shoggoth", "Shoggoths"),
        "descrizione": T(
            "Esseri amorfi mutaforma creati dagli Elder Things come servitori, "
            "poi ribellatisi. Il loro corpo non offre slot per l'equipaggiamento: "
            "fanno affidamento solo sul combattimento a mani nude.",
            "Amorphous shapeshifting beings created by the Elder Things as servants, "
            "who later rebelled. Their bodies offer no equipment slots: "
            "they rely on unarmed combat alone.",
        ),
        "difficolta": T("difficile", "hard"),
        "niente_equipaggiamento": True,
    },
    "yithian": {
        "nome": T("Yithiano", "Yithian"),
        "nome_plurale": T("Yithiani", "Yithians"),
        "descrizione": T(
            "Membri della Grande Razza di Yith, viaggiatori nel tempo che occupano "
            "corpi ospiti altrui. Il cambio di corpo (MINDTRANSFER) e' complesso "
            "e il corpo originale e' fragile: sconsigliati ai principianti assoluti.",
            "Members of the Great Race of Yith, time travelers who take over the "
            "bodies of other hosts. Changing bodies (MINDTRANSFER) is complex "
            "and the original body is frail: not advised for complete beginners.",
        ),
        "difficolta": T("molto difficile", "very hard"),
    },
    "zoog": {
        "nome": T("Zoog", "Zoog"),
        "nome_plurale": T("Zoog", "Zoogs"),
        "descrizione": T(
            "Piccoli umanoidi blu delle Dreamlands, chiassosi e dispettosi. "
            "Si narra che i bambini cattivi morti nel sonno diventino Zoog.",
            "Small blue humanoids of the Dreamlands, noisy and mischievous. "
            "It is said that naughty children who die in their sleep become Zoogs.",
        ),
        "difficolta": T("normale", "normal"),
    },
}


def nome_razza(race_id, plurale=False):
    entry = RACES.get(race_id)
    if not entry:
        return race_id
    return entry["nome_plurale"] if plurale else entry["nome"]


def trova_razza(testo):
    """La chiave di una razza da cio' che scrive il giocatore: la chiave
    interna, il nome (singolare o plurale) in italiano o in inglese, o un
    suo inizio. None se non si riconosce."""
    testo = (testo or "").strip().lower().replace("-", " ").replace("_", " ")
    if not testo:
        return None
    candidati = {}
    for rid, dati in RACES.items():
        nomi = {rid.replace("_", " ")}
        for campo in ("nome", "nome_plurale"):
            valore = dati[campo]
            for lingua in ("it", "en"):
                nomi.add(valore.per(lingua).lower().replace("-", " "))
        candidati[rid] = nomi
    for rid, nomi in candidati.items():
        if testo in nomi:
            return rid
    trovate = [rid for rid, nomi in candidati.items() if any(n.startswith(testo) for n in nomi)]
    return trovate[0] if len(trovate) == 1 else None
