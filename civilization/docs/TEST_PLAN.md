# Department II acceptance checks — first alpha spike

## Static checks (completed)
- [x] Scan all 27 compressed NBT templates and 4 processor lists from supplied TFC Ruins.
- [x] Verify TFC biome tags and TFC blockstate resource references against 4.2.16.
- [x] Run 3 NBT parser unit tests, and validate the 9 allowed templates against both actual JARs.
- [x] Build and inspect datapack ZIP. Runtime decoding not tested.

## Runtime checks (not yet run)
Start with a disposable profile / world, same Java 21 and NeoForge baseline. Do not open a production save for this experiment. Keep logs and world seeds locally. Use the same seeds for vanilla baseline TFC + Ruins and patched TFC + Ruins; test one coastal and one inland region. If the baseline fails to load, record original log and continue with patched baseline. Compare 4 × 4 km sampled regions where practical; report actual generated counts, terrain failures and time. Don't equate regional placement candidates with observed structures.

- [ ] Datapack is highest-priority against mod data; fresh boot succeeds, no registry errors.
- [ ] Locate allowed ruins with `/locate structure tfc_ruins:ruin_small` and `/locate structure tfc_ruins:ruin_beach`; visit each. Check slopes, waterlogging, ruined blocks, container inventory and survival progression.
- [ ] Inspect revised terrain on TFC Mountains + Dynamic Trees TFC. Report buried/floating structures, collisions and unnatural shore placement.
- [ ] For a new test seed sample generated chunks for restricted rich/basement ruins. No natural occurrences; administrator commands are not evidence.
- [ ] Run dedicated server with III's certified server mod list; join with two clients and compare chunk generation MSPT and sync.
- [ ] Add selected structure compatibility JAR and ONE village provider; verify no vanilla/fantasy loot and incompatible blocks before enabling others.
- [ ] Execute MCA test sequence from MCA_PLAYER2.md.

## Starting port — provisional design, for director review
Select a sheltered coastal location after testing TFC climate, freshwater, grain growing season, shipping depth and nearby forestry. Build dock, warehouses, marketplace, inn, workshops, modest houses, agriculture and connecting roads with TFC materials / Roads and Roofs. Prioritize actor-accessible doors, beds and workstations. Stage population: 5, 15, then 30–50. Use Forgematica and original/adaptable properly licensed schematics, with material conversion reviewed against TFC blockstates; eight original modules now exist; no third-party map assets imported.

The shared LORE.md establishes three survivors of the Providence; the department brief describes arriving by ship at a colonial port. Director must decide how the opening reconciles these before building the final spawn sequence. No new nation, religion, culture or historical event finalized.

## Second spike — completed offline
- [x] 19 total unit tests: NBT/Sponge geometry, mapping, metadata stripping,
  port modules, MCA config policy and legacy ruin tests.
- [x] Verify actual TFC/RNR blockstate references for all eight original modules,
  and round-trip each generated template through the independent read path.
- [x] Test ten representative vanilla block states against actual JAR assets.
- [x] Check MCA upstream 1.21.1 configuration and Player2 command behavior.
- [ ] Runtime-place each module, inspect visuals, roof orientation, structural
  stability, stairs and MCA building qualification. Runtime remains blocked.
- [ ] Validate policy against actual MCA 7.8.4 generated config and run
  offline, then consented Player2 dedicated-server trials.

## Third spike — assembled prototype
- [x] Align floor levels, validate 14 distinct non-overlapping footprints and all road approaches.
- [x] Generated manual-only functions match the checked layout; all 28 offline tests pass.
- [ ] Follow [PORT_PROTOTYPE.md](PORT_PROTOTYPE.md) in a disposable TFC world; record partial command failures, block updates and visual/physical pathfinding.
- [ ] Compare candidate real coastal sites before selecting an arrival port.
