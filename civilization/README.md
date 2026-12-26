# Department II — World and civilization

Experimental work for Java 21, Minecraft 1.21.1, NeoForge 21.1.268 (shared baseline), TFC 4.2.16. Only the `civilization` branch. No production worlds or third-party binaries committed.

## First deliverable: sparse historical ruins

The folder [datapacks/anno_sparse_ruins](datapacks/anno_sparse_ruins) is an installable datapack for **the supplied TFC Ruins 1.0.0**. It changes new-world generation, not already generated chunks:

- One candidate region every 64 × 64 chunks instead of 20 × 20 (roughly 90% fewer placement candidates before biome filtering).
- A valid nonnegative signed-int salt and no dependency on the stronghold exclusion zone.
- Only 6 basic inland and 3 coastal ruin templates; richer and basement structures excluded from natural generation.
- No randomized pre-filled-vessel processors, no allowed template with embedded ore, metal items, kaolin or charcoal. Modest ceramics, wood, stone tools and similar salvage remain.
- Original templates referenced in the installed mod rather than redistributed.

**Experimental: not yet game-loaded.** Static validation passed against the supplied files. The sparse settings and template allowlist are provisional balance decisions.

### Install in a fresh test world only
1. Clone the existing profile; keep the working install and saves unchanged. Keep the actual NeoForge version and supplied TFC and TFC Ruins.
2. Either place the entire `anno_sparse_ruins` folder in the new world's datapacks directory or run the build command below and place the resulting ZIP there. For world generation use the datapack selection at world creation, or enable it before starting a new dedicated-server test world.
3. Confirm the datapack is enabled using `/datapack list enabled`. Ensure it overrides the mod's data.
4. Use the [test procedure](docs/TEST_PLAN.md). Do not deploy to an existing world until the test results are reviewed.

### Reproduce static tests (Python 3.10+)
From the repository root:
```sh
python -m unittest discover -s civilization/tests -v
python civilization/tools/structure_audit.py /path/to/tfc_ruins.jar /path/to/TerraFirmaCraft.jar > ruins-audit.json
python civilization/tools/validate_ruins.py /path/to/tfc_ruins.jar /path/to/TerraFirmaCraft.jar
python civilization/tools/build_datapack.py build/anno_sparse_ruins.zip
```

Read [structure findings](docs/STRUCTURES.md), [MCA / Player2 testing](docs/MCA_PLAYER2.md) and [draft NPC context](npc/world_context.txt). No independently approved fictional nations or history are introduced.

## Second deliverable: portable original architecture + MCA test policy

- [Port kit](docs/PORT_KIT.md): eight original geometry templates in
  `datapacks/anno_port_kit`; no automatic generation. Use fresh test worlds.
- [Layout and population plan](docs/PORT_LAYOUT.md): provisional, shore
  orientation and terrain adaptation to be surveyed; no canon finalized.
- [Schematic converter](tools/convert_structure.py): accepts structure NBT
  and Sponge/WorldEdit v2/v3 geometry. Fails on unknown IDs, emits reports.
- [MCA config preparer](tools/prepare_mca_config.py): safe, offline-first
  policy merging against a freshly generated current config; opt-in
  Player2 localhost without AI tools or online TTS.

Verification: 19 unit tests pass. Eight templates round-trip without
entities or block-entity data; TFC/RNR IDs checked against actual supplied
JAR assets. Ten sample vanilla states converted with the same assets.
No live Minecraft runtime, actual MCA JAR, or Player2 server tests.

The general `tools/audit_worldgen.py` scanner also indexes candidate
structure-mod JARs and flags registry references, overlapping resources,
potential fantasy content and progression rewards. Baseline tested on the
actual supplied TFC and TFC Ruins JARs. Use this before adding providers.
There are now 21 passing offline tests.

## Third deliverable: assembled port prototype

[Prototype placement guide](docs/PORT_PROTOTYPE.md) and
[layout JSON](structures/port_prototype_layout.json) describe 14 plots
connected by 846 blocks of streets. Four manual-only placement functions
are included in the port kit directory. The build tool
[`assemble_port.py`](tools/assemble_port.py) verifies road materials, plot
overlaps, floor levels and connected approaches before packaging a test ZIP.
28 offline tests pass; the layout is not a runtime-verified world or final
town. Use an empty surveyed plot and staged commands; placement overwrites
blocks. [World Bible proposal](docs/WORLD_BIBLE_PROPOSAL.md) is deliberately
non-canon and awaits director review.
