# Economy, Societies and Groups

This chapter covers everything to do with money (the five currencies, banks, shops), equipment (forging, repairs, lockers) and the ways characters band together: societies/clans, fighting groups and tamed followers.

As in the rest of this Codex, every section draws an explicit line between what is **confirmed by the original source** (cthulhumud.com) and what is instead a **design choice of the port**: a distinction that the source code makes systematically in its module comments, and that is faithfully reported here.

## 1. The five currencies

The original source (`helps/money.txt`, whose text is an exact alias of `dollars.txt`, `gold.txt`, `crowns.txt`, `copper.txt` and `yuggos.txt`: they are one and the same page, reachable under five different names) leaves no room for doubt: CthulhuMUD does not have a single currency but five, each native to a particular region of the world:

> "DOLLARS are used in most areas of the Waking World, GOLD is used in certain civilized areas of the Dreamlands (such as Ulthar), CROWNS are used almost exclusively in the city of Dylath-Leen, COPPER is used in many non-human areas, and YUGGOS are used in areas controlled by the Mi-Go."

| Currency | Internal name (`db.*`) | Region according to the source |
|---|---|---|
| Dollars | `db.dollari` | Most of the Waking World (e.g. Arkham) |
| Gold | `db.gold` | Civilized areas of the Dreamlands (e.g. Ulthar) |
| Crowns | `db.corone` | Almost exclusively Dylath-Leen |
| Copper | `db.rame` | Many non-human areas |
| Yuggos | `db.yuggos` | Areas controlled by the Mi-Go |

**An important implementation note (stated in the code, `world/valute.py`):** Gold (`db.gold`) had existed throughout the code since the earliest stages of the port as the one universal currency, used by shops, the bank, bounties, clan dues and some 27 other places in the code. Rather than rewriting all of them from scratch (a high risk of regressions for a comparatively small benefit), the design choice was this: Gold remains the source's "gold" currency, unchanged in all of its existing uses; the other four currencies (Dollars, Crowns, Copper, Yuggos) were added as new, separate fields on the character, which can really be owned, displayed and exchanged at the bank, but **are not yet required for purchases in shops**, which all still accept Gold. Making the local currency truly necessary in every shop already built would have demanded a disproportionate content migration (every point of sale in Arkham, Cairo and the Zoog Village), not justified by a gap-closing audit.

### Mapping areas to their local currency

No source gives an exhaustive area-by-area list: only the five general examples above, plus the explicit example "DOLLARS in Arkham, GOLD in Ulthar, CROWNS in Dylath-Leen". The port **extends this mapping by declared analogy** to the other areas already built:

| Currency | Associated areas/tags (design choice by analogy) |
|---|---|
| Dollars (default) | Arkham (streets/buildings), Cairo, and any area not otherwise classified |
| Gold | Ulthar (the Temple), the Dreamlands in general |
| Crowns | The Dylath-Leen Youth Reformatory |
| Copper | Y'ha-nthlei, the Zoog Village, the Great Library of the Yithians (non-human areas) |
| Yuggos | The Mi-Go Mothership, the Training Facility on Yuggoth |

The general default currency, when no area tag matches, is **Dollars** ("most areas of the Waking World").

### MONEY / WORTH

Confirmed by the source: the character sheet (`score`) shows **only** the default currency of the area you are currently in, and this display changes as you travel, but **that does not change how much money you actually have**, only what is shown. To see your complete holdings in all five currencies, use:

```
money
worth
```

(they are aliases of the same command). The output always lists all five currencies with their balances, wherever you happen to be.

A detail confirmed by the source and faithfully reproduced: **you never lose money when you die**. The money stays with the character, not on the corpse, precisely so that you can buy new equipment if your corpse cannot be recovered.

### Where gold comes from

Until 16 December 2026 gold entered the game only through the Bounty Office missions: a new character had 0 gold and for the first few hours could not buy food, weapons or a room (audit of 15 December 2026, ECO-17). Now, as a design decision:

