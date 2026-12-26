"""Read-only inspection of Minecraft 1.21.1 Java structure NBT and datapack JSON."""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import io
import json
from pathlib import Path
import struct
from zipfile import ZipFile


class NBT:
    """Small big-endian NBT reader for Java structure files (not chunk regions)."""
    def __init__(self, data: bytes):
        max_size = 64 * 1024 * 1024
        if data[:2] == b"\x1f\x8b":
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(max_size + 1)
        if len(data) > max_size:
            raise ValueError("NBT exceeds decompression size limit")
        self.stream = io.BytesIO(data)

    def read(self, n: int) -> bytes:
        if not 0 <= n <= 64 * 1024 * 1024:
            raise ValueError(f"invalid length {n}")
        data = self.stream.read(n)
        if len(data) != n:
            raise ValueError("truncated NBT")
        return data

    def number(self, fmt):
        return struct.unpack(">" + fmt, self.read(struct.calcsize(">" + fmt)))[0]

    def string(self):
        # Resource IDs are ASCII. Replacement on exotic Java modified UTF-8 in
        # display text is acceptable for this read-only report.
        return self.read(self.number("H")).decode("utf-8", errors="replace")

    def count(self):
        n = self.number("i")
        if not 0 <= n <= 4_000_000:
            raise ValueError(f"invalid collection size {n}")
        return n

    def payload(self, kind, depth=0):
        if depth > 100:
            raise ValueError("NBT nesting too deep")
        if kind in range(1, 7):
            return self.number({1: "b", 2: "h", 3: "i", 4: "q", 5: "f", 6: "d"}[kind])
        if kind == 7:
            return self.read(self.count())
        if kind == 8:
            return self.string()
        if kind == 9:
            item_kind, n = self.number("B"), self.count()
            if item_kind == 0 and n:
                raise ValueError("nonempty TAG_End list")
            return [self.payload(item_kind, depth + 1) for _ in range(n)]
        if kind == 10:
            result = {}
            while (child := self.number("B")) != 0:
                name = self.string()
                result[name] = self.payload(child, depth + 1)
            return result
        if kind in (11, 12):
            return [self.number("i" if kind == 11 else "q") for _ in range(self.count())]
        raise ValueError(f"unsupported tag {kind}")

    def root(self):
        if self.number("B") != 10:
            raise ValueError("expected compound root")
        self.string()
        root = self.payload(10)
        if self.stream.read(1):
            raise ValueError("trailing bytes")
        return root


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def inventory_data(value):
    nodes = list(walk(value))
    ids = Counter(node["id"] for node in nodes
                  if isinstance(node.get("id"), str) and
                  ("count" in node or "Count" in node))
    loot = sorted({node[key] for node in nodes for key in ("LootTable", "loot_table")
                   if isinstance(node.get(key), str)})
    return {"item_stack_ids": dict(sorted(ids.items())), "loot_tables": loot}


def read_template(raw):
    root = NBT(raw).root()
    palettes = root.get("palettes") or [root["palette"]]
    counts = Counter()
    for block in root["blocks"]:
        counts[block["state"]] += 1
    blocks = []
    for palette in palettes:
        by_id = Counter()
        for state, count in counts.items():
            by_id[palette[state]["Name"]] += count
        blocks.append(dict(sorted(by_id.items())))
    return {
        "size": root["size"],
        "data_version": root.get("DataVersion"),
        "palettes": blocks,
        "entities": sorted(str(e.get("nbt", {}).get("id", "?")) for e in root.get("entities", [])),
        "block_entities": dict(sorted(Counter(
            b["nbt"].get("id", "?") for b in root["blocks"] if "nbt" in b).items())),
        **inventory_data(root),
    }


def audit(ruins_jar: Path, tfc_jar: Path):
    with ZipFile(ruins_jar) as ruins, ZipFile(tfc_jar) as tfc:
        names = set(ruins.namelist())
        tfc_names = set(tfc.namelist())
        get = lambda path: json.loads(ruins.read(path))
        templates = {path: read_template(ruins.read(path)) for path in sorted(names)
                     if path.startswith("data/tfc_ruins/structure/") and path.endswith(".nbt")}
        processors = {}
        for path in sorted(names):
            if "/worldgen/processor_list/" in path and path.endswith(".json"):
                data = get(path)
                nodes = list(walk(data))
                processors[path] = {
                    "block_entity_modifiers": sum("block_entity_modifier" in node for node in nodes),
                    "outputs": sorted({node["output_state"]["Name"] for node in nodes if
                                       isinstance(node.get("output_state"), dict) and "Name" in node["output_state"]}),
                    **inventory_data(data),
                }
        tags = {}
        for path in sorted(names):
            if "/tags/worldgen/biome/" in path and path.endswith(".json"):
                ids = [v["id"] if isinstance(v, dict) else v for v in get(path)["values"]]
                tags[path] = {"count": len(ids), "missing_tfc_biomes": [
                    v for v in ids if v.startswith("tfc:") and
                    f"data/tfc/worldgen/biome/{v.split(':',1)[1]}.json" not in tfc_names]}
        pool_refs = {}
        for path in sorted(names):
            if "/worldgen/template_pool/" in path and path.endswith(".json"):
                pool_refs[path] = [
                    entry["element"]["location"] for entry in get(path)["elements"]
                    if entry["element"].get("location")]
        set_data = get("data/tfc_ruins/worldgen/structure_set/ruins.json")
        return {"ruins_jar": ruins_jar.name, "tfc_jar": tfc_jar.name,
                "structure_set": set_data, "salt_fits_signed_int": 0 <= set_data["placement"]["salt"] <= 2**31-1,
                "tags": tags, "pools": pool_refs, "processors": processors, "templates": templates}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ruins", type=Path)
    parser.add_argument("tfc", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.ruins, args.tfc), indent=2, sort_keys=True))
