# Incarichi della traduzione

Ogni incarico è una sottosessione con il suo ramo, cavato dal ramo `inglese`. Ogni file ha **un solo** incarico: si tocca solo ciò che è proprio. Il referente (la sessione principale) unisce i rami nel ramo `inglese`.

Restano al referente: `game/world/lingua.py`, `game/commands/cthulhu_lingua.py`, `game/commands/default_cmdsets.py`, `game/server/conf/serversession.py`, `TRADUZIONE.md`, `traduzione/glossario.md`, `traduzione/incarichi.md`, `strumenti/`.

## `magia`: Magia: incantesimi, cristalli focus, Yithiani, sottorazze, voodoo, effetti, culti e società

- `game/world/spells.py`
- `game/world/magic.py`
- `game/world/focus_crystal.py`
- `game/commands/cthulhu_focus_crystal.py`
- `game/world/popola_cristalli_focus.py`
- `game/world/yithian.py`
- `game/commands/cthulhu_yithian.py`
- `game/world/sottorazze.py`
- `game/commands/cthulhu_sottorazze.py`
- `game/commands/cthulhu_voodoo.py`
- `game/world/effetti.py`
- `game/commands/cthulhu_affects.py`
- `game/world/worship.py`
- `game/commands/cthulhu_worship.py`
- `game/world/societies.py`

## `personaggio`: Personaggio: abilità, professioni, razze, creazione, esperienza, remort, imprese, mosse speciali, missioni, sanità

- `game/world/skills.py`
- `game/world/professions_avanzate.py`
- `game/world/professions_newbie.py`
- `game/world/races.py`
- `game/world/chargen_menu.py`
- `game/world/personaggi_preimpostati.py`
- `game/world/esperienza.py`
- `game/world/remort.py`
- `game/commands/cthulhu_remort.py`
- `game/world/imprese.py`
- `game/commands/cthulhu_imprese.py`
- `game/world/mosse_speciali.py`
- `game/commands/cthulhu_mosse_speciali.py`
- `game/world/nomi_generazione.py`
- `game/world/generazione_casuale.py`
- `game/world/quest.py`
- `game/world/sanita.py`
- `game/commands/cthulhu_sanita.py`

## `comunicazione`: Comunicazione: social, canali, messaggi privati, nick, chat prima del login, gruppi, clan, notifiche ed eventi

- `game/world/socials.py`
- `game/world/socials_italiano.py`
- `game/commands/cthulhu_socials.py`
- `game/commands/cthulhu_channels.py`
- `game/commands/cthulhu_canali.py`
- `game/world/canali.py`
- `game/typeclasses/channels.py`
- `game/commands/cthulhu_comms.py`
- `game/commands/cthulhu_nick.py`
- `game/world/chat_pre_login.py`
- `game/world/gruppo.py`
- `game/commands/cthulhu_gruppo.py`
- `game/world/notifiche.py`
- `game/world/events.py`
- `game/commands/cthulhu_clan.py`

## `arkham`: Il mondo di Arkham: vie, edifici, scenografia, area dei principianti, NPC di ambientazione, terapeuti, alberghi, porte, luce

- `game/world/rooms_arkham.py`
- `game/world/rooms_arkham_edifici.py`
- `game/world/arkham_catalog.py`
- `game/world/popola_scenografia_arkham.py`
- `game/world/popola_scenografia.py`
- `game/world/scenografia.py`
- `game/commands/cthulhu_scenografia.py`
- `game/world/rooms_newbie.py`
- `game/world/rooms_bounty_office.py`
- `game/world/npcs_newbie.py`
- `game/world/popola_npc_ambientazione.py`
- `game/world/popola_terapeuti.py`
- `game/world/popola_alberghi.py`
- `game/world/porte.py`
- `game/commands/cthulhu_porte.py`
- `game/world/illuminazione.py`
- `game/commands/cthulhu_illuminazione.py`

## `altri_mondi`: Gli altri mondi: Cairo, Dreamlands (Ulthar, Zoog), hub alieni, sottomarino, mostri, ripopolamento, seguaci, sogno

- `game/world/rooms_cairo.py`
- `game/world/rooms_ulthar.py`
- `game/world/rooms_zoogvillage.py`
- `game/world/rooms_dreamlands_overworld.py`
- `game/world/rooms_hub_alieni.py`
- `game/world/rooms_submarine.py`
- `game/world/popola_hub_alieni.py`
- `game/world/popola_scenografia_cairo.py`
- `game/world/popola_scenografia_zoog.py`
- `game/world/popola_npc_ambientazione_cairo.py`
- `game/world/popola_npc_ambientazione_zoog.py`
- `game/world/mostri.py`
- `game/world/popola_mostri.py`
- `game/world/mostri_movimento.py`
- `game/world/repop.py`
- `game/world/dreamlands.py`
- `game/commands/cthulhu_dream.py`
- `game/world/seguaci.py`
- `game/commands/cthulhu_seguaci.py`

