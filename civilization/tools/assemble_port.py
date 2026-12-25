"""Validate and generate manual-only placement functions for a test port.

Commands are relative to a surveyed north-facing origin. No load/tick tags,
automatic placement, terrain clearing, chunks forced, NPCs or spawn changes.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from convert_structure import check_asset, resource_assets
from template_io import State, read_template

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "datapacks/anno_port_kit"
LAYOUT = ROOT / "structures/port_prototype_layout.json"
NS = "anno1750_port"
STAGES = ("roads", "waterfront", "residential", "fields")
AIR = "minecraft:air"


def rectangle(x0, z0, x1, z1):
    if not (x0 <= x1 and z0 <= z1):
        raise ValueError("inverted rectangle")
    if (x1-x0+1)*(z1-z0+1) > 10000:
        raise ValueError("road rectangle too large")
    return {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)}


def neighbors(pos):
    x, z = pos
    return ((x-1,z),(x+1,z),(x,z-1),(x,z+1))


def reachable(cells, start):
    if start not in cells:
        raise ValueError("landing does not meet street grid")
    seen = {start}
    pending = deque([start])
    while pending:
        for p in neighbors(pending.popleft()):
            if p in cells and p not in seen:
                seen.add(p)
                pending.append(p)
    return seen


def relative(n):
    return "~" + (str(n) if n else "")


def validate_layout(layout, templates):
    if layout["schema"] != 1 or layout["walking_surface_y"] != 1:
        raise ValueError("unsupported layout schema or floor level")
    if layout["orientation"] != "north-facing waterfront":
        raise ValueError("only the surveyed north-facing orientation is supported")
    road_state = State.from_text(layout["road_state"])
    if not road_state.id.startswith("rnr:rock/gravel_road/"):
        raise ValueError("unexpected road material")
    roads = set()
    commands = {stage: [] for stage in STAGES}
    for box in layout["roads"]:
        if len(box)!=4 or any(type(n) is not int for n in box):
            raise ValueError("invalid road coordinates")
        cells = rectangle(*box)
        if roads & cells:
            raise ValueError("road rectangles overlap")
        roads |= cells
        x0,z0,x1,z1 = box
        commands["roads"].append(
            f"fill {relative(x0)} ~1 {relative(z0)} {relative(x1)} ~1 {relative(z1)} {road_state.text()}"
        )
    footprints = {}
    occupied = set()
    plot_results = []
    material_counts = Counter({road_state.id:len(roads)})
    names = set()
    entrances = set()
    landing = None
    for plot in layout["plots"]:
        name, module, anchor = plot["name"], plot["template"], plot["anchor"]
        stage = plot["stage"]
        if name in names or stage not in STAGES[1:] or module not in templates:
            raise ValueError(f"invalid or duplicate plot: {name}")
        names.add(name)
        if len(anchor)!=3 or any(type(n) is not int for n in anchor):
            raise ValueError(f"invalid anchor: {name}")
        ax,ay,az = anchor
        t = templates[module]
        w,h,d = t.size
        if t.entity_count or t.block_entity_count:
            raise ValueError(f"unexpected entity data: {name}")
        foot = rectangle(ax,az,ax+w-1,az+d-1)
        if foot & occupied or foot & roads:
            raise ValueError(f"plot overlaps another footprint or road: {name}")
        occupied |= foot
        footprints[name] = [ax,az,ax+w-1,az+d-1]
        x,z = plot["entrance"]
        if (x,z) not in foot:
            raise ValueError(f"entrance outside plot: {name}")
        lx,lz = x-ax,z-az
        floor = 1-ay
        state = t.blocks.get((lx,floor,lz))
        if state is None or state.id == AIR:
            raise ValueError(f"entrance floor missing or wrong height: {name}")
        # Inspect the threshold and two cells into each plot. A closed door
        # or gate is operable, not proof that MCA can pathfind through it.
        for depth in range(3):
            zz = lz-depth if module=="pier" else lz+depth
            lower = t.blocks.get((lx,floor+1,zz))
            upper = t.blocks.get((lx,floor+2,zz))
            support = t.blocks.get((lx,floor,zz))
            if not support or support.id == AIR:
                raise ValueError(f"entrance floor missing or wrong height: {name}")
            if lower and "/door/" in lower.id:
                if not upper or upper.id!=lower.id or dict(lower.props).get("half")!="lower" or dict(upper.props).get("half")!="upper":
                    raise ValueError(f"invalid door pair: {name}")
                continue
            if lower and lower.id!=AIR and "/fence_gate/" not in lower.id:
                raise ValueError(f"blocked entrance: {name}")
            if upper and upper.id!=AIR:
                raise ValueError(f"blocked entrance: {name}")
        if (module == "pier" and lz != d-1) or (module != "pier" and lz != 0):
            raise ValueError(f"entrance not on correct perimeter: {name}")
        approach = (x,z+1) if module=="pier" else (x,z-1)
        if approach not in roads:
            raise ValueError(f"no street approach: {name}")
        if module=="pier":
            if landing is not None:
                raise ValueError("multiple landings")
            landing = approach
        entrances.add(approach)
        counts=Counter(s.id for s in t.blocks.values() if s.id!=AIR)
        material_counts.update(counts)
        commands[stage].append(
            f"place template {NS}:{module} " + " ".join(relative(n) for n in anchor)
        )
        plot_results.append({"name":name,"template":module,"anchor":anchor,"entrance":[x,z],
                             "approach":list(approach),"stage":stage,
                             "solid_or_fixture_blocks":sum(counts.values())})
    if landing is None:
        raise ValueError("missing landing")
    seen = reachable(roads, landing)
    if seen != roads or not entrances <= seen:
        raise ValueError("disconnected road grid or entrance")
    points = occupied | roads
    report = {"orientation":layout["orientation"],"plot_count":len(plot_results),
              "road_blocks":len(roads),"reachable_road_blocks":len(seen),
              "bounds_xz":[min(x for x,z in points),min(z for x,z in points),
                           max(x for x,z in points),max(z for x,z in points)],
              "footprints":footprints,"plots":plot_results,
              "materials":dict(sorted(material_counts.items())),
              "limitations":["Static floor and street approach checks, not MCA pathfinding.",
                             "Existing terrain must be flat, supported and free of objects.",
                             "No clearing, automatic placement, furniture, NPCs or spawn changes."]}
    return report,commands


def load_inputs(layout_path=LAYOUT, kit=KIT):
    layout=json.loads(layout_path.read_text())
    templates={p.stem:read_template(p) for p in sorted((kit/f"data/{NS}/structure").glob("*.nbt"))}
    return layout,templates


def build(output, layout_path, kit, rnr):
    layout,templates = load_inputs(layout_path,kit)
    check_asset(State.from_text(layout["road_state"]),resource_assets([rnr]))
    report,commands = validate_layout(layout,templates)
    output.mkdir(parents=True,exist_ok=False)
    zip_path=output/"anno1750_port_prototype.zip"
    with ZipFile(zip_path,"x",ZIP_DEFLATED) as archive:
        for path in sorted(kit.rglob("*")):
            if path.is_file() and (path.name=="pack.mcmeta" or path.suffix==".nbt"):
                archive.write(path,path.relative_to(kit).as_posix())
        for stage,lines in commands.items():
            content="# MANUAL TEST ONLY. Survey before executing at the documented origin.\n"+"\n".join(lines)+"\n"
            archive.writestr(f"data/{NS}/function/prototype/{stage}.mcfunction",content)
    with ZipFile(zip_path) as archive:
        if archive.testzip():
            raise ValueError("damaged output archive")
        if any("/tags/" in path for path in archive.namelist()):
            raise ValueError("automatic tag unexpectedly bundled")
    (output/"placement_report.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--layout",type=Path,default=LAYOUT)
    p.add_argument("--kit",type=Path,default=KIT)
    p.add_argument("--rnr",type=Path,required=True)
    a=p.parse_args()
    report=build(a.output,a.layout,a.kit,a.rnr)
    print(json.dumps({k:report[k] for k in ("plot_count","road_blocks","reachable_road_blocks","bounds_xz")},indent=2))


if __name__=="__main__":
    main()
