import unittest
from baseline import split,grade,dcg
class Tests(unittest.TestCase):
    def test_labels(self):
        self.assertEqual([grade(i) for i in [2.5,3,3.5,4,5]],[0,1,1,2,2])
    def test_temporal_group(self):
        rows=[(1,1,5,1),(1,2,4,1),(1,3,3,2),(1,4,5,3),(1,5,4,4),(1,6,2,5)]
        p=split(rows)
        self.assertEqual(len(p["train"]),4)
        self.assertEqual(len(p["validation"]),1)
    def test_gain(self):
        self.assertAlmostEqual(dcg([2,1,0]),3+1/1.584962500721156)
if __name__=="__main__":unittest.main()
