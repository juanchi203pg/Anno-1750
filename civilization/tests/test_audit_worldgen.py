import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from audit_worldgen import inspect,resource

class WorldgenAuditTests(unittest.TestCase):
    def test_resource_paths(self):
        self.assertEqual(resource("data/tfc_ruins/worldgen/structure_set/ruins.json"),("worldgen/structure_set","tfc_ruins:ruins"))
        self.assertEqual(resource("data/example/structure/port/warehouse.nbt"),("template","example:port/warehouse"))
        self.assertIsNone(resource("assets/tfc/blockstates/example.json"))

    def test_synthetic_provider_flags_and_overrides(self):
        path="data/test/worldgen/structure_set/settlements.json"
        with TemporaryDirectory() as d:
            base=Path(d)/"base.jar";over=Path(d)/"compat.jar"
            with ZipFile(base,"w") as z:
                z.writestr(path,json.dumps({"structures":[{"structure":"test:nether_tower","weight":1}],"placement":{"type":"minecraft:random_spread","salt":3000000000,"spacing":32,"separation":8}}))
                z.writestr("data/test/loot_table/chests/treasure.json",json.dumps({"pools":[{"entries":[{"name":"minecraft:diamond"}]}]}))
            a=inspect([base])
            self.assertEqual(a["finding_counts"]["salt_range"],1)
            self.assertEqual(a["finding_counts"]["unresolved_reference"],1)
            self.assertEqual(a["finding_counts"]["fantasy_structure_candidate"],1)
            self.assertEqual(a["finding_counts"]["review_chest_reward"],1)
            with ZipFile(over,"w") as z:
                z.writestr(path,json.dumps({"structures":[{"structure":"test:port","weight":1}],"placement":{"type":"minecraft:random_spread","salt":123,"spacing":64,"separation":16}}))
                z.writestr("data/test/worldgen/structure/port.json",json.dumps({"type":"minecraft:jigsaw","biomes":"minecraft:plains"}))
            b=inspect([base,over])
            self.assertNotIn("salt_range",b["finding_counts"])
            self.assertNotIn("fantasy_structure_candidate",b["finding_counts"])
            self.assertNotIn("unresolved_reference",b["finding_counts"])
            self.assertIn("worldgen/structure_set:test:settlements",b["overlapping_resources"])

if __name__=="__main__":unittest.main()
