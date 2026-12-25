import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from template_io import State, Template, read_template, template_bytes, decode_varints, field, compound, string, int32, list_of
from convert_structure import convert_state, convert, properties_for, check_asset
from build_port_kit import MODULES, create_pack, warehouse, cottage, workshop

def state(text):
    return State.from_text(text)

class TemplateTests(unittest.TestCase):
    def test_structure_roundtrip(self):
        src=Template((2,1,1),{(0,0,0):state("minecraft:oak_log[axis=x]"),(1,0,0):state("minecraft:air")})
        with TemporaryDirectory() as d:
            p=Path(d)/"test.nbt";p.write_bytes(template_bytes(src))
            self.assertEqual(read_template(p).blocks,src.blocks)
            self.assertEqual(read_template(p).size,src.size)

    def test_varints(self):
        self.assertEqual(decode_varints(bytes([0,1,128,1,2]),4),[0,1,128,2])
        for raw,count in [(bytes([128]),1),(bytes([0,0]),1),(bytes([255,255,255,255,255,0]),1)]:
            with self.assertRaises(ValueError):decode_varints(raw,count)

    def test_sponge_v2_and_v3_index_order(self):
        import struct
        palette=compound([field(3,"minecraft:stone",int32(0)),field(3,"minecraft:oak_planks",int32(1))])
        raw=bytes([0,1,0,0,0,0,1,0])
        byte_array=int32(len(raw))+raw
        common=[field(3,"DataVersion",int32(3955))]
        common += [field(2,k,struct.pack(">h",2)) for k in ("Width","Height","Length")]
        with TemporaryDirectory() as d:
            for version in (2,3):
                p=Path(d)/f"test{version}.schem"
                if version==2:
                    body=compound([field(3,"Version",int32(2)),*common,field(10,"Palette",palette),field(7,"BlockData",byte_array)])
                else:
                    body=compound([field(10,"Schematic",compound([field(3,"Version",int32(3)),*common,field(10,"Blocks",compound([field(10,"Palette",palette),field(7,"Data",byte_array)]))]))])
                p.write_bytes(field(10,"",body))
                t=read_template(p)
                self.assertEqual(t.size,(2,2,2))
                self.assertEqual(t.blocks[(1,0,0)].id,"minecraft:oak_planks")
                self.assertEqual(t.blocks[(0,1,1)].id,"minecraft:oak_planks")
                self.assertEqual(t.blocks[(0,0,1)].id,"minecraft:stone")

    def test_reject_bad_state(self):
        with self.assertRaises(ValueError):state("minecraft:oak_log[axis=x,axis=y]")
        with self.assertRaises(ValueError):Template((1,1,1),{(1,0,0):state("minecraft:air")}).validate()

class ConversionTests(unittest.TestCase):
    def test_geometry_mapping(self):
        cases={
            "minecraft:oak_stairs[facing=east,half=top,shape=straight,waterlogged=false]":"tfc:wood/planks/oak_stairs[facing=east,half=top,shape=straight,waterlogged=false]",
            "minecraft:stripped_spruce_log[axis=z]":"tfc:wood/stripped_log/spruce[axis=z]",
            "minecraft:stone_brick_wall[east=low,north=none,south=none,up=true,waterlogged=false,west=tall]":"tfc:rock/bricks/limestone_wall[east=low,north=none,south=none,up=true,waterlogged=false,west=tall]",
            "minecraft:cobblestone":"tfc:rock/cobble/limestone",
            "minecraft:crafting_table":"tfc:wood/workbench/oak",
        }
        for source,dest in cases.items():
            with self.subTest(source=source):
                self.assertEqual(convert_state(state(source)),state(dest))

    def test_unknown_fails_without_output(self):
        t=Template((1,1,1),{(0,0,0):state("minecraft:diamond_block")})
        output,report=convert(t,{})
        self.assertIsNone(output)
        self.assertIn("minecraft:diamond_block",report["unmapped"])

    def test_strip_requires_opt_in(self):
        t=Template((1,1,1),{(0,0,0):state("minecraft:air")},block_entity_count=1,entity_count=2)
        with self.assertRaises(ValueError):convert(t,{})
        out,report=convert(t,{},strip_nbt=True,omit_air=True)
        self.assertEqual(out.blocks,{})
        self.assertEqual(out.block_entity_count,0)
        self.assertEqual(report["entities_discarded"],2)

    def test_missing_asset_blocks_conversion(self):
        t=Template((1,1,1),{(0,0,0):state("minecraft:oak_planks")})
        out,report=convert(t,{})
        self.assertIsNone(out)
        self.assertIn("missing blockstate asset",report["unmapped"]["minecraft:oak_planks"]["reason"])

    def test_multipart_boolean_not_exhaustive(self):
        asset={"multipart":[{"when":{"north":"true"},"apply":{}}]}
        self.assertEqual(properties_for(asset)["north"],{"true","false"})
        check_asset(state("tfc:wood/fence/oak[north=false]"),{"tfc:wood/fence/oak":asset})

class PortTests(unittest.TestCase):
    def test_entry_clearances(self):
        for build in (warehouse,cottage,workshop):
            t=build("limestone","oak","pine","fluvisol")
            x=t.size[0]//2
            for y in (2,3):
                # door or air at the entrance, and a clear walkable cell inside.
                self.assertIn(t.blocks[(x,y,1)].id,("minecraft:air","tfc:wood/door/oak"))
                self.assertEqual(t.blocks[(x,y,2)].id,"minecraft:air")
            self.assertEqual(t.blocks[(x,1,2)].id,"tfc:wood/planks/oak")

    def test_original_pack_has_all_roundtrippable_modules(self):
        assets={}
        for build in MODULES.values():
            t=build("limestone","oak","pine","fluvisol")
            for value in t.blocks.values():
                if value.id.startswith(("tfc:","rnr:")):assets[value.id]={"variants":{"":{}}}
        with TemporaryDirectory() as d:
            zip=Path(d)/"test.zip"
            manifest=create_pack(zip,assets)
            self.assertEqual(set(manifest),set(MODULES))
            with ZipFile(zip) as archive:
                self.assertEqual(len(archive.namelist()),len(MODULES)+1)
                self.assertEqual(archive.testzip(),None)

if __name__=="__main__":unittest.main()
