"""
I ban di CthulhuMUD: una regola sola per il comando BAN, la regia e
ogni via d'accesso (telnet, client web, sito).

PERCHE' ESISTE (audit del 15 dicembre 2026, voci SIS-2, ACC-7, REG-9)
---------------------------------------------------------------------
Il controllo di Evennia (`DefaultAccount.is_banned`) e il nostro comando
BAN avevano quattro buchi, tutti provati dal vivo:

1. `ban caio : motivo` salvava il nome `'caio '` (lo spazio prima dei due
   punti) e il confronto per uguaglianza non scattava mai;
2. il telnet ascolta su `::` (dual-stack, vedi settings.py), quindi un
   client IPv4 arriva come `::ffff:a.b.c.d` e la regex del ban per IP non
   lo riconosceva; gli indirizzi IPv6 non si potevano bandire affatto;
3. la regex non aveva l'ancora finale: bandire `10.0.0.1` bloccava anche
   `10.0.0.12` e `10.0.0.199`;
4. sito e client web non guardavano i ban (vedi web/accesso.py e
   Account.at_post_login).

Le voci restano nel formato di Evennia, `(nome, ip, ipregex, data,
motivo)` in `ServerConfig("server_bans")`, cosi' il resto di Evennia e
le liste gia' salvate continuano a leggersi. Per il confronto pero' non si
usa piu' la regex salvata: si ricava tutto dal testo dell'indirizzo, con
il modulo `ipaddress`. Le voci vecchie (nomi con spazi, regex senza
ancora) si leggono quindi gia' nel modo giusto, senza migrare nulla.

Forme accettate per un indirizzo:
    203.0.113.7          un IPv4
    203.0.113.*          IPv4 con caratteri jolly (uno o piu' ottetti)
    203.0.113.0/24       una rete IPv4
    2001:db8::7          un IPv6
    2001:db8::/48        una rete IPv6
    ::ffff:203.0.113.7   un IPv4 scritto alla maniera dual-stack (diventa 203.0.113.7)

Questo modulo importa in testa solo la libreria standard: la parte sugli
indirizzi si usa anche nel Portal (server/conf/telnet.py).
"""

import ipaddress
import re
import time

# Ottetto IPv4 o carattere jolly: "203.0.*.*"
_IPV4_JOLLY = re.compile(r"^(\d{1,3}|\*)\.(\d{1,3}|\*)\.(\d{1,3}|\*)\.(\d{1,3}|\*)$")

# Indirizzi da cui arriva il traffico gia' passato da Apache (sito e
# client web): bandirli chiuderebbe fuori tutti.
_LOOPBACK = (ipaddress.ip_network("127.0.0.0/8"), ipaddress.ip_network("::1/128"))


# ------------------------------------------------------------ indirizzi


def normalizza_indirizzo(indirizzo):
    """L'indirizzo di una sessione nella forma che si confronta: senza
    spazi, minuscolo, e con gli IPv4 mappati (`::ffff:a.b.c.d`) riportati
    a IPv4. Accetta anche la tupla (host, porta, ...) di Twisted. Se non e'
    un indirizzo valido lo restituisce ripulito, senza errori."""
    if isinstance(indirizzo, (tuple, list)):
        indirizzo = indirizzo[0] if indirizzo else ""
    testo = str(indirizzo or "").strip().lower()
    if testo.startswith("[") and testo.endswith("]"):
        testo = testo[1:-1]
    try:
        ip = ipaddress.ip_address(testo)
    except ValueError:
        return testo
    if ip.version == 6 and ip.ipv4_mapped:
        return str(ip.ipv4_mapped)
    return str(ip)


def interpreta_indirizzo(testo):
    """Se `testo` e' un indirizzo o una rete da bandire, la sua forma
    canonica (vedi le forme nel docstring del modulo); altrimenti None."""
    testo = str(testo or "").strip().lower()
    if not testo:
        return None
    m = _IPV4_JOLLY.match(testo)
    if m:
        if any(p != "*" and int(p) > 255 for p in m.groups()):
            return None
        if "*" in testo:
            return testo
    try:
        rete = ipaddress.ip_network(testo, strict=False)
    except ValueError:
        return None
    if rete.version == 6 and rete.prefixlen == 128 and rete.network_address.ipv4_mapped:
        return str(rete.network_address.ipv4_mapped)
    if rete.prefixlen == rete.max_prefixlen:
        return str(rete.network_address)
    return str(rete)


def indirizzo_corrisponde(indirizzo, voce_ip):
    """Vero se l'indirizzo di una sessione rientra nella voce di ban."""
    ip_testo = normalizza_indirizzo(indirizzo)
    voce = interpreta_indirizzo(voce_ip)
    if not ip_testo or not voce:
        return False
    if "*" in voce:
        ottetti = ip_testo.split(".")
        if len(ottetti) != 4:
            return False
        return all(v == "*" or v == o for v, o in zip(voce.split("."), ottetti))
    try:
        ip = ipaddress.ip_address(ip_testo)
        return ip in ipaddress.ip_network(voce, strict=False)
    except (ValueError, TypeError):
        return False


