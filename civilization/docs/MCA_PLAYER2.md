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
3. Enable the native Player2 backend on one operator-controlled disposable profile; test ordinary conversation without paid subscriptions. Confirm exactly which account authorizes requests, and whether multiplayer clients can connect without sharing a secret.
4. Paste draft global context with no actual personal data. Compare each NPC's response to questions about jobs, local knowledge, fictional geography, implausible modern technology and attempts to break character; test two clients per server, restart, relog and compare persistent context. Enable long-term memory only after evaluating consent and storage.
5. Test outage/limit behavior, how many concurrent talks can be supported and actual free-tier quota on the chosen account. Player2 advertises free models and daily credits; that does not establish an unlimited quota or dedicated server support. No claim of verified multiplayer until tested.
6. Use MCA with the selected settlement mod only after individual tests. Verify actual job blocks, village registration, spawning and trades. Target 5 inhabitants first, then 15, then 30–50 only if server MSPT remains acceptable.

Sources:
- https://www.curseforge.com/minecraft/mc-mods/minecraft-comes-alive-reborn/files/10315481
- https://www.curseforge.com/minecraft/mc-mods/minecraft-comes-alive-reborn/files/8547552
- https://github.com/Luke100000/minecraft-comes-alive/wiki/GPT3-based-conversations
- https://github.com/Luke100000/minecraft-comes-alive/wiki/Compatibility
- https://player2.game/
