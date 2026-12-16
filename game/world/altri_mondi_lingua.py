"""
Attrezzi comuni ai costruttori degli "altri mondi" (Cairo, Dreamlands,
Ulthar, Zoog Village, hub alieni, sommergibile) per dare l'inglese agli
oggetti che creano e a quelli che ritrovano gia' esistenti (vedi
TRADUZIONE.md, 3.4).

I dati delle zone sono T(italiano, inglese); qui si scrivono nel
database come attributi gemelli (key/db.nome_en, db.desc/db.desc_en).
"""

from world.lingua import Testo, imposta_bilingue, imposta_inglese, rendi


def it(valore):
    """La versione italiana di un dato (T o str)."""
    return rendi(valore, "it")


def en(valore):
    """La versione inglese di un dato (T o str)."""
    return rendi(valore, "en")


def allinea(obj, nome=None, desc=None, alias=(), attributo="desc"):
    """Da' a un oggetto del mondo il nome, gli alias e la descrizione
    inglesi. Idempotente: si chiama sia sull'oggetto appena creato sia
    su quello ritrovato.

    - nome: T(...) (il nome inglese va in db.nome_en ed e' anche alias);
      con una str normale non si scrive nessun nome inglese.
    - alias: alias inglesi in piu' (mai quelli italiani: imposta_inglese
      li ricorda in db.alias_en e potrebbe toglierli in seguito).
    - desc: T(...) per db.<attributo> e db.<attributo>_en. La si scrive
      solo se l'italiano attuale e' vuoto o uguale a quello dei dati:
      una descrizione riscritta a mano dallo staff non si tocca.
    """
    nome_en = nome.per("en") if isinstance(nome, Testo) else None
    if nome_en is not None or alias:
        imposta_inglese(obj, nome=nome_en, alias=alias)
    if desc is not None:
        attuale = obj.attributes.get(attributo, default=None)
        if not attuale or attuale == it(desc):
            imposta_bilingue(obj, attributo, desc)
    return obj