- **Starting purse**: every character is born with **50 gold** (`ORO_INIZIALE`, `typeclasses/characters.py`). Since 17 December 2026 it also applies to characters born earlier (the user's decision): a COSTRUISCIMONDO phase (`dai_oro_iniziale_mancante`) gives the 50 gold, once only, to whoever never received it, and marks them (`db.oro_iniziale_dato`, which creation sets on every new character); whoever was born after 16 December at 17:18 UTC, when the allowance went live, already had it and is only marked.
- **Monster gold**: every bestiary monster killed by a character (or by one of their followers or summoned creatures) leaves between **1 and 3 gold per level** of the monster (`ORO_MOSTRO_MIN_PER_LIVELLO`, `ORO_MOSTRO_MAX_PER_LIVELLO`, `world/mostri.py`): a level 8 ghoul leaves 8-24, a level 25 shoggoth leaves 25-75. With **AUTOGOLD** on, the gold goes straight into the killer's purse (shared with the group members present, if **AUTOSPLIT** is on too); without it, it stays in the corpse as gold coins to pick up with `get gold corpse` (the coins turn into gold in your purse as soon as you take them). Setting NPCs, mission fugitives and summoned creatures leave no gold.
- The old sources of income remain: missions (20-60 gold), `mission buy gold` (50 gold for 8 Fame), bounties, bank interest.

## 2. Banks

### Deposits and withdrawals

Banks (buildings tagged as such in Arkham) let you keep your Gold safe. The commands are:

```
deposit <amount>
withdraw <amount>
balance
```

They only work when you are physically inside a bank. The deposited balance is kept separate from the Gold you carry (`Character.db.banca` versus `Character.db.gold`).

**A note on the source**: the basic banking system (deposits and withdrawals) **is not documented in any of the original sources found** while scanning the site. It is a nearly universal convention in Diku-derived MUDs, justified here in narrative terms too by the fact that the Steal skill already exists in the game: Gold in the bank is safe from theft by other players, unlike the Gold you carry around (it does not, however, protect you from death, because, as noted above, you never lose money when you die, whether it is in the bank or not).

It is worth noting, though, that the page `helps/bank.txt` really does exist and confirms that banks exist in general, with a syntax slightly different from the one implemented: `BANK BALANCE`, `BANK DEPOSIT <amount> <currency>`, `BANK WITHDRAW <amount> <currency>`, `BANK CHANGE <amount> <old currency> <new currency>`, a single umbrella `BANK` command with subcommands. The port opts instead for **separate commands** (`deposit`/`withdraw`/`balance`/`exchange`), a design choice more idiomatic for Evennia's command interface, while keeping the semantics described by the source intact.

### The interest rate

> "Money that is deposited in a bank will earn 1% interest per game-month that passes." (`helps/bank.txt`)

The 1% monthly rate applied in the game is **confirmed EXACTLY by the source** (not an arbitrary design choice, as was initially assumed during development: the exhaustive scan of the site confirmed it word for word). Since the port has no game calendar structured into months, "a month" has been translated into an arbitrary span of real time, one real day: an **explicit design choice, and admittedly an easy one to recalibrate** in the future. Interest is applied automatically to every character with Gold on deposit, by a persistent server-side script.

With one credit a day, 1% compounded made an account grow 36-fold in a year, and the minimum of 1 gold paid 100% a day to anyone with 1 gold in the bank. Since 16 December 2026 (audit of 15 December, ECO-18) three limits apply, as design choices (`world/banca.py`):

- **no minimum**: interest is 1% rounded down, so below 100 gold nothing accrues;
- **at most 10 gold a day** (`INTERESSE_MASSIMO_GIORNALIERO`), whatever the balance;
- **no interest for anyone who has not logged in for more than 30 days** (`GIORNI_INATTIVITA_SENZA_INTERESSI`; what counts is the last login of the account that plays the character).

### EXCHANGE (currency exchange)

```
exchange <amount> <from_currency> <to_currency>
```

Example: `exchange 50 dollars gold`. It only works in a bank.

The source confirms the mechanism but not the numbers:

> "You can change one currency to another at a bank, but not all banks accept all forms of currency, and the exact exchange rate will vary from location to location."

Here the port applies two declared simplifications:

- **Exchange rate**: a single 1:1 rate for every pair of currencies, rather than inventing different rates without any hint from the source as to which ones should be more or less favorable.
- **Accepted currencies**: the source explicitly states that not every bank accepts every form of currency ("not all banks accept all forms of currency"). For simplicity, **every bank built so far in the port accepts all five currencies**, so the per-bank restriction foreseen by the original is not yet modeled.

## 3. Shops

A "merchant" in the port is simply a civilian NPC (not hostile, does not teach skills) with a `db.negozio` attribute: a list of entries `{key, name, price, description, ...}`. The source describes a much richer shop system (`helps/list.txt`/`buy.txt`/`sell.txt`, a single shared group of commands):

> "There are dozens of shops scattered all over the world [...] The HOURS command will show you when the shop is open. The LIST command will display the items [...] The APPRAISE command will give you detailed information [...] The BUY command will purchase a particular item [...] The SELL command can be used by a player to sell an item to the shop."

### LIST / BUY / SELL

```
list          — shows the goods for sale from the merchant in the room, with their price in Gold
buy <key>     — buys an item (you must have enough Gold)
sell <item>   — sells an item to the merchant, for half its original value
```

`SELL` only works with items that carry an assigned value attribute (`db.valore`), normally the ones bought from a merchant: it is not a general appraisal system for any item found in the world.

**Elements of the source not yet implemented** (declared gaps, not hidden ones): `APPRAISE` (detailed information on an item, at a cost of 1/10 of its price), the `HAGGLE` skill for bargaining over prices, `RESTRING` (shops as the only place where items can be renamed/redescribed), and the `#.`/`#*` modifiers for buying several items at once, or a specific one among duplicates with the same name.

Every purchased item inherits `db.valore = price`, so that `SELL` can buy it back at half price without having to consult the specific stock of the merchant it came from: a classic MUD convention that will also work with any future monster loot. If the shop entry includes equipment fields (`slot`, `tipo_arma`, `dado_min/max`, `bonus_danno`, `classe_armatura`, `livello`, `materiale_forgiatura`, etc.) or food fields (`cibo`, `bevanda`), these are copied onto the created item; otherwise it remains a purely decorative item.

**Size of the current catalog**: 47 merchants in all: 35/35 in Arkham (food, clothing, general stores), 6/7 in Cairo (only the Anubis Hotel is missing, deliberately left out: it is a hotel, a lodging mechanic distinct from buying and selling), 6/6 in the Zoog Village, plus Maro, the blacksmith of Ulthar, built separately for Forging. The exact number of items per shop (up to 7) has no specific confirmation in the source: it is a design choice.

### Opening hours (HOURS)

Confirmed by the source as a real mechanic, not mere color:

> "The HOURS command will show you when the shop is open."

The port reuses Evennia's native game clock (governed by `TIME_FACTOR`, which scales 3600 game seconds into 75 real seconds) instead of building a separate system. The hours of the individual Arkham shops (strings such as "9am-9pm", "8pm-4am", "Always Open") come from the official catalog of Arkham locations and are attached to the **room**, not to the merchant. `LIST`/`BUY`/`SELL` now check the hours and refuse to trade when the shop is closed, telling you to use `HOURS` to find out when it reopens; `HOURS` itself is always available.

The shops of Cairo and the Zoog Village **never had any hours in the documentation collected**: they therefore remain always open (no constraint set), avowedly out of honesty about the missing data, rather than an arbitrary invention of fictitious hours.

## 4. Forging and equipment

### FORGE, FIX, REFIT

The Forging skill and its commands are confirmed **verbatim** by the source (`guides_forging.txt`, `helps/forging.txt`):

> "You must be holding the raw material you wish to use, and you must be standing in a room that contains an anvil or a forge... Using the FORGE command costs 200 movement points... FIX... costs 80 movement points... REFIT... costs 100 movement points."

| Command | Cost (movement) | Effect |
|---|---|---|
| `forge <type> [level] [with <material>]` | 200 | Creates a weapon or piece of armor from the raw material you are holding |
| `fix <item>` | 80 | Partially repairs a damaged item, at the risk of breaking it |
| `refit <item> <level>` | 100 | Adjusts the minimum level the item requires, at the risk of breaking it |

Points confirmed by the source:

- **No gold is needed**: you use up the raw material you are holding, not money, unlike an earlier `CmdRepair` command (since removed) that charged Gold and was judged **unfaithful to the source** during the audit, once the original page had been read in full.
- You need an anvil or a forge in the room (e.g. a blacksmith's workshop: the source explicitly mentions Maro in Ulthar, who is also present in the port, as well as Chorl's Forge in the Zoog Village).
- `FORGE` cannot create an item of a higher level than your own; the quality depends on level, material quality and your Forging rating.
- `FIX` risks breaking the item instead of repairing it; the risk goes down as your Forging rating goes up.
- `REFIT` carries the same kind of risk, for resizing the item to a different level.

Two rules of the port (audit of 15 December 2026, ECO-19): if you carry different materials, `FORGE` (and `GUNSMITH`) uses the **least valuable** one and says so; to use another one add `with <material>` (in Italian `con <materiale>`), for example `forge sword 5 with mithril`. `REFIT` will not take an item beyond **your own level plus 10** (`MARGINE_LIVELLO_REFIT`): before, it accepted any number, and the item became unusable.

Not specified by the source (explicit design choices): the exact numerical formulas for the resulting damage/armor class, the precise success/breakage percentages, the exact types of raw material available (crystal, gold, diamond, mithril, in increasing "quality") and their value in shops.

### GUNSMITH and RELOAD (firearms)

Confirmed by the source (`helps/forging.txt` for GUNSMITH, `helps/reload.txt` for RELOAD):

> "The GUNSMITH command is used to create guns and ammunition [...] GUNSMITH AMMO <caliber>" — "RELOAD [...] perform the REMOVE and WIELD actions necessary to load and/or clean a gun weapon [...] If a character has a clip of the wrong size, this command will only partially load the weapon."

```
gunsmith <type> <caliber> [level]   — builds a firearm (200 movement)
gunsmith ammo <caliber>             — makes a clip of ammunition (120 movement)
reload                              — loads the wielded weapon with a compatible clip from your inventory
```

Making ammunition requires, besides Forging, the **Explosives** and **Chemistry** skills (confirmed by the source), and raw material to work with, such as gunpowder. `RELOAD` automatically searches your inventory for a clip of the same caliber as the wielded weapon; if the clip holds fewer rounds than the remaining capacity, the reload is only partial: a detail confirmed word for word by the source.

Not specified by the source (explicit design choices): the actual calibers available (`.22`, `.38`, `.45`, `9mm`, `12 gauge`), the clip capacity for each type of weapon, the number of rounds produced per `GUNSMITH AMMO` attempt, and above all **the fact that firearms really do run out of rounds in combat**: the source only describes making and reloading, not whether and how ammunition runs out during a fight. The port chose to make it a real constraint, since otherwise `GUNSMITH`/`RELOAD` would be pure set dressing with no mechanical impact.

### Equipment: WEAR, WIELD, REMOVE, EQUIPMENT

```
wear <item>      — wear armor, shields, amulets, etc.
wield <item>     — wield a weapon
remove <item>    — take off something you are wearing or wielding
equipment / eq   — show everything you are wearing/wielding, by slot
```

Confirmed by the source: `WEAR` and `WIELD` are separate commands; effectiveness in combat depends on the **skill tied to the type of weapon wielded** ("it doesn't matter which weapon you prefer, as long as you're good at whichever one you're carrying"), not on the weapon itself; items have a maximum usable level of up to 10 levels above your own, which can be extended with "talent raising items" (items that temporarily raise your effective level); equipment wears out and must be repaired.

An item being worn or wielded that **leaves the character** (through `DROP`, `GIVE`, a theft, a container, or at death when it ends up in the corpse) automatically stops being worn, exactly as with `REMOVE`. Until the full audit this did not happen: a breastplate left on the ground still counted toward the armor class of whoever had left it, and a sword handed to a companion stayed wielded by the giver as well: one weapon for two players.

Not specified by the source (explicit design choices): the exact slot for each type of item (in the port: weapon, shield, head, body, hands, legs, feet, amulet, a reasonable subset of the 20+ slots typical of many Diku-derived MUDs), and the precise numerical formulas for damage, armor class and wear.

### Wear and tear in combat

Every hit that lands in combat uses up a little of the condition (`db.condizione`, 0–100) of the attacker's weapon and of **all** the pieces worn by the defender, by a small random amount per hit. An item whose condition reaches 0 breaks (with an announcement in the room) and stays equipped but **no longer gives any bonus** (neither damage nor armor class) until it is repaired with `FIX`. A successful escape (`FLEE`) can also damage a random piece of the equipment you are wearing: a detail confirmed by the source (`helps/flee.txt`: "a small loss of experience and/or some minor damage to your equipment").

## 5. Lockers

```
locker
locker store <item>
locker retrieve <item>
```

An inexpensive locker, with a maximum capacity of 20 items, for keeping a spare set safe: useful above all in case the equipment you are wearing is lost at death. Stored items are moved out of the game world and tracked on the character, and can be retrieved at any time with `retrieve` (there is no need to return to a specific place).

**A declared simplification compared to the original**: in the source, lockers were physical objects in specific places in the world, opened with a key you had to buy. In the port the locker is instead **personal and available anywhere**: an abstract "storage", on the same model as the bank for money, with no physical location and no key item, in order to stay within the limited scope of the milestone that introduced it.

## 6. Societies and Clans

### What the source says

The exhaustive scan of the site (`societies_list.txt`, `societies_newclans.txt`, `societies_upgrades.txt`, `helps/societies.txt`) confirms that in the original, clans **were not a self-service system for players at all**. Founding one required:

- being at least **HERO** level;
- having two co-founders (at least one of them of **INVESTIGATOR** level);
- having **500,000 Gold** at your disposal;
- and above all obtaining the **manual approval of the Immortal staff**, through a request on the in-game board or by email.

Society "upgrades" too (extra rooms, doors, guards and other clan NPCs, all listed with a detailed price list in `societies_upgrades.txt`) were purchases mediated by the staff, not a self-service shop in the game.

**This is why the port does NOT implement** a command to "found your own clan", nor a self-service upgrade shop: doing so would have been **unfaithful to the source**, not merely a gap to fill. What has been implemented instead is everything that is genuinely playable without staff intervention: membership, role/rank, browsing the list of societies.

The source explicitly lists six public clans (there are also "dozens" of smaller, secret clans that were never made public; the port does not invent names for those):

| Society | "Lore" leader in the source |
|---|---|
| Arkham Masonic Lodge | none (inactive) |
| Cabal Du Quixotic | Wod |
| Esoteric Order of Dagon | none (inactive) |
| Renders of the Veil | Aemilia |
| Ulthar Arcanuum | Thistle |
| Warriors of Light | none (inactive) |

### The CLAN command

```
clan                                    — shows your memberships and ranks
clan list                               — list of the known public societies
clan info <society>                     — description and leader of a society
clan members <society>                  — list of members with their rank
clan research <character>               — which societies a character belongs to
clan tell <society> <message>           — message to all online members of the society
clan invite <character> <society>       — requires council rank or higher
clan join <society>                     — accepts an invitation you received
clan promote <character> <society>      — requires leader rank (up to council member)
clan demote <character> <society>       — requires leader rank
clan expel <character> <society>        — requires leader rank
clan handover <character> <society>     — the leader hands leadership to another member
clan leave <society>                    — leaves the society, or declines an invitation
```

The ranks, confirmed by the source as bitflags, are: **invited** (1), **member** (2), **council** (4), **leader** (8). `demote` on a member at the lowest rank expels them outright (the same effect as `expel`, which in the source was originally available only as a side effect of repeated `demote`; in the port it has been added as a direct action).

Rules of clan government (audit of 15 December 2026, ECO-8): an **invitation** gives no rank until the invited character accepts it with `clan join` (and declines it with `clan leave`); promotion goes at most up to **council member**, and leadership passes only with `clan handover`, which makes the old leader a council member: a clan has a single leader. Nobody can demote or expel someone of equal or higher rank, nor themselves (to leave there is `clan leave`), and the leader cannot leave the society while it has other members: hand over leadership first. A command without the society name no longer acts on the first one in the list.

An important detail **confirmed by the source**: a character can belong to **several societies at once** ("SOCIETY INFO will show you a list of the societies you are currently in", in the plural). In the port this is modeled with a `{society: rank}` dictionary per character, not a single clan/rank field.

**Elements of the source deliberately not implemented** (declared, not forgotten): the whole suite of clan governance and economy mentioned on the same source page: `SOCIETY POLITICS`, `REVOLT`, `CHALLENGE`, `VOTE`, `LAW`, `BANK`, `TAX`, `FOE`/`PARDON`, `AUTH`, `SIGN`, `SUBSCRIBE`, `RESET`, `TEST`, `CLEANUP`. Building even a credible subset of elections, taxes and diplomacy between clans would be a system in its own right, as big as the whole rest of this module. Likewise, `SOCIETY LIST <group>` (thematic categories of clans) is not implemented: no source provides a taxonomy of the six public clans, and inventing one would be arbitrary.

## 7. Groups

### What the source says

`helps/follow.txt` is the single page shared by `FOLLOW`/`GROUP`/`NOFOLLOW`, and it is very detailed:

> "The FOLLOW command will force your character to tag along behind another character [...] To stop following someone else, simply FOLLOW yourself. The GROUP command forms a single fighting group with a player who is following you. Characters who fight in a group fight combine their various strengths into a more powerful fighting force, share the experience from killing, and may communicate with each other with the GTELL command. The SPLIT command divides up any money that is taken from dead monsters amongst your group, but you can set this action to occur automatically with the AUTOSPLIT option. **If one member of the group is attacked, all the members of the group will automatically join the fight (assuming that the characters have the AUTOASSIST option toggled).** The GROUP command will also boot a character out of your group, or they can leave voluntarily by using the FOLLOW command [...] the NOFOLLOW command will stop someone who currently follows you from following you and prevent you from getting new followers."

### Commands

```
follow <character>      — follow another character from room to room
follow me               — stop following whoever you are following
nofollow                — toggle whether you accept new followers; also dismisses your current followers
nofollow <character>    — send away just that one follower, without flipping the toggle
group                   — show who is in your group (with HP/Mana)
group <character>       — add to the group someone already following you, or expel them if already a member
gtell <message>         — talk to the whole group
split                   — share your current gold with the group members in the room
autosplit               — toggle automatic splitting
autoassist              — toggle automatically assisting your group members
```

Only the group **leader** (the one with other members under them) can add or expel members with `group <character>`; a member can always leave voluntarily by no longer following (`follow me`).

Only **walking** is followed: the follower must be in the same starting room, connected, out of combat, awake and standing, and the two rooms must be joined by an open exit. Death, recall, dreaming, teleporting and staff `GOTO` no longer drag followers along (since 16 December 2026: before, they took them anywhere, and even put disconnected characters back into the world as lifeless bodies).

### AUTOASSIST

Confirmed literally by the source: if a group member is attacked, all the other members in the same room with `AUTOASSIST` turned on automatically join the fight against the attacker.

### Sharing experience

Confirmed **qualitatively** by the source ("share the experience from killing"), but without a precise formula: the port splits the experience in equal shares among all the group members present in the same room (killer included). The amount to split is what the **strongest member** present would earn: until 15 December 2026 it was the one who struck the final blow, and with a level 0 companion finishing the monster a level 100 character took ten times the experience due. The splitting formula is an explicit design choice; the only thing the source confirms is the principle of sharing itself.

### Group combat bonus

The source states that characters in a group "combine their various strengths into a more powerful fighting force", but gives no formula. The port turns this into a small to-hit bonus (+2) for every other living group member in the same room: a declared design choice.

### SPLIT/AUTOSPLIT

The source describes `SPLIT`/`AUTOSPLIT` as dividing "money that is taken from dead monsters". `SPLIT` divides the gold **currently carried by the caller** among the group members in the room. Since 16 December 2026 monsters really leave gold (see "Where gold comes from", §1): with `AUTOGOLD` and `AUTOSPLIT` on, the gold of a slain monster is split on its own, in equal shares, among the group members present (the remainder goes to the killer).

## 8. Followers and Taming

### TAME

Confirmed by the source (`helps/tame.txt`):

> "This skill enables a character to attempt to control a creature. If successful, the creature will act as if charmed and follow the character as a pet. **Sentient NPCs, undead NPCs, and NPCs with even a small amount of natural intelligence cannot be controlled with this skill.** [...] REQUIRES: 200 movement points."

```
tame <target>
```

In the port's bestiary, **all** creatures (ghouls, cultists, Deep Ones, mummies, Hounds of Tindalos, Byakhee, Shoggoths, Gugs, Moon-beasts, drowned sailors, etc.) are sentient or undead horrors of the Mythos: by definition none of them can be tamed, consistently with the source. `TAME` only works on the few "animal-like" setting NPCs found in the world (e.g. "a huge rat"), with no aggression and no subrace. The attempt costs 200 movement (the exact value confirmed by the source) and has a chance of success tied to your rating in the Tame skill.

### RECRUIT

Confirmed by the source (`helps/recruit.txt`) as a **purely passive** skill:

> "There is no special command to use and no specific way to turn this skill off or on. It works automatically. The higher your rating in this skill, the better your odds of randomly acquiring followers as you travel around the world."

In the port it is hooked to entering a new room: every time a character with this skill enters a room, there is a chance (tied to the rating) of spontaneously attracting a new follower chosen from a short list of setting figures (a stray dog, a beggar, a half-wild cat, an aimless sailor).

### ORDER

Confirmed by the source (`helps/order.txt`):

> "This command enables a player to force one or all of their charmed followers (including pets) to perform a specific command [...] you are responsible for the actions of your followers."

```
order <follower> <command>
order all <command>
```

The command is simply passed on to the follower, who carries it out as if they had typed it themselves: there is no extra restriction on which commands can be ordered, consistent with the fact that the source itself places the responsibility for the followers' actions on the player, not on a system filter.

Followers (whether tamed with `TAME` or gained through `RECRUIT`) automatically follow their master from one room to the next, in a way similar to (but distinct in the data model from) player characters using `FOLLOW`.
