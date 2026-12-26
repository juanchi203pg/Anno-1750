# Structure generation audit — 2026-12-25

## Inspected locally (not runtime-tested)
64 supplied JAR files; Roxy was reported installed but was not supplied. No configuration directory or game/NeoForge runtime was attached. Shared TECHNICAL.md identifies NeoForge 21.1.268.

| JAR | Relevant result |
|---|---|
| TerraFirmaCraft 4.2.16 | NeoForge ≥21.1.234 and Patchouli ≥1.21.1-92-NEOFORGE required; supplied Patchouli 93 meets that declared floor. |
| TFC Ruins 1.0.0 | MC 1.21.1, NeoForge ≥21.1.176; mod metadata does not declare a TFC dependency and license is unspecified. References 27 NBT templates, four structure definitions, four pools and three biome tags. No embedded spawned entities or loot-table references found, but container inventories and processor-injected item stacks are present. All 36 entries in the three biome tags exist in the supplied TFC JAR (count includes overlaps). All TFC palette block IDs have matching blockstate assets; this is not proof that runtime registry states are valid. |
| TFC Mantle Mountains 1.4.2 | Declares TFC ≥4.0, NeoForge ≥21.1. Terrain alters placement; retain in full-pack test. |
| Dynamic Trees TFC 3.0.1 | Requires TFC ≥4.2.8, Dynamic Trees ≥1.4.0 and NeoForge ≥21.1.234; declared versions met by supplied JARs/shared baseline. Test foliage intersecting structures. |
| Firmalife 3.0.16 | Declares TFC ≥4.2.13; satisfied. Food supply for MCA needs separate test. |
| Forgematica 0.4.3 + MaFgLib 0.4.3 | Declared MaFgLib dependency met. Prefer local creative test schematics. |
| Roads and Roofs 1.0.4 | TFC roads and roof assets available; inspect real blocks before converting schematics. |

The existing ruins set gives 20-chunk spacing and a salt of 9,134,739,237. Java 1.21.1 structure placement stores salt in an integer, so the input is outside the representable range. It may fail or be truncated by the decoder; not a confirmed crash. The patch uses a deliberate new salt, spacing 64, separation 16, and removes the stronghold exclusion (no natural stronghold progression intended). Small and beach ruins are weighted 3:2 within their eligible terrain. Rich and basement ruins are not selected naturally. The pool allowlist avoids ore/charcoal/kaolin-bearing prefabs; the existing processor lists can append ores and other goods regardless of baked inventory, so the allowlist uses the empty vanilla processor list. This also removes their random weathering and vegetation transformations. Existing structures are not removed, structure registry entries remain available to administrators, and actual placement and embedded item stack counts must be verified in-game.

## Next additions: version and runtime gates

| Candidate | Upstream evidence / first test |
|---|---|
| TFC Structure Compat 0.3.1 | NeoForge 1.21.1 release reports terrain fixes, supports all listed candidates; Modrinth relationship metadata names older TFC 4.1.2, so 4.2.16 is **not proven**. Inspect actual JAR dependency ranges and mixins first. |
| Towns and Towers | Candidate for coherent settlements. Needs correct NeoForge build, Cristel Lib and Cloth Config (already supplied). Test first alongside MCA; inspect fantasy loot and population. |
| Moog's Missing Villages | Target only settlements; needs compatible Moog's library. Avoid duplicate villages with Towns and Towers until generation tested. |
| Moog's Voyager Structures | Candidate for isolated farms, warehouses and wayside buildings; has adventure structures as well. Confirm exact version supported by compat, allowlist before alpha. |
| YUNG's Better Mineshafts | NeoForge 1.21.1 v5.1.1 exists; needs matching YUNG's API. Approve only with a separate cave-generation, loot and support test. |

Candidate mods and libraries not in the uploaded baseline. No blanket approval to add them all simultaneously. No mods or assets redistributed; TFC Ruins license not stated.

References:
- https://modrinth.com/mod/tfc-structure
- https://modrinth.com/mod/tfc-structure/version/dYagl2Zg
- https://modrinth.com/mod/yungs-better-mineshafts/version/1.21.1-NeoForge-5.1.1
- https://modrinth.com/mod/moogs-voyager-structures/version/4.2.8-1.21-neoforge
- https://mappings.dev/1.21.1/net/minecraft/world/level/levelgen/structure/placement/StructurePlacement.html

## Additional candidate pin and license caution
Towns and Towers has a published NeoForge/Fabric/Quilt 1.21.1 release
1.13.11, with a loader-fix changelog. It is CC-BY-NC-SA-4.0, so review
distribution/adaptation restrictions before redistributing any of its
structure assets; do not presume compatibility with this TFC 4.2.16 build.
Prefer the independent original port kit where licensing is uncertain.
Its exact Cristel Lib dependency must be confirmed from the target JAR.
Source: https://modrinth.com/datapack/towns-and-towers/version/DZxwgj6V

## General candidate scanner
`audit_worldgen.py` is now available for candidate JARs before installation.
It indexes structure sets, structures, pools, processors, biome resources,
biome tags, structure NBT and loot tables, checks non-vanilla references and
random-spread ranges, flags heuristic fantasy/progression candidates, and
reports overlapping resource paths (including a compatibility pack overriding
a provider). This is a manual review aid, not an automatic removal system:
NeoForge conditions, mixins, vanilla resource resolution and merged tags
need an actual server.

```sh
python civilization/tools/audit_worldgen.py TFC.jar candidate.jar compat.jar --out build/worldgen-review.json
```
Pass JAR paths in ascending resource priority. It tests the user-supplied
original Ruins baseline, finding the out-of-range salt, 21 embedded reward
review entries and 27 processor reward review entries. Those counts are
resource/item combinations flagged heuristically, not quantities or proof of
bad loot. Including the full TFC JAR, it read 566 templates, 125 biome
resources and 4,630 loot tables. The published TFC Structure Compat source
link currently returns 404 through available GitHub access; the published
description is not enough to verify its mixins. Obtain the actual 0.3.1 JAR
to audit before choosing a village provider.
