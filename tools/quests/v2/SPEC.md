# Quest book v2: writer spec

You are writing part of a Korean FTB Quests book for a friends-only Minecraft server (1.21.1 NeoForge, ~5-10 Korean players, runs about a year, the owner will be away so the book must guide players without an admin). The previous book was rejected as a boring item checklist. Quality bar: every quest should feel like a goal with a reason, give real guidance, and lead somewhere.

## Decisions already made by the owner
- Voice: **neutral, plain guide** (no story narrator, no letters). Plain factual sentences only: no jokes, puns, praise, exaggeration, sentimental or "cringey" lines (e.g. "당신의 여정이 시작됩니다", "서버의 살림을 담습니다", "~의 기록입니다"). The owner removed 381 such lines in December 2026; do not add new ones.
- Korean style: **합쇼체** everywhere (~입니다/~합니다/~하세요). Never 해요체 or 반말. Every sentence ends properly; no noun-only fragments like "시민 50명.".
- Never use the middle dot character (·). Use commas or "와/과" instead.
- Progress is **per player** (FTB default). "Community" goals must be worded as optional server projects.

## Format
Write a Python file `book_<letter>.py` in this folder that defines `CHAPTERS = [chapter(...), ...]` using `from dsl import Q, chapter` (read dsl.py for the exact specs). Run `python check_book.py book_<letter>.py` from this folder until there are 0 PROBLEMs; read the WARNs and fix the real ones. Do not edit any other quest-tool file (dsl.py, gen2.py, check_book.py, other book_*.py). Changing pack/pack.json and running tools/pack.py build afterwards is part of the release procedure in server/IRIS_PROMPT.md.

## Reference data (read, do not edit)
- `live_quests.txt`: the 70 quests already live on the server. Every live quest listed for your chapters MUST appear exactly once via `live="ID"` (keep the ID; you write a new title/subtitle/description, position and deps; its tasks/rewards stay as they are; you may add `extra_rewards=[...]`).
- `../reg.json`: every item/block (with official ko_kr names where they exist), entity, structure, biome, dimension and advancement id in the pack. Use `python ../find.py <ns[:substr]> [item|entity|structure|biome]` to search, or load reg.json in Python (key "advancement" is a list).
- Mod jars (for checking mechanics before you claim them): the live server's `E:\cosmos-server\mods\` on mainpc (client-only mods are listed in pack/mods.json; download one from its source if you need to inspect it). Note: reg.json is a registry dump that misses vanilla ids and some block items; for those, check the jars. Lang files (assets/<ns>/lang/en_us.json, ko_kr.json), advancement JSONs (data/<ns>/advancement/...), recipes. If you are not sure a mechanic works the way you describe, check the data or write the description more generally. Wrong instructions are worse than vague ones.
- Use official Korean item names (ko_kr in reg.json) in text so players can find them in JEI. If an item has no Korean name, write the English name.

## Writing rules
- Title: short (2-8 characters ideal). Subtitle (`sub`): one plain line with a location or fact hint, e.g. "얼음 황무지의 버려진 요새". No puns. Most quests should have one.
- Rules text must match the server's current rules (death penalty, coins, shop, skill trees, pre-generation) as listed under "Useful verified facts" below. If a rule changes, fix every quest that mentions it.
- Do not change existing official Korean translations of item names; use them as they are. If one looks wrong, report it instead.
- Description: 2-4 sentences for normal quests (about 80-250 Korean characters), up to 6 for chapter payoffs. Each contains: (1) why it matters / hook, (2) concrete how/where (where it spawns, how it's made, JEI hint: 아이템 위에서 R=레시피, U=용도), (3) danger or tip when relevant, (4) what it leads to. Never just "X를 얻으세요".
- Colour codes: at most 1-2 highlights per quest (&e item, &c danger, &a good, &b mod name), always closed with &r.
- Boss quests: say where it is / how to summon it, recommended gear and party size, and one tactic. Only state tactics you can support from the mod's data or that are generic and safe.
- Do not promise things the server doesn't have (no admin help, no backups promises, no commands players can't run).

