# Assembled port prototype — manual test only

This builds a compact **81 × 68-block** north-facing shoreline model:
one pier, warehouse, workshop, market, tavern, six houses, a neutral hall
and two field plots. All 14 plot approaches touch one connected 846-block
street network; the entrance thresholds and next two cells have matching
floor levels and clear or openable passages in the templates. No Minecraft
runtime has placed or walked this layout. This is a test assembly, not a
settlement suitable for 30–50 people yet.

## Rebuild the pack

From the repository root, with the supplied RNR 1.0.4 JAR:

```sh
python civilization/tools/assemble_port.py build/prototype --rnr /path/to/rnr-1.0.4-1.21.1.jar
python -m unittest discover -s civilization/tests -v
```

A new directory is required. The build produces
`anno1750_port_prototype.zip` and a JSON placement/material report. It
combines the existing eight NBT assets with four explicit functions; it
does not start the game or run any commands. The layout coordinates and
road rectangles are in `structures/port_prototype_layout.json`; the
committed static report corresponds to those coordinates. The original
modular kit and the assembled ZIP use the same IDs: install only **one**
of them. The repository's current kit directory includes both the
templates and optional prototype functions.

## Install and test

1. Use a **new disposable world** in a cloned profile with Minecraft 1.21.1,
   Java 21, the supplied NeoForge baseline, TFC 4.2.16 and RNR 1.0.4.
   Keep the original saves intact. MCA is not required for this geometry test.
2. Enable the assembled datapack and run `/datapack list enabled`.
   Confirm the four functions autocomplete; record all load warnings.
3. Choose an empty test plot facing north. The anchor is an integer
   coordinate (X,Y,Z) at the corner of the grid, **one block below the
   desired road floor**, at the shoreline. The footprint extends X through
   X+80, Z−13 through Z+54, Y−3 through Y+19. Keep a generous margin
   including above and below. Survey the entire footprint: all inland
   ground under roads must support the floor, and the pier requires water
   and pilings reaching suitable substrate. Clearances above roadways, within
   sparse template cells, around roofs and in all affected volumes must be
   checked manually. The pack deliberately does not flatten, excavate,
   fill water, load chunks or modify spawn. Terrain adaptation is separate.
4. Ensure the affected chunks are loaded (inspect all four corners), and
   stand in a safe place. In the following example **100, 70, 200 are
   placeholders**. Replace all four commands with the *same* surveyed origin.
   The positive X axis is east and positive Z south.

   ```mcfunction
   /execute positioned 100 70 200 run function anno1750_port:prototype/roads
   /execute positioned 100 70 200 run function anno1750_port:prototype/waterfront
   /execute positioned 100 70 200 run function anno1750_port:prototype/residential
   /execute positioned 100 70 200 run function anno1750_port:prototype/fields
   ```

   Execute one stage at a time and inspect it before continuing. These are
   operator commands that **overwrite blocks**, including deliberate
   interior air. Never run them on existing settlements or productive
   worlds. They are not transactional: a command can fail while earlier
   placements remain. If that happens, record the error and start a fresh
   test copy; do not repeatedly paste over damaged geometry.

5. Walk from the pier inland to each threshold. Test doors and farm gates,
   tavern stairs, beams, floors, roofs, fence joins, pier waterlogging and
   TFC structural stability. Check for pre-existing blocks left in sparse
   template cells. Record screenshots and issue coordinates.
6. Measure actual time and count crashes, placement errors and missing
   blocks. Test before adding furniture or NPCs. Make a new copy for MCA
   5-resident, then 15-resident trial. Do not assume doors, farm gates and
   stairs are usable by MCA based on the static test.

## Candidate-site survey (complete before the final world)

Record the world seed and modpack revision, anchor X/Y/Z, shoreline
orientation, surface and substrate, slope, depth and navigable approach,
freshwater source, annual temperature and rainfall, local rock/wood/soil,
crop-growing feasibility, surrounding mineral resources and nearby
structures. Include coastline overview and ground-level screenshots.
Compare at least two candidates using the same criteria. Prefer a naturally
sheltered, buildable harbor with fresh water and arable land over the most
spectacular shore. Reject any site requiring immense flattening, unapproved
progression commodities or unsafe cliffs around the arrival area. Never
choose the final seed just because the prototype fits.

The 6 cottages and 2 field modules are a test-sized district. A mature
town requires fitted housing capacity, agricultural land, storage, water,
sanitation, roads, waterfront expansion and an approved institution.
