"""Generate original, geometry-only port starter structures as a datapack.

No third-party templates or Minecraft world files are copied. Dimensions are
in blocks; use a disposable, surveyed TFC plot for manual placement.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from template_io import State, Template, template_bytes, read_template
from convert_structure import resource_assets, check_asset

AIR=State("minecraft:air")


class Building:
    def __init__(self, width, height, length, rock, wood, roof, soil):
        self.template=Template((width,height,length),{})
        self.width,self.height,self.length=width,height,length
        self.rock,self.wood,self.roof,self.soil=rock,wood,roof,soil

    def set(self,x,y,z,ident,**properties):
        if not (0<=x<self.width and 0<=y<self.height and 0<=z<self.length):
            raise ValueError(f"out of bounds: {(x,y,z)}")
        state=State(ident,tuple(sorted((k,str(v).lower()) for k,v in properties.items())))
        self.template.blocks[x,y,z]=state

    def fill(self,x1,y1,z1,x2,y2,z2,ident,**props):
        for y in range(y1,y2+1):
            for x in range(x1,x2+1):
                for z in range(z1,z2+1):
                    self.set(x,y,z,ident,**props)

    @property
    def brick(self): return "tfc:rock/bricks/"+self.rock
    @property
    def plank(self): return "tfc:wood/planks/"+self.wood
    @property
    def log(self): return "tfc:wood/stripped_log/"+self.wood
    @property
    def infill(self): return "tfc:mud_bricks/"+self.soil
    @property
    def shingle(self): return "rnr:wood/shingles/"+self.roof

    def door(self,x,z,*,facing="north",hinge="left"):
        for y,half in ((2,"lower"),(3,"upper")):
            self.set(x,y,z,"tfc:wood/door/"+self.wood,facing=facing,half=half,hinge=hinge,open=False,powered=False)

    def window(self,x,y,z,*,axis):
        # Deliberately retain vanilla glass panes as static architectural glass;
        # actual recipes and trade are owned by Department III.
        props=dict(north=False,east=False,south=False,west=False,waterlogged=False)
        for f in (("east","west") if axis=="x" else ("north","south")): props[f]=True
        self.set(x,y,z,"minecraft:glass_pane",**props)

    def house(self,wall_top,*,door_width=1,front_open=False):
        # The template includes a one-block roof overhang on x and z.
        left,right,front,back=1,self.width-2,1,self.length-2
        center=self.width//2
        # Base and floor only under footprint. Air clears room but not exterior.
        self.fill(left,0,front,right,0,back,self.brick)
        self.fill(left,1,front,right,1,back,self.plank)
        self.fill(left+1,2,front+1,right-1,wall_top,back-1,AIR.id)
        for y in range(2,wall_top+1):
            for x in range(left,right+1):
                for z in (front,back):
                    self.set(x,y,z,self.infill)
            for z in range(front+1,back):
                for x in (left,right):
                    self.set(x,y,z,self.infill)
        # Structural posts, horizontal sill and wall plates.
        for x in (left,right):
            for z in (front,back):
                self.fill(x,2,z,x,wall_top,z,self.log,axis="y")
        for x in range(left,right+1):
            for z in (front,back):
                self.set(x,wall_top,z,self.log,axis="x")
        for z in range(front+1,back):
            for x in (left,right):
                self.set(x,wall_top,z,self.log,axis="z")
        for z in range(front+3,back,4):
            for x in (left,right):
                self.fill(x,2,z,x,wall_top-1,z,self.log,axis="y")
        # Gable fillers and sloped roof, ridge parallel to z.
        for x in range(self.width):
            rise=min(x,self.width-1-x)
            y=wall_top+1+rise
            if y>=self.height: raise ValueError("roof exceeds template")
            for z in range(self.length):
                if x==center:
                    self.set(x,y,z,self.shingle)
                    if y+1<self.height:
                        self.set(x,y+1,z,self.shingle+"_slab",type="bottom",waterlogged=False)
                else:
                    self.set(x,y,z,self.shingle+"_stairs",facing="east" if x<center else "west",half="bottom",shape="straight",waterlogged=False)
                if left<=x<=right and front<=z<=back:
                    if z in (front,back):
                        self.fill(x,wall_top+1,z,x,y-1,z,self.plank)
                    else:
                        self.fill(x,wall_top+1,z,x,y-1,z,AIR.id)
        # One or two openings. Front threshold is at floor height.
        first=center-door_width//2
        if front_open:
            self.fill(first,2,front,first+door_width-1,wall_top-1,front,AIR.id)
        elif door_width==2:
            self.door(first,front,hinge="left")
            self.door(first+1,front,hinge="right")
        else: self.door(center,front)
        for x in range(first,first+door_width):
            self.set(x,1,0,self.brick)
        # A back window and paired side openings, separated from structural posts.
        for x in (center-2,center+2):
            for y in (3,):
                self.window(x,y,back,axis="x")
        for z in (front+2,back-2):
            for x in (left,right):
                self.window(x,3,z,axis="z")
        return self.template.validate()


def warehouse(rock,wood,roof,soil):
    b=Building(15,15,13,rock,wood,roof,soil)
    t=b.house(6,door_width=3,front_open=True)
    # Internal support posts, empty dry storage bays and an overhead timber beam.
    for x in (4,10):
        for z in (4,8):
            b.fill(x,2,z,x,5,z,b.log,axis="y")
        b.fill(x,6,2,x,6,10,b.log,axis="z")
    return t.validate()


def cottage(rock,wood,roof,soil):
    b=Building(9,11,9,rock,wood,roof,soil)
    t=b.house(5)
    # A partition with a doorway connects front room and back sleeping alcove.
    # No beds or valuable placed items are bundled: NPC qualification comes later.
    for x in (2,3,5,6):
        b.fill(x,2,4,x,4,4,b.plank)
    b.fill(4,4,4,4,4,4,b.log,axis="x")
    return t.validate()


def workshop(rock,wood,roof,soil):
    b=Building(11,12,11,rock,wood,roof,soil)
    t=b.house(5,door_width=3,front_open=True)
    # Stone floor under the work area (not a forge; machines are not granted).
    b.fill(2,1,5,8,1,8,b.brick)
    for x in (3,7):
        b.fill(x,2,7,x,4,7,b.log,axis="y")
    b.fill(3,5,7,7,5,7,b.log,axis="x")
    return t.validate()


def pier(rock,wood,roof,soil):
    b=Building(7,6,13,rock,wood,roof,soil)
    # 3-block pilings beneath y=4 deck. Manually survey actual depth.
    for x in (1,5):
        for z in (1,5,9,11):
            b.fill(x,0,z,x,5,z,"tfc:wood/log/"+wood,axis="y")
    b.fill(0,4,0,6,4,12,b.plank)
    # Rails deliberately leave the quay end and seaward gangway open.
    for x in (0,6):
        for z in range(1,12):
            b.set(x,5,z,"tfc:wood/fence/"+wood,north=z>1,south=z<11,east=False,west=False,waterlogged=False)
    return b.template.validate()


def tavern(rock,wood,roof,soil):
    b=Building(17,20,13,rock,wood,roof,soil)
    t=b.house(9,door_width=2)
    # Upper room shell and stair access. Leave a safe two-block-wide stairwell.
    b.fill(2,5,2,14,5,10,b.plank)
    for x in (3,4):
        for z in range(3,7):
            for y in range(5,8):
                b.set(x,y,z,AIR.id)
            b.set(x,2+z-3,z,b.plank+"_stairs",facing="south",half="bottom",shape="straight",waterlogged=False)
    # Landing and a partition for wing separation, with generous access.
    for x in range(6,15):
        if x not in (8,9):
            b.fill(x,6,7,x,8,7,b.plank)
    # Guard rail surrounding the open stairwell, except at the landing.
    for z in range(3,7):
        b.set(2,6,z,"tfc:wood/fence/"+wood,north=z>3,south=z<6,east=False,west=False,waterlogged=False)
        b.set(5,6,z,"tfc:wood/fence/"+wood,north=z>3,south=z<6,east=False,west=False,waterlogged=False)
    for z in (3,9):
        for x in (1,15):
            b.window(x,7,z,axis="z")
    return t.validate()


def assembly_hall(rock,wood,roof,soil):
    # Neutral communal building; religion and symbols remain unapproved.
    b=Building(13,14,11,rock,wood,roof,soil)
    t=b.house(6,door_width=2)
    # Low speakers' platform; no religious or political symbols.
    b.fill(3,2,8,9,2,8,b.plank)
    for x in (3,9):
        b.fill(x,2,3,x,5,3,b.log,axis="y")
    return t.validate()


def market(rock,wood,roof,soil):
    b=Building(15,8,9,rock,wood,roof,soil)
    # Open all sides, with two shelter aisles and an uncovered central lane.
    b.fill(0,0,0,14,0,8,"rnr:rock/flagstones/"+rock)
    for left,right in ((1,5),(9,13)):
        for x in (left,right):
            for z in (1,7):
                b.fill(x,1,z,x,4,z,b.log,axis="y")
        for x in range(left-1,right+2):
            b.fill(x,5,0,x,5,8,b.shingle)
        for x in (left+1,right-1):
            b.fill(x,1,2,x,1,6,b.plank)
        b.fill(left,4,1,right,4,1,b.log,axis="x")
        b.fill(left,4,7,right,4,7,b.log,axis="x")
    return b.template.validate()


def farm_plot(rock,wood,roof,soil):
    # Empty field and paddock geometry only. Crop planting and irrigation must
    # follow the selected site's TFC climate and soil moisture.
    b=Building(15,4,13,rock,wood,roof,soil)
    b.fill(0,0,0,14,0,12,"tfc:dirt/"+soil)
    b.fill(7,0,0,7,0,12,"rnr:rock/gravel_road/"+rock)
    for x in range(15):
        for z in (0,12):
            if z==0 and x==7: continue
            b.set(x,1,z,"tfc:wood/fence/"+wood,north=z==12 and x in (0,14),south=z==0 and x in (0,14),east=x<14,west=x>0,waterlogged=False)
    for z in range(1,12):
        for x in (0,14):
            b.set(x,1,z,"tfc:wood/fence/"+wood,north=True,south=True,east=False,west=False,waterlogged=False)
    b.set(7,1,0,"tfc:wood/fence_gate/"+wood,facing="north",in_wall=False,open=False,powered=False)
    return b.template.validate()


MODULES={"warehouse":warehouse,"cottage":cottage,"workshop":workshop,"pier":pier,
         "tavern":tavern,"assembly_hall":assembly_hall,"market":market,"farm_plot":farm_plot}


def create_pack(output,assets,*,rock="limestone",wood="oak",roof="pine",soil="fluvisol"):
    if output.exists(): raise FileExistsError(output)
    manifest={}
    with TemporaryDirectory(prefix="anno_port_") as directory:
        root=Path(directory)
        data=root/"data/anno1750_port/structure"
        data.mkdir(parents=True)
        (root/"pack.mcmeta").write_text(json.dumps({"pack":{"pack_format":48,"description":"Anno 1750 — original modular port kit (experimental)"}},indent=2)+"\n")
        for name,generator in MODULES.items():
            template=generator(rock,wood,roof,soil)
            for state in set(template.blocks.values()):
                if state.id.startswith(("tfc:","rnr:")): check_asset(state,assets)
                elif state.id not in ("minecraft:air","minecraft:glass_pane"):
                    raise ValueError(f"unexpected vanilla block {state.id}")
            path=data/(name+".nbt")
            path.write_bytes(template_bytes(template))
            # Round-trip all geometry to detect encoding or ordering failures.
            decoded=read_template(path)
            if decoded.blocks!=template.blocks or decoded.size!=template.size:
                raise ValueError(f"roundtrip failed for {name}")
            counts=Counter(state.id for state in template.blocks.values())
            manifest[name]={"id":"anno1750_port:"+name,"dimensions":template.size,
                            "solid_or_fixture_blocks":sum(n for block,n in counts.items() if block!=AIR.id),
                            "air_blocks":counts.get(AIR.id,0),"materials":dict(sorted(counts.items()))}
        output.parent.mkdir(parents=True,exist_ok=True)
        with ZipFile(output,"x",ZIP_DEFLATED) as zip:
            for p in sorted(root.rglob("*")):
                if p.is_file(): zip.write(p,p.relative_to(root).as_posix())
    with ZipFile(output) as z:
        if z.testzip(): raise ValueError("corrupt pack")
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--tfc",required=True,type=Path)
    p.add_argument("--rnr",required=True,type=Path)
    p.add_argument("--rock",default="limestone")
    p.add_argument("--wood",default="oak")
    p.add_argument("--roof",default="pine")
    p.add_argument("--soil",default="fluvisol")
    args=p.parse_args()
    result=create_pack(args.output,resource_assets([args.tfc,args.rnr]),rock=args.rock,wood=args.wood,roof=args.roof,soil=args.soil)
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
