"""Validate the experimental datapack's references against supplied JARs."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from structure_audit import audit

DEFAULT_PACK = Path(__file__).resolve().parents[1] / "datapacks/anno_sparse_ruins"


def require(check, message):
    if not check:
        raise ValueError(message)


def validate(ruins, tfc, pack=DEFAULT_PACK):
    report = audit(ruins, tfc)
    get = lambda rel: json.loads((pack / rel).read_text())
    require(get("pack.mcmeta")["pack"]["pack_format"] == 48, "Not MC 1.21.1 pack format")
    placement = get("data/tfc_ruins/worldgen/structure_set/ruins.json")
    p = placement["placement"]
    require(0 <= p["salt"] <= 2**31-1, "Salt out of range")
    require(0 <= p["separation"] < p["spacing"] <= 4096, "Invalid spacing/separation")
    require(p["spacing"] >= 64, "Ruins too dense for alpha policy")
    expected = {"ruin_small", "ruin_beach"}
    actual = {s["structure"].split(":")[1] for s in placement["structures"]}
    require(actual == expected, "Unexpected structure family")
    require(all(s["weight"] > 0 for s in placement["structures"]), "Nonpositive weight")
    referenced_count = 0
    with ZipFile(tfc) as z, ZipFile(ruins) as r:
        tfc_files = set(z.namelist())
        ruin_files = set(r.namelist())
        for group in sorted(actual):
            pool = get(f"data/tfc_ruins/worldgen/template_pool/{group}.json")
            require(pool["fallback"] == "minecraft:empty", "Unexpected fallback")
            require(bool(pool["elements"]), "Empty pool")
            for entry in pool["elements"]:
                elem = entry["element"]
                require(elem["processors"] == "minecraft:empty", "Loot processor enabled")
                require(entry["weight"] > 0, "Nonpositive pool weight")
                require(elem["location"].startswith(f"tfc_ruins:{group}/"), "Unexpected template family")
                key = "data/tfc_ruins/structure/" + elem["location"].split(":",1)[1] + ".nbt"
                require(key in ruin_files, f"Missing template {key}")
                template = report["templates"][key]
                require(not template["entities"], f"Unexpected entity {key}")
                require(not template["loot_tables"], f"Deferred loot {key}")
                for item in template["item_stack_ids"]:
                    require(not item.startswith(("tfc:ore/", "tfc:metal/", "tfc:kaolin_clay"))
                            and item != "minecraft:charcoal", f"Ore/metallurgy loot {item} in {key}")
                for palette in template["palettes"]:
                    for block in palette:
                        if block.startswith("tfc:"):
                            require("assets/tfc/blockstates/" + block.split(":",1)[1] + ".json" in tfc_files,
                                    f"Missing TFC blockstate resource {block}")
                referenced_count += 1
    require(all(not t["missing_tfc_biomes"] for t in report["tags"].values()),
            "A TFC Ruins biome reference is missing")
    return f"PASS: {referenced_count} allowed templates; pack format, placement, biomes, TFC blockstate resources, and loot restrictions checked statically."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ruins", type=Path)
    parser.add_argument("tfc", type=Path)
    parser.add_argument("--pack", type=Path, default=DEFAULT_PACK)
    args = parser.parse_args()
    print(validate(args.ruins, args.tfc, args.pack))
