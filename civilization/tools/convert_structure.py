"""Convert authorized architecture geometry to a TFC 4.2.16 structure template.

Fails closed on unknown materials; any data/loot sanitization requires consent
via --strip-nbt. A report is written even when unknown materials block output.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from zipfile import ZipFile
from template_io import State, Template, read_template, template_bytes, DATA_VERSION

WOODS = {
    "oak":"oak", "spruce":"spruce", "birch":"birch", "jungle":"kapok",
    "acacia":"acacia", "dark_oak":"blackwood", "mangrove":"willow",
    "cherry":"chestnut", "pale_oak":"white_cedar"
}
WOOD_SUFFIX = {
    "log":"log", "wood":"wood", "planks":"planks", "stairs":"planks",
    "slab":"planks", "fence":"fence", "fence_gate":"fence_gate",
    "door":"door", "trapdoor":"trapdoor", "button":"button",
    "pressure_plate":"pressure_plate", "stripped_log":"stripped_log", "stripped_wood":"stripped_wood",
}
PROPS = {
    "log":{"axis"}, "wood":{"axis"}, "stripped_log":{"axis"}, "stripped_wood":{"axis"},
    "stairs":{"facing","half","shape","waterlogged"}, "slab":{"type","waterlogged"},
    "fence":{"north","south","east","west","waterlogged"},
    "fence_gate":{"facing","in_wall","open","powered"},
    "door":{"facing","half","hinge","open","powered"}, "trapdoor":{"facing","half","open","powered","waterlogged"},
    "button":{"face","facing","powered"},"pressure_plate":{"powered"},
    "wall":{"north","south","east","west","up","waterlogged"},
    "planks":set(),
}
VANILLA_KEEP = {
    "air","cave_air","void_air","glass","glass_pane","iron_bars","ladder",
    "white_wool","brown_wool","black_wool","light_gray_wool","gray_wool",
}
ROCKS = {
    "stone":"raw", "cobblestone":"cobble", "mossy_cobblestone":"mossy_cobble",
    "stone_bricks":"bricks", "mossy_stone_bricks":"mossy_bricks", "smooth_stone":"smooth",
}
ROCK_SINGULAR = {"stone_brick":"bricks", "mossy_stone_brick":"mossy_bricks"}
# Plain clay bricks are not the same as rock bricks; use TFC mud-brick
# appearance for these, a deliberate design substitution.
DIRT = {"dirt":"dirt", "grass_block":"grass", "dirt_path":"grass_path",
        "coarse_dirt":"dirt", "mud":"mud", "mud_bricks":"mud_bricks"}


def resource_assets(jars):
    out = {}
    for jar in jars:
        with ZipFile(jar) as z:
            for p in z.namelist():
                parts = p.split("/")
                if len(parts) >= 4 and parts[0]=="assets" and parts[2]=="blockstates" and p.endswith(".json"):
                    ident = parts[1] + ":" + "/".join(parts[3:])[:-5]
                    out[ident] = json.loads(z.read(p))
    return out


def properties_for(asset):
    """Visible state constraints from variants/multipart only, not registry schema."""
    values = {}
    def add(key,val):
        for v in str(val).lower().split("|"):
            values.setdefault(key,set()).add(v)
    for variant in asset.get("variants",{}):
        for term in variant.split(","):
            if "=" in term:
                k,v=term.split("=",1); add(k,v)
    def visit(value):
        if isinstance(value, dict):
            for k,v in value.items():
                if k in ("AND","OR"): visit(v)
                else: add(k,v)
        elif isinstance(value,list):
            for v in value: visit(v)
    for part in asset.get("multipart",[]):
        visit(part.get("when",{}))
    # Multipart clauses are conditional model selectors, not exhaustive
    # enumerations. False connections often have no model; a wall also has
    # an implicit disconnected "none" state.
    if "multipart" in asset:
        for key, allowed in values.items():
            if allowed <= {"true", "false"}:
                allowed.update(("true", "false"))
            elif key in ("north","east","south","west") and allowed <= {"low","tall","none"}:
                allowed.update(("low","tall","none"))
    return values


def check_asset(state, assets):
    if state.id not in assets:
        raise ValueError(f"missing blockstate asset {state.id}")
    constraints = properties_for(assets[state.id])
    for key,val in state.props:
        if key in constraints and val not in constraints[key]:
            raise ValueError(f"invalid rendered state {state.text()}")


def convert_state(state, *, rock="limestone", soil="fluvisol", wood=None):
    if not state.id.startswith("minecraft:"):
        if state.id.startswith(("tfc:","rnr:")): return state
        raise ValueError(f"unsupported namespace: {state.id}")
    name=state.id.split(":",1)[1]
    props=dict(state.props)
    def result(ident, allowed=None):
        if allowed is not None and not set(props) <= allowed:
            raise ValueError(f"unmapped properties on {state.text()}: {sorted(set(props)-allowed)}")
        return State(ident, tuple(sorted(props.items())))
    if name in VANILLA_KEEP:
        if name.endswith("_air"): return State("minecraft:air")
        return state
    if name=="crafting_table":
        return result(f"tfc:wood/workbench/{wood or 'oak'}",set())
    # Exact wood shape matching, then optional single palette wood replacement.
    for src,dst in WOODS.items():
        for suffix,family in WOOD_SUFFIX.items():
            if name==src+"_"+suffix or (suffix.startswith("stripped_") and name=="stripped_"+src+"_"+suffix.removeprefix("stripped_")):
                shape = "_"+suffix if suffix in ("stairs","slab") else ""
                return result(f"tfc:wood/{family}/{wood or dst}{shape}",PROPS[suffix])
    for shape in ("stairs","slab","wall",""):
        base=name.removesuffix("_"+shape) if shape else name
        if shape and base==name: continue
        styles={**ROCKS,**ROCK_SINGULAR}
        if base in styles:
            return result(f"tfc:rock/{styles[base]}/{rock}"+("_"+shape if shape else ""),PROPS[shape] if shape else set())
        if base in ("bricks","brick","mud_bricks","mud_brick"):
            return result(f"tfc:mud_bricks/{soil}"+("_"+shape if shape else ""),PROPS[shape] if shape else set())
    if name in DIRT:
        return result(f"tfc:{DIRT[name]}/{soil}",set())
    raise ValueError(f"unmapped block {state.text()}")


def convert(template, assets, *, rock="limestone", soil="fluvisol", wood=None, strip_nbt=False, omit_air=False):
    if not 1519 <= template.data_version <= DATA_VERSION:
        raise ValueError(f"source DataVersion {template.data_version} outside supported flattened range 1519–{DATA_VERSION}")
    if (template.block_entity_count or template.entity_count) and not strip_nbt:
        raise ValueError("source has block/entity data; use --strip-nbt only if authorized to discard it")
    mapped={}
    unmapped={}
    counts=Counter(template.blocks.values())
    for state,n in sorted(counts.items()):
        try:
            dest=convert_state(state,rock=rock,soil=soil,wood=wood)
            if not dest.id.startswith("minecraft:"): check_asset(dest,assets)
            mapped[state]=dest
        except ValueError as exc:
            unmapped[state.text()]={"count":n,"reason":str(exc)}
    report={
        "dimensions":template.size,"source_data_version":template.data_version,
        "block_entities_discarded":template.block_entity_count,
        "entities_discarded":template.entity_count,
        "mapping":{a.text():{"to":b.text(),"count":counts[a]} for a,b in mapped.items()},
        "unmapped":unmapped,"origin":"minimum corner","air_omitted":omit_air,
    }
    if unmapped: return None,report
    out=Template(template.size,{pos:mapped[state] for pos,state in template.blocks.items()
                               if not (omit_air and mapped[state].id=="minecraft:air")})
    return out.validate(),report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--tfc",required=True,type=Path)
    parser.add_argument("--addons",type=Path,nargs="*",default=[])
    parser.add_argument("--rock",default="limestone")
    parser.add_argument("--soil",default="fluvisol")
    parser.add_argument("--wood")
    parser.add_argument("--strip-nbt",action="store_true")
    parser.add_argument("--omit-air",action="store_true")
    parser.add_argument("--palette-index",type=int)
    parser.add_argument("--report",required=True,type=Path)
    args=parser.parse_args()
    if args.output.suffix.lower()!=".nbt": parser.error("output must have .nbt extension")
    if args.output.exists() or args.report.exists(): parser.error("output/report already exists")
    if args.output.resolve()==args.report.resolve(): parser.error("output and report must differ")
    source=read_template(args.source,args.palette_index)
    out,report=convert(source,resource_assets([args.tfc,*args.addons]),rock=args.rock,soil=args.soil,wood=args.wood,strip_nbt=args.strip_nbt,omit_air=args.omit_air)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open("x") as stream: json.dump(report,stream,indent=2)
    if out is None:
        parser.exit(2,f"{len(report['unmapped'])} unmapped states; see report; no template written\n")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as stream: stream.write(template_bytes(out))
    print(f"Wrote {len(out.blocks)} geometry blocks to {args.output}")

if __name__=="__main__":main()
