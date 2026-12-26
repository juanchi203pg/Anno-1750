# Open issues
- Experimental ship physics can trap hulls against shorelines.
- Multiplayer persistence of the injury prototype needs verification.
- First-person body rendering requires separate compatibility testing.

## Civilization
- Supplied TFC Ruins uses a salt outside a Java signed int; behavior in the actual runtime remains unverified. Experimental override affects new chunks only.
- Ruin terrain, survival loot and full-pack generation remain unverified in game; original processor weathering is disabled by the preview.
- Structure Compat release reports support but TFC 4.2.16 compatibility is unproven; candidate mods absent from uploaded baseline.
- MCA/Player2 not installed; actual PC/server credentials, credits, context persistence and TFC trade/food behavior remain untested. MCA includes supernatural functionality requiring release exclusion coordinated with Integration.
- Starting-port introduction is not finalized; reconcile with Providence survivors in approved LORE.md.

### Civilization follow-up
- Original port kit geometry and material IDs pass offline checks; support, actual block-state loading, roof appearance, stair access, lighting, and NPC building recognition require an in-game test. No assets are furnished or automatically populated.
- Schematic converter is geometry-only, supports vanilla NBT and Sponge v2/v3, and rejects unmapped states. It does not import `.litematic`, run a datafixer, or validate the complete runtime registry.
- Upstream MCA 1.21.1 branch inspected at development 7.8.5; actual 7.8.4 JAR/generated config still required. Player2 shortcut enables tools and TTS and points to server localhost; use safe policy and verify dedicated-server privacy, quotas and operation. Config alone does not remove every supernatural item or mechanic.