def e_loopback(voce_ip):
    """Vero se la voce comprende un indirizzo locale (127.x, ::1)."""
    voce = interpreta_indirizzo(voce_ip)
    if not voce:
        return False
    if "*" in voce:
        return voce.split(".")[0] in ("127", "*")
    rete = ipaddress.ip_network(voce, strict=False)
    return any(rete.version == lo.version and rete.overlaps(lo) for lo in _LOOPBACK)


# ------------------------------------------------------------ nomi e voci


def normalizza_nome(nome):
    return str(nome or "").strip().lower()


def regex_compatibile(voce_ip):
    """La regex che Evennia si aspetta nel terzo campo della voce, per chi
    legge ancora la lista con il codice di Evennia: ancorata, e solo per
    gli IPv4 (per IPv6 e reti resta vuota, come per i ban per nome)."""
    if not voce_ip or "/" in voce_ip or ":" in voce_ip:
        return ""
    corpo = re.escape(voce_ip).replace(r"\*", "[0-9]{1,3}")
    return re.compile(rf"^{corpo}$")


def nuova_voce(nome="", indirizzo="", motivo=""):
    """Una voce di ban nel formato di Evennia."""
    nome = normalizza_nome(nome)
    indirizzo = (interpreta_indirizzo(indirizzo) or "") if indirizzo else ""
    regex = regex_compatibile(indirizzo) if indirizzo else ""
    return (nome, indirizzo, regex, time.ctime(), str(motivo or "").strip())


def interpreta_argomento(testo):
    """Divide l'argomento di BAN in (bersaglio, motivo).

    Il bersaglio e' la prima parola; il motivo e' il resto, dopo un ':' o
    un '=' facoltativi: `ban caio : motivo`, `ban caio = motivo`,
    `ban caio: motivo`, `ban 2001:db8::7 : motivo`. Un nome d'account non
    contiene ':' ne' '=' (Evennia accetta solo lettere, cifre e @.+-_),
    quindi `caio:motivo` attaccato si divide al primo dei due."""
    testo = str(testo or "").strip()
    if not testo:
        return "", ""
    parti = testo.split(None, 1)
    bersaglio = parti[0]
    resto = parti[1] if len(parti) > 1 else ""
    if interpreta_indirizzo(bersaglio) is None:
        m = re.match(r"^([^:=]+)[:=](.*)$", bersaglio)
        if m:
            bersaglio = m.group(1)
            resto = (m.group(2) + " " + resto).strip()
    elif bersaglio.endswith(":") and interpreta_indirizzo(bersaglio[:-1]) and not bersaglio.endswith("::"):
        bersaglio = bersaglio[:-1]
    resto = resto.strip()
    if resto[:1] in (":", "="):
        resto = resto[1:].strip()
    return bersaglio, resto


# ------------------------------------------------------------ elenco


def lista():
    from evennia.server.models import ServerConfig

    return list(ServerConfig.objects.conf("server_bans") or [])


def salva(voci):
    from evennia.server.models import ServerConfig

    ServerConfig.objects.conf("server_bans", list(voci))


def campi(voce):
    """(nome, indirizzo, data, motivo) di una voce, ripuliti."""
    nome, ip, _regex, data, motivo = (list(voce or ()) + [""] * 5)[:5]
    return normalizza_nome(nome), str(ip or "").strip().lower(), data, motivo


def e_bandito(nome=None, indirizzo=None, voci=None):
    """Vero se il nome d'account o l'indirizzo rientrano in un ban."""
    nome = normalizza_nome(nome)
    voci = lista() if voci is None else voci
    for voce in voci:
        b_nome, b_ip, _data, _motivo = campi(voce)
        if nome and b_nome and b_nome == nome:
            return True
        if indirizzo and b_ip and indirizzo_corrisponde(indirizzo, b_ip):
            return True
    return False


def gia_presente(nome="", indirizzo="", voci=None):
    nome = normalizza_nome(nome)
    indirizzo = interpreta_indirizzo(indirizzo) if indirizzo else ""
    for voce in lista() if voci is None else voci:
        b_nome, b_ip, _d, _m = campi(voce)
        if nome and b_nome == nome:
            return True
        if indirizzo and interpreta_indirizzo(b_ip) == indirizzo:
            return True
    return False


# ------------------------------------------------------------ sessioni


def sessione_bandita(session):
    """Vero se la sessione (account o indirizzo) e' bandita."""
    account = getattr(session, "account", None)
    nome = account.key if account else None
    return e_bandito(nome=nome, indirizzo=getattr(session, "address", None))


def disconnetti_banditi(motivo_log="ban"):
    """Chiude ogni sessione connessa che ricade in un ban. Ritorna il
    numero di sessioni chiuse. Va chiamata dopo ogni nuovo ban: il ban
    ferma gli accessi futuri, questa chiude quelli in corso."""
    import evennia
    from world.lingua import T

    voci = lista()
    chiuse = 0
    for session in list(evennia.SESSION_HANDLER.values()):
        account = getattr(session, "account", None)
        nome = account.key if account else None
        if account is not None and getattr(account, "is_superuser", False):
            continue
        if e_bandito(nome=nome, indirizzo=getattr(session, "address", None), voci=voci):
            session.msg(T("|rSei stato bandito da CthulhuMUD.|n", "|rYou have been banned from CthulhuMUD.|n"))
            evennia.SESSION_HANDLER.disconnect(session, motivo_log)
            chiuse += 1
    return chiuse
