import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from assemble_port import load_inputs, validate_layout, ROOT, KIT, NS, STAGES

class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout,cls.templates=load_inputs()

    def test_connected_original_layout_matches_report(self):
        report,commands=validate_layout(self.layout,self.templates)
        self.assertEqual(report["plot_count"],14)
        self.assertEqual(report["road_blocks"],846)
        self.assertEqual(report["road_blocks"],report["reachable_road_blocks"])
        self.assertEqual(report["bounds_xz"],[0,-13,80,54])
        self.assertEqual(report,json.loads((ROOT/"structures/port_prototype_report.json").read_text()))
        self.assertEqual(sum(len(commands[s]) for s in STAGES[1:]),14)

    def test_generated_functions_match_committed_functions(self):
        _,commands=validate_layout(self.layout,self.templates)
        dir=KIT/f"data/{NS}/function/prototype"
        for stage,lines in commands.items():
            with self.subTest(stage=stage):
                actual=[line for line in (dir/f"{stage}.mcfunction").read_text().splitlines() if not line.startswith("#")]
                self.assertEqual(lines,actual)
        self.assertFalse(any("tags" in path.parts for path in KIT.rglob("*")))

    def test_reject_overlapping_plots(self):
        layout=copy.deepcopy(self.layout)
        layout["plots"][2]["anchor"]=layout["plots"][1]["anchor"]
        with self.assertRaisesRegex(ValueError,"overlap"):
            validate_layout(layout,self.templates)

    def test_reject_floor_mismatch(self):
        layout=copy.deepcopy(self.layout)
        layout["plots"][3]["anchor"][1]=0
        with self.assertRaisesRegex(ValueError,"entrance floor"):
            validate_layout(layout,self.templates)

    def test_reject_missing_approach(self):
        layout=copy.deepcopy(self.layout)
        layout["roads"].pop(1)
        with self.assertRaisesRegex(ValueError,"no street approach"):
            validate_layout(layout,self.templates)

    def test_reject_road_overlap(self):
        layout=copy.deepcopy(self.layout)
        layout["roads"].append(layout["roads"][0])
        with self.assertRaisesRegex(ValueError,"road rectangles overlap"):
            validate_layout(layout,self.templates)

    def test_reject_disconnected_road(self):
        layout=copy.deepcopy(self.layout)
        layout["roads"].append([90,90,91,91])
        with self.assertRaisesRegex(ValueError,"disconnected"):
            validate_layout(layout,self.templates)

if __name__=="__main__":
    unittest.main()