## `economia`: Economia e oggetti: negozi, prototipi, equipaggiamento, munizioni, forgiatura, valute, banca, locande, armadietti, fame e sete

- `game/world/popola_negozi.py`
- `game/world/popola_negozi_generici.py`
- `game/world/popola_negozi_cibo.py`
- `game/world/popola_negozi_cairo.py`
- `game/world/popola_negozi_zoog.py`
- `game/world/popola_negozi_abbigliamento.py`
- `game/world/espandi_inventari_negozi.py`
- `game/world/prototypes.py`
- `game/world/equipment.py`
- `game/commands/cthulhu_equip.py`
- `game/world/munizioni.py`
- `game/world/forgiatura.py`
- `game/world/popola_forgiatura.py`
- `game/commands/cthulhu_forgiatura.py`
- `game/world/economia.py`
- `game/world/valute.py`
- `game/world/banca.py`
- `game/commands/cthulhu_bank.py`
- `game/commands/cthulhu_money.py`
- `game/commands/cthulhu_shop.py`
- `game/commands/cthulhu_inn.py`
- `game/commands/cthulhu_locker.py`
- `game/world/sopravvivenza.py`
- `game/commands/cthulhu_sopravvivenza.py`

## `sistema`: Sistema e comandi di base: comandi generali, combattimento, PK, typeclass, posizione, tempo, account, login, aiuto, prontuario, GMCP

- `game/commands/cthulhu.py`
- `game/world/combat.py`
- `game/world/pk.py`
- `game/commands/cthulhu_pk.py`
- `game/typeclasses/living.py`
- `game/typeclasses/characters.py`
- `game/typeclasses/npcs.py`
- `game/typeclasses/scripts.py`
- `game/typeclasses/objects.py`
- `game/typeclasses/rooms.py`
- `game/typeclasses/exits.py`
- `game/typeclasses/accounts.py`
- `game/world/posizione.py`
- `game/commands/cthulhu_posizione.py`
- `game/world/tempo.py`
- `game/commands/cthulhu_tempo.py`
- `game/commands/cthulhu_account.py`
- `game/commands/cthulhu_unloggedin.py`
- `game/commands/cthulhu_help.py`
- `game/world/help_entries.py`
- `game/commands/cthulhu_prontuario.py`
- `game/world/comandi_italiano.py`
- `game/world/gmcp.py`
- `game/world/colori.py`
- `game/server/conf/cmdparser.py`
- `game/server/conf/at_search.py`
- `game/server/conf/lockfuncs.py`
- `game/server/conf/inlinefuncs.py`
- `game/server/conf/inputfuncs.py`
- `game/server/conf/connection_screens.py`
- `game/commands/command.py`

## `staff`: Staff e costruzione: comandi da builder e da amministratore, COSTRUISCIMONDO, avvio del server

- `game/commands/cthulhu_building_advanced.py`
- `game/commands/cthulhu_building.py`
- `game/commands/cthulhu_staff.py`
- `game/commands/cthulhu_admin.py`
- `game/world/staff.py`
- `game/server/conf/at_server_startstop.py`
- `game/server/conf/at_initial_setup.py`
- `game/world/costruisci_mondo.py`

In `costruisci_mondo.py` si traducono i testi, non si cambiano le liste delle fasi né `allinea_lingua()`.

## `web`: sito, client web, pacchetto Mudlet, MSSP, documentazione

- `game/web/` (template del sito, client web, statici), con la scelta della lingua nel sito e il passaggio della lingua al client web
- `game/server/conf/settings.py` (solo ciò che serve al sito bilingue: middleware, lingue), `game/server/conf/mssp.py`, `game/server/conf/web_plugins.py`
- `client/mudlet/` (pacchetto Mudlet)
- `game/locale/` (traduzioni gettext di Evennia, se servono ritocchi)
- `README.en.md` (nuovo: il README in inglese) e la sezione "Two languages" del README
- i collegamenti del sito al Codex inglese (`codex_cthulhumud_en.pdf`, prodotto dagli incarichi `codex-*`)

## `codex-a`: il Codex in inglese, prima parte

- `codex/en/capitoli/00_introduction.md` … `04_combat.md`, tradotti da `codex/capitoli/00`–`04`
- `codex/en/frontespizio.html`, `codex/en/build.sh` (produce `codex/codex_cthulhumud_en.pdf` e la copia in `game/web/static/website/codex/`)

## `codex-b`: il Codex in inglese, seconda parte

- `codex/en/capitoli/05_…` … `08_…`, tradotti da `codex/capitoli/05`–`08`
- la compilazione del PDF la fa `codex-a`: `codex-b` consegna solo i capitoli
