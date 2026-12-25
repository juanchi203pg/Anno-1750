"""Audit install candidates without executing or modifying their JAR files.

Pass JARs in resource priority order, lowest first. This approximates ordinary
resource resolution, not NeoForge conditional resources, tag merges, mixins or
the runtime registries. Findings are review gates, never automatic removals.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from zipfile import ZipFile
from structure_audit import read_template, walk, inventory_data

CATEGORIES={"worldgen/structure_set","worldgen/structure","worldgen/template_pool",
            "worldgen/processor_list","tags/worldgen/biome","loot_table"}
FANTASY=re.compile(r"(^|[:/_])(?:zombie|skeleton|creeper|witch|phantom|enderman|blaze|reaper|spawner|enchant(?:ed|ing)?|totem|potion|nether|end_city|stronghold|magic)(?:$|[:/_])",re.I)
REWARD=re.compile(r"(^|[:/_])(?:diamond|emerald|gold_ingot|iron_ingot|netherite|ancient_debris|kaolin_clay|ore|metal)(?:$|[:/_])",re.I)


def resource(path):
    bits=path.split("/")
    if len(bits)<4 or bits[0]!="data": return None
    ns=bits[1]
    rest="/".join(bits[2:])
    if rest.startswith("structure/") and rest.endswith(".nbt"):
        return "template",ns+":"+rest[len("structure/"):-4]
    if rest.startswith("worldgen/biome/") and rest.endswith(".json"):
        return "biome",ns+":"+rest[len("worldgen/biome/"):-5]
    for cat in CATEGORIES:
        if rest.startswith(cat+"/") and rest.endswith(".json"):
            return cat,ns+":"+rest[len(cat)+1:-5]
    return None


def inspect(jars):
    assets={}
    duplicates=defaultdict(list)
    warnings=[]
    files_per_jar={}
    def warn(code,owner,rid,detail):
        warnings.append({"code":code,"jar":owner,"resource":rid,"detail":detail})
    for jar in jars:
        count=Counter()
        with ZipFile(jar) as z:
            for name in z.namelist():
                key=resource(name)
                if not key: continue
                cat,rid=key
                count[cat]+=1
                if key in assets: duplicates[f"{cat}:{rid}"].append(assets[key][0])
                # Runtime biome JSON assets are needed as IDs only.
                try:
                    raw=None if cat=="biome" else (read_template(z.read(name)) if cat=="template" else json.loads(z.read(name)))
                except (ValueError,KeyError,TypeError,IndexError,OSError) as exc:
                    warn("unreadable",jar.name,rid,str(exc));continue
                assets[key]=(jar.name,raw)
        files_per_jar[jar.name]=dict(count)

    present=set(assets)
    def ref(owner,where,category,rid):
        if not isinstance(rid,str): return
        if ":" not in rid: rid="minecraft:"+rid
        # Vanilla resources are not in the provided JAR set; no false claim
        # that every vanilla id exists. External refs must receive review.
        if not rid.startswith("minecraft:") and (category,rid) not in present:
            warn("unresolved_reference",owner,where,f"{category} {rid}")
    for (cat,rid),(owner,data) in sorted(assets.items()):
        if cat=="worldgen/structure_set":
            placement=data.get("placement",{})
            if placement.get("type")=="minecraft:random_spread":
                salt=placement.get("salt")
                spacing,separation=placement.get("spacing"),placement.get("separation")
                if type(salt) is not int or not 0<=salt<=2**31-1:
                    warn("salt_range",owner,rid,str(salt))
                if type(spacing) is not int or type(separation) is not int or not 0<=separation<spacing<=4096:
                    warn("placement_range",owner,rid,str(placement))
            exclusion=placement.get("exclusion_zone",{})
            if exclusion.get("other_set"): ref(owner,rid,"worldgen/structure_set",exclusion["other_set"])
            for item in data.get("structures",[]):
                ref(owner,rid,"worldgen/structure",item.get("structure"))
                if FANTASY.search(str(item.get("structure",""))):
                    warn("fantasy_structure_candidate",owner,rid,item["structure"])
        elif cat=="worldgen/structure":
            ref(owner,rid,"worldgen/template_pool",data.get("start_pool"))
            biomes=data.get("biomes",[])
            if isinstance(biomes,str): biomes=[biomes]
            for b in biomes:
                if b.startswith("#"): ref(owner,rid,"tags/worldgen/biome",b[1:])
                else: ref(owner,rid,"biome",b)
            if FANTASY.search(rid): warn("fantasy_structure_candidate",owner,rid,"name heuristic")
        elif cat=="tags/worldgen/biome":
            for val in data.get("values",[]):
                ident=val.get("id") if isinstance(val,dict) else val
                if not isinstance(ident,str): continue
                if ident.startswith("#"): ref(owner,rid,"tags/worldgen/biome",ident[1:])
                else: ref(owner,rid,"biome",ident)
        elif cat=="worldgen/template_pool":
            ref(owner,rid,"worldgen/template_pool",data.get("fallback"))
            for n in walk(data):
                if isinstance(n.get("location"),str): ref(owner,rid,"template",n["location"])
                if isinstance(n.get("processors"),str): ref(owner,rid,"worldgen/processor_list",n["processors"])
        elif cat=="template":
            # Entities, explicit stacks and loot table IDs were parsed from real NBT.
            for entity in data["entities"]:
                if FANTASY.search(entity): warn("fantasy_entity",owner,rid,entity)
            for palette in data["palettes"]:
                for ident in palette:
                    if FANTASY.search(ident) or "command_block" in ident:
                        warn("review_template_block",owner,rid,ident)
            for item in data["item_stack_ids"]:
                if FANTASY.search(item) or REWARD.search(item): warn("review_embedded_reward",owner,rid,item)
            for loot in data["loot_tables"]:
                ref(owner,rid,"loot_table",loot)
        elif cat=="worldgen/processor_list":
            contents=inventory_data(data)
            for item in contents["item_stack_ids"]:
                if FANTASY.search(item) or REWARD.search(item): warn("review_processor_reward",owner,rid,item)
        elif cat=="loot_table":
            # Avoid reporting basic TFC block loot (e.g. ore blocks) as structure loot.
            if "/chests/" not in rid and not rid.split(":",1)[1].startswith("chests/"): continue
            for n in walk(data):
                ident=n.get("name")
                if isinstance(ident,str) and (FANTASY.search(ident) or REWARD.search(ident)):
                    warn("review_chest_reward",owner,rid,ident)
    return {"jars":files_per_jar,"effective_resources":dict(Counter(cat for cat,rid in assets)),
            "overlapping_resources":{k:v for k,v in sorted(duplicates.items())},"finding_counts":dict(Counter(w["code"] for w in warnings)),
            "findings":warnings}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("jars",type=Path,nargs="+")
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():p.error("report must be a fresh file")
    report=inspect(args.jars)
    with args.out.open("x") as file:json.dump(report,file,indent=2)
    print(json.dumps({"findings":report["finding_counts"],"effective_resources":report["effective_resources"]},indent=2))

if __name__=="__main__":main()
