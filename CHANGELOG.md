# Development log
Established gameplay, world and integration branches. Local prototypes remain experimental. No production release has been published.

## 2026-12-25 — Department II experimental spike
- Inspected TFC 4.2.16 and TFC Ruins 1.0.0: out-of-range salt, 27 templates and processor loot.
- Added sparse ruins datapack (64-chunk candidate grid, 6 inland / 3 coastal templates, no processor loot), build and validation utilities, and NPC context draft.
- Static checks and three unit tests pass; no game/server or Player2 runtime test yet.

## Department II — port kit and MCA policy
- Added eight original geometry-only NBT structures, source builder, palette/manifest and provisional site layout. No canon or save modified.
- Added strict geometry conversion for vanilla structure NBT and Sponge v2/v3 `.schem`, with explicit data-stripping mode and mapping reports.
- Reviewed MCA upstream 1.21.1 Player2 setup. Added a config policy merger that defaults to offline, disables AI tools/TTS and several supernatural/Destiny features, and gates localhost Player2 behind explicit opt-in.
- 19 offline unit tests and actual TFC/RNR blockstate reference checks passed; no Minecraft runtime or Player2 provider verification.
