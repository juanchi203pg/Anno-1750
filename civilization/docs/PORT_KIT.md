# Port starter kit — geometry preview, not a finished world

Eight original modular Minecraft structure templates are provided in
`civilization/datapacks/anno_port_kit`. They use IDs checked against the
supplied TerraFirmaCraft 4.2.16 and Roads and Roofs 1.0.4 JARs, not copied textures
or third-party designs. Default palette: limestone, oak, pine shingles and
fluvisol mud bricks. Those are **test choices**, not cultural or geographical
canon. The source generator can change them to a site-appropriate palette.
Vanilla glass panes are retained for architectural glazing; equivalence to
economy recipes is not established. Buildings have no NPCs, furniture,
inventories, tools, crops or loot. The assembly hall is neutral placeholder
architecture; religion and symbols require director approval.

| Template | Bounding dimensions X × Y × Z | Intended use |
|---|---:|---|
| warehouse | 15 × 15 × 13 | Dry cargo bays and broad loading door |
| cottage | 9 × 11 × 9 | Housing shell, two rooms |
| workshop | 11 × 12 × 11 | Open craft shell with stone work floor |
| pier | 7 × 6 × 13 | Timber landing; short adjustable pilings |
| tavern | 17 × 20 × 13 | Social hall and empty upper accommodation |
| assembly_hall | 13 × 14 × 11 | Neutral community hall, pending institution decision |
| market | 15 × 8 × 9 | Open roofed stalls, paved passage |
| farm_plot | 15 × 4 × 13 | Fenced empty soil plot and gravel aisle |

## Place in a disposable copy
1. Make a new creative TFC test world with RNR and enable the datapack, or copy
   the complete datapack directory to the world's datapacks folder before
   loading. No generation or placement occurs automatically.
2. Survey a flat area, check slopes, soil support, temperatures, coastline depth
   and the absence of natural structures. Use operator commands only in the
   disposable world.
3. Example, after leaving room to inspect the whole structure:
   `/place template anno1750_port:warehouse ~ ~ ~`. Other IDs are in the table.
   Coordinates are the template minimum corner, not the front door. Doors and
   loading access face north with no rotation. Templates include deliberate
   interior air; placement can erase existing blocks inside their volume.
4. Walk entrance routes, check stairs, doors, roof orientation and TFC
   stability/waterlogging. Inspect all sides and the pier above/below water.
   Verify market and farm access and compare materials with the manifest.
5. Use Forgematica to capture/alter each shell locally if preferred, then add
   beds, plain storage and measured economic supplies manually. No automatic
   claims about MCA building classification until the real mod is installed.
6. For a final port, extend pier piles to surveyed depth, integrate roads into
   terrain rather than flattening excessively, adapt buildings to climate,
   arrange housing and agriculture, then stage the population at 5, 15 and
   eventually 30–50 MCA residents if performance permits.

No lore or starting world spawn has been finalized. The opening must still
reconcile the Providence survivors with the proposed inhabited port.

## Rebuild and adapt
```sh
python civilization/tools/build_port_kit.py build/anno1750_port_kit.zip --tfc path/to/TerraFirmaCraft.jar --rnr path/to/rnr.jar --rock limestone --wood oak --roof pine --soil fluvisol
```
The build refuses missing TFC/RNR blockstate resources and round-trips each
serialized structure. It produces a material manifest on stdout. The source
contains no Minecraft save data.

## Import authorized architecture
`convert_structure.py` reads Java structure `.nbt` and Sponge v2/v3 `.schem`
files (WorldEdit). It handles their palette and position geometry, converts
common wood, masonry and soil blocks, preserves supported state properties,
checks mod blockstate assets and writes an MCA-independent structure NBT plus
a JSON mapping report. Unmapped states fail the whole conversion, rather than
silently producing air. Input files remain unchanged. Importing an existing
building requires a suitable license or permission.

```sh
python civilization/tools/convert_structure.py input.schem build/warehouse.nbt --tfc path/to/TerraFirmaCraft.jar --addons path/to/rnr.jar --rock limestone --soil fluvisol --report build/material_report.json
```
For geometry-only sanitization of an authorized file with block entity data
or spawned entities, explicitly add `--strip-nbt`. That discards inventories,
sign text, commands, entity data and all other block-entity data. It may change
the original design's functionality. `--omit-air` keeps terrain and existing
blocks in air cells; it may leave clutter inside buildings. By default,
the tool preserves air cells. Sponge clipboard offset and biome data are
not copied: output is rooted at the bounding box minimum. A vanilla template
with multiple palettes requires `--palette-index N`. Legacy pre-flattening
formats, `.litematic`, block entities, unsupported namespaces, and later
Minecraft versions are not supported. No datafixer is run. The converter
validates asset references and rendered state constraints, not full registry
serialization or actual placement. TFC and vanilla wood substitutions are
deliberate but provisional; review the mapping report before import.

References (format specifications):
- https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-2.md
- https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-3.md
- https://minecraft.wiki/w/Structure_file
