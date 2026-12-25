"""Run with python test_overlap.py in this folder. MIT."""
from pathlib import Path
import unittest
from overlap_check import overlaps
ROOT = Path(__file__).resolve().parent
DATA = (ROOT/"examples/main.srt").read_text(encoding="utf-8")
GOOD = (ROOT/"examples/comparison.srt").read_text(encoding="utf-8")

class Tests(unittest.TestCase):
    def test_example(self): self.assertEqual(overlaps(DATA), [(1, 2, 200)])
    def test_clean(self): self.assertEqual(overlaps(GOOD), [])
    def test_bom_crlf(self): self.assertEqual(overlaps("\ufeff"+DATA.replace("\n","\r\n")), [(1, 2, 200)])
    def test_touch(self): self.assertEqual(overlaps(DATA.replace("02,800","03,000")), [])
    def test_bad_time(self): self.assertRaises(ValueError, overlaps, DATA.replace("02,800","62,800"))
    def test_collapsed(self): self.assertRaises(ValueError, overlaps, DATA.replace("\n\n","\n"))
    def test_empty(self): self.assertRaises(ValueError, overlaps, "   ")
    def test_negative(self): self.assertRaises(ValueError, overlaps, DATA.replace("03,000","00,900"))
    def test_nested(self):
        extra = "\n\n3\n00:00:05,200 --> 00:00:05,500\nStop."
        self.assertEqual(overlaps(DATA.strip().replace("03,000","09,000")+extra), [(1,2,2200),(1,3,300)])

if __name__ == "__main__":
    unittest.main()
