# MCA / Player2 integration spike (pending runtime)

Baseline upload has neither MCA Reborn nor the structure compatibility mod. MCA 7.8.4 NeoForge 1.21.1 is a published stable test candidate, not an approved or proven dependency. Obtain the actual JAR and required dependencies, check its mod metadata before using it, and run the initial test isolated from other structure mods.

Upstream MCA documents its built-in Player2 backend via `/mca chatAI player2`. Its newer 1.21.1 builds document a context editor at `/mca chatAI context`, with world, villager, player and village scopes and a default operator permission level 3. No independent conversational AI implementation is needed. Paste [the draft context](../npc/world_context.txt) into World only after checking approved lore and first testing normal MCA. Do not place API keys or tokens in config files committed to Git. Tell test players that dialogue is sent to an external provider, get their consent, and use fictional test data only.

### Individual contexts
- World: use the draft global behavioral rules; no named nations/geography besides approved lore.
- Village: once the port is built, add approved settlement roles, markets, customs, geography and rules.
- Villager: one profession, education level, daily routine and known local facts; not omniscient.
- Player: fictional character facts that the player has consented to share; no account or real personal data.

### Required test sequence
1. Duplicate profile and start a fresh TFC world with MCA alone; confirm it loads, spawns/converts villagers, detects a simple bed and workplace, and preserves MCA identity after restart.
2. Ensure TFC food and recipes, beds, pathfinding, professions, trades and family behaviors function without accessing fantasy progression. Coordinate with III before enabling release: MCA's Reaper/rituals, resurrection, zombie conversion pathways, and any magical content must be excluded. Coordinate with I for appearance/player character model options.
3. Use the safer native Player2 profile described below on one operator-controlled disposable profile; test ordinary conversation without paid subscriptions. Confirm exactly which account authorizes requests, and whether multiplayer clients can connect without sharing a secret.
4. Paste draft global context with no actual personal data. Compare each NPC's response to questions about jobs, local knowledge, fictional geography, implausible modern technology and attempts to break character; test two clients per server, restart, relog and compare persistent context. Enable long-term memory only after evaluating consent and storage.
5. Test outage/limit behavior, how many concurrent talks can be supported and actual free-tier quota on the chosen account. Player2 advertises free models and daily credits; that does not establish an unlimited quota or dedicated server support. No claim of verified multiplayer until tested.
6. Use MCA with the selected settlement mod only after individual tests. Verify actual job blocks, village registration, spawning and trades. Target 5 inhabitants first, then 15, then 30–50 only if server MSPT remains acceptable.

Sources:
- https://www.curseforge.com/minecraft/mc-mods/minecraft-comes-alive-reborn/files/10315481
- https://www.curseforge.com/minecraft/mc-mods/minecraft-comes-alive-reborn/files/8547552
- https://github.com/Luke100000/minecraft-comes-alive/wiki/GPT3-based-conversations
- https://github.com/Luke100000/minecraft-comes-alive/wiki/Compatibility
- https://player2.game/

## Source-audited configuration preview
The 1.21.1 upstream branch's `gradle.properties` reports development version
7.8.5 and NeoForge 21.1.268. The exact installed 7.8.4 JAR is not available,
so config field compatibility must also be checked against its generated
`mca.json`. The new policy uses documented/source-inspected keys, never
assumes missing keys. It disables Reaper summoning, infection, zombie
conversion, cultists, MCA Destiny spawn/teleport (the server's starting
sequence is handled by the project), villager teleporting, online TTS,
AI tools and optional long-term/shared memory. This is an initial
configuration gate, **not complete fantasy removal**. Department III
must still inspect supernatural items, mobs, recipes and non-MCA systems.

The upstream 1.21.1 `Command.java` Player2 setup enables AI tools and online
TTS automatically. Its chat endpoint is the server-side loopback
`http://127.0.0.1:4315/v1/chat/completions`. The multiplayer clients'
localhost endpoints are not the dedicated server's endpoint. The
`OpenAIChatAI` class builds provider requests on the server; recent dialogue
is shared per villager in the server session, not guaranteed separate per
player. Requests may carry player names and contextual details. Do not
expose a local Player2 service publicly or commit credentials. No external
AI calls were made during this development task.

Instead of running the Player2 shortcut, use the fail-closed policy merger
against a freshly generated, unauthenticated MCA config in a test profile:
```sh
python civilization/tools/prepare_mca_config.py path/to/config/mca.json build/mca.offline.json
```
Then review the copy and manually put it in the disposable profile as
`config/mca.json` with Minecraft stopped. After the offline test and
informed opt-in from test players:
```sh
python civilization/tools/prepare_mca_config.py path/to/fresh/mca.json build/mca.player2.json --player2-consented --context civilization/npc/world_context.txt
```
This sets the native Player2 model and endpoint while leaving AI tools and
TTS off. Never enable it on a production server before confirming provider
terms, authentication, quotas and shared-dialogue privacy behavior.

Source paths (1.21.1 upstream tree inspected: 92d38c3ab4541beefb8fbfa50c7f6b143261336f):
- https://github.com/Luke100000/minecraft-comes-alive/blob/1.21.1/common/src/main/java/net/conczin/mca/Config.java
- https://github.com/Luke100000/minecraft-comes-alive/blob/1.21.1/common/src/main/java/net/conczin/mca/server/command/Command.java
- https://github.com/Luke100000/minecraft-comes-alive/blob/1.21.1/common/src/main/java/net/conczin/mca/entity/ai/chatAI/OpenAIChatAI.java
- https://github.com/Luke100000/minecraft-comes-alive/blob/1.21.1/gradle.properties
