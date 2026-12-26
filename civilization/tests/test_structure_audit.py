import gzip
import struct
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from structure_audit import NBT, inventory_data


class AuditTests(unittest.TestCase):
    def test_plain_and_gzip_nbt(self):
        root = b'\x0a\x00\x00\x03\x00\x01x' + struct.pack(">i", 123) + b'\x00'
        self.assertEqual(NBT(root).root(), {"x": 123})
        self.assertEqual(NBT(gzip.compress(root)).root(), {"x": 123})

    def test_truncated_rejected(self):
        with self.assertRaises(ValueError):
            NBT(b'\x0a\x00\x00\x03').root()

    def test_inventory_recursion(self):
        value = {"nbt": {"Items": [{"id": "tfc:straw", "count": 5}],
                         "LootTable": "example:chests/basic"}}
        self.assertEqual(inventory_data(value),
                         {"item_stack_ids": {"tfc:straw": 1}, "loot_tables": ["example:chests/basic"]})


if __name__ == "__main__":
    unittest.main()