## Task rules
- Prefer goals over item checks: structures to find, bosses to beat, advancements that mark real milestones, stats (distance walked, fish caught, animals bred), observation ("scout the dragon before fighting"), multi-task "projects" (one quest = one outcome with 2-4 tasks).
- Item tasks are fine for crafting milestones, but group related items into one project quest instead of one quest per item.
- `check` only for pure info pages (tips, no or tiny reward) and at most one labelled server project per chapter. Never "do X then tick it yourself" for things a task can detect.
- `give:` (consumed) only for deliveries/bounties.
- Kill credit goes to the player who lands the last hit, and advancements are per player, but FTB Quests progress is per team: in a party (FTB team) one member's kill or advancement completes the task for the whole party (checked in the FTB Quests 2101.1.39 jar, December 2026). Without a party each player must do it. Mention this only when relevant, e.g. "처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)에게 인정됩니다".

## Structure rules
- Each chapter: an entry quest (no deps, often size 1.5 hexagon), a spine (main line, left to right on y=0, x spacing 2), side branches (y = +-1.5, +-3, x aligned with their parent or +2), and a payoff quest at the right end (shape "gear", size 2.0). Mark side branches `optional=True` when they're not part of the main line.
- Keep dependency lines short: a dependency should normally be the previous column (x-2). Avoid lines crossing over other quests.
- Use `any=True` for "either path" quests.
- Cross-chapter deps: at most 1 per chapter (entry gating), written "file:key".
- Target quest counts are given per chapter below; quality over count.

## Reward tiers (per player; coins: 10 copper = 1 iron, 10 iron = 1 gold, 10 gold = 1 emerald, 10 emerald = 1 diamond; mint: ingot -> coin of that metal)
| tier | when | xp | coins | extras |
| T1 | first evening | xpp:50-100 | 5-10 copper or 1 iron | useful next-step item, table:crate_1 |
| T2 | first week | xpp:150-300 or xp:3-5 | 2-5 iron | table:crate_1/crate_2, choice:* |
| T3 | first month | xp:5-10 | 1-3 gold | table:crate_2, skill:*1 |
| T4 | mid game | xp:10-20 | 3-8 gold | table:crate_3, skill:*1-2 |
| T5 | late game | xp:20-30 | 1-3 emerald | table:crate_3/crate_4, skill:*2 |
| T6 | chapter payoff / finale | xp:30-50 | 1 diamond max | table:crate_4, choice:gear_choice |
Coin item ids: lightmanscurrency:coin_copper / coin_iron / coin_gold / coin_emerald / coin_diamond.
Rewards should often be the next step's ingredient (e.g. andesite alloy before the press quest). About half the quests should have 2 rewards. Shared tables (names you may use): crate_1 (basic supplies), crate_2 (adventurer supplies), crate_3 (treasure), crate_4 (legendary), food_box (cooked dishes), fish_box (bait/fishing), magic_box (magic materials), farm_choice (pick seeds/saplings/animal feed), build_choice (pick a stack of building blocks), gear_choice (pick a top-tier piece). Skill categories: combat, mining, life (crops, fishing, breeding, cooking), exploration (travel distance).

## Chapter groups (for `group=`): start, life, town, machine, adventure, worlds, power, year

## Useful verified facts
- Coins chain is the default 10:1. Entity tag c:bosses does NOT include the illusioner, Mutant Monsters, Friends&Foes wildfire or the warden; never say every boss counts. The overworld is pre-generated to a square radius of 8000 around 0,0 (nether 2000) and Iris widens it step by step (server/MIGRATION.md 2-2); structures of mods added later appear only outside the pre-generated area. Do not write fixed pre-generation distances in quest text. Galosphere crystal canyons ~6 km, Cataclysm cursed pyramid ~8 km from spawn in this seed.
- No vanilla Swamp exists in this world (Terralith/BOP); Wetland Whimsy's marsh biome does not generate, but crawfish spawn in rivers/swamps.
- Paragliders: running/swimming do NOT use stamina; paragliding does. 4 spirit orbs at a goddess statue = heart container or stamina vessel. Updraft from campfires is on.
- Spice of Life Onion: diversity of recently eaten foods gives benefits (max health, strength, regeneration, speed, armor toughness). The food record resets on death.
- MineColonies: colonies 8 chunks apart, one per player, raids every ~10-14 in-game days at night, raiders can break blocks and doors. Supply camp needs flat 16x17 ground without grass/flowers; one supply camp/ship per player.
- Ars Nouveau: Summon Wilden ritual without augments summons random Wilden; with Wilden Horn + Spike + Wing it summons the Chimera and destroys terrain around the brazier.
- Simple Voice Chat, Ping Wheel, Open Parties and Claims, Waystones, Xaero's map, Sophisticated Backpacks, TrashSlot (inventory trash slot), LambDynamicLights, Lightman's Currency, Exposure (camera), Joy of Painting, Etched, Immersive Melodies, Trading Post, Farming for Blockheads market are in the pack.
- FTB item tasks ignore item components (any variant counts).

