import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from reconciliation import account, reconcile, CheckError

BASE = Path(__file__).parent / "fixtures"
OK = (1,"unchanged",["as_received"])

class TestRows(unittest.TestCase):
    def test_example(self):
        result = reconcile(BASE/"sample.csv",BASE/"outcomes.csv","R01")
        self.assertEqual(result,json.loads((BASE/"example.json").read_text()))
        self.assertNotIn("F01",str(result))
    def test_missing(self):
        self.assertRaises(CheckError, account, [1,2],[OK])
    def test_duplicate_masks_missing(self):
        self.assertRaises(CheckError, account, [1,2],[OK,OK])
    def test_wrong_id_same_count(self):
        self.assertRaises(CheckError, account, [2],[OK])
    def test_source_duplicate(self):
        self.assertRaises(CheckError, account, [1,1],[OK])
    def test_no_reason(self):
        self.assertRaises(CheckError, account, [1],[(1,"quarantined",[])])
    def test_no_free_text(self):
        self.assertRaises(CheckError, account,[1],[(1,"corrected",["private details"])])
    def test_multiple_fixes_count_once(self):
        _, counts = account([1], [(1,"corrected",["unit_converted","variety_mapped"])])
        self.assertEqual(counts["corrected"],1)
    def test_wrong_state(self):
        self.assertRaises(CheckError, account,[1],[(1,"corrected",["test_row"])])
    def test_multiline_and_blank(self):
        with TemporaryDirectory() as d:
            a,b = Path(d)/"a",Path(d)/"b"
            a.write_text('a,b\n"two\nlines",2\n\n1,2,3\n')
            b.write_text("record_no,outcome,reasons\n1,unchanged,as_received\n2,quarantined,blank_row\n3,quarantined,wrong_field_count\n")
            self.assertEqual(reconcile(a,b,"R02")["counts"]["source"],3)
            b.write_text(b.read_text().replace("quarantined,blank_row","unchanged,as_received"))
            self.assertRaises(CheckError,reconcile,a,b,"R02")
    def test_empty(self):
        self.assertRaises(CheckError,account,[],[])

if __name__ == "__main__":
    unittest.main()
