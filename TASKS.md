# Work by branch
- gameplay — Test idle poses with Age of Sail 2.3.0, then equipment and occupations.
- world — Evaluate settlement and NPC systems in isolation.
- integration — Audit dependencies, historical progression and server compatibility.

Submit changes via pull requests with reproduction steps and test results.

## Civilization (Department II)
- [x] Inspect supplied TFC Ruins NBT, loot processors and structure registry references.
- [x] Experimental sparse-ruins datapack and static tool/tests under `civilization/`.
- [ ] Fresh TFC world and dedicated-server tests before alpha inclusion.
- [ ] Obtain TFC Structure Compat and chosen settlement-provider JARs plus MCA Reborn 7.8.4 and dependencies; test independently, then together.
- [ ] Verify native Player2 multiplayer, persistent lore contexts, NPC food/trade; coordinate supernatural content removal and economy with integration.
- [ ] Confirm starting-port opening against Providence canon; build where the actual TFC geography supports it.

Department II uses `civilization` as directed. The pre-existing `world` branch is untouched.

## Civilization — architecture and NPC configuration follow-up
- [x] Eight original TFC/RNR port template assets and reproducible kit generator.
- [x] Geometry conversion from NBT and Sponge schematics; strict material reports.
- [x] Native MCA 1.21.1 source review and offline-first test configuration profile.
- [ ] Game-place and assess geometry and TFC support; verify MCA registration, safe config against real 7.8.4, and food/trades.