## Changes since the first v2 book (December 2026, must be respected)
- FTB Ultimine and Corpse were REMOVED. Never mention vein mining or corpse/grave recovery.
- Death: the inventory is kept, but every damageable item (inventory, armor, curios, and inside carried backpacks/shulker boxes) loses 1/7 of its max durability, HALF of the XP levels are lost (an odd level count rounds the loss up: level 30 keeps 15, level 31 keeps 15), and 20% of coins (wallet, loose coins, coins in carried storages, personal bank) are destroyed. Emeralds are not touched (cosmos-death 1.0.7 fixed a bug that also cut them, because Lightman's Currency treats emeralds as a money chain). Players get up to 60 s of join protection after logging in until they first move.
- Create Deco coins are disabled; Lightman's Currency coins are the only money.
- Pufferfish skill trees: combat, mining, life, exploration. Reward spec skill:<combat|mining|life|exploration>*N.
- Existing chapters you must not duplicate: read the other book_*.py files first (book_a .. book_k and any newer ones) and do not repeat their quests.
- Coin Mint (December 2026 change): only COPPER ingots can be minted into copper coins. Iron, gold, emerald, diamond and netherite minting is disabled, melting is disabled. Coins of iron and above come only from quests, bounties, trading between players and the server shop's buyer (매입소, pays iron coins); the ATM also exchanges 10 coins of one kind for 1 of the next (no new value). Mobs drop no coins (Lightman's Currency mob loot is off); structure chests give only small copper/iron coin loot. Never tell players to mint ingots/gems into iron/gold/emerald/diamond coins.
- Server shop (December 2026): opened with a Trading Terminal (block or portable) or the /lcterminal command. '잡화점' sells convenience items for coins, plus decorative and convenience goods worth 1,000 to 10,000 copper (mob heads, armor trim templates, waystones, totem and enchanted golden apple 1 per day); '매입소' buys farm and mob goods for iron coins, each trade 2 times per player per day.
- Chapter titles are renumbered automatically; never write a chapter number in quest text. Refer to other chapters by name only, e.g. '보스 사다리' 장.
- Live quests whose original task can no longer be completed may use tasks_override=[...] (see dsl.py); keep the live id.
- Death XP rule changed (December 2026): a death costs HALF of the XP levels, not all of them. Fix any text that says all XP is lost.
- Retention pass (pack 1.1.21, December 2026): the chronicle chapter now has play-time milestones at 5, 10, 20, 50, 100, 150, 200, 250, 300, 400, 500, 600, 800 and 1000 h and tiered records (fish 100/300/1000/3000, elytra 10/100/500 km, boat 10/100 km, breeding 100/500/2000, mob kills 1000/5000/20000, structure chests 50/250/1000); gateways has 30/100/300 gates; the bounty board has a weekly joint bounty and projects a 30-day repeating delivery. Do not duplicate these. Repeatable quests should reward mostly things the server shop does not sell and that stay useful (sigils, gem dust, reward tables) rather than coins. Spirit orbs are capped (20 heart containers + 10 stamina vessels per player), so keep them out of weekly/daily repeatables. Skill trees fill within a few weeks of play (one player unlocked 70 of 156 combat nodes in 6.7 h), so give skill points only on early one-time quests; players already hold more coins than the shop's one-time goods cost.
- January 2027 (pack 1.1.29): gateways has a repeat for each of the four apothic gates (frontier 3 days, ascent 5, summit 7, pinnacle 7); projects has the sky harbor (sky1 to sky3) and repeatable airship parts (7 days), nagas (3 days) and magic materials (7 days). Do not duplicate these.
- check_book.py reports a PROBLEM for `kill:` with a vanilla mob because reg.json has no vanilla entities. Use a tag from its ENTITY_TAGS. FTB Quests shows a tag objective by its raw id (`#minecraft:zombies`), so gen2.py writes a Korean label for it from KILLTAG_NAMES; add the name there when you use a new tag.
- By January 2027 the most active player had picked up about 10,000 each of phantom membranes, godforged pearls, gem dust and end stone powder. A repeatable that only asks for farmable drops is no work for them: count fresh kills (`kill:`, `killtag:`) or ask for crafted machine parts.
- Create Aeronautics levitite has no loot table: a placed block drops nothing when broken, so players cannot collect it. Never ask for it with `item:` or `give:` (ask for end stone powder); it is fine as a reward.
