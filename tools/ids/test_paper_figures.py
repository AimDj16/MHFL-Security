import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_messages as w  # noqa: E402
import paper_figures as p  # noqa: E402
from test_image_messages import Messages  # noqa: E402


class Figures(unittest.TestCase):
    def setUp(self):
        Messages.setUp(self)

    def test_course(self):
        for d, last in (('ton-iot', 256), ('fashion-mnist', 192)):
            x = p.course(self.all, d, p.HS)
            self.assertEqual((len(x), x[-1][0]), (last // 8, last))
            self.assertAlmostEqual(x[11][1], 20.2)                                             # rounds 89 to 96: 20 plus 0 to 0.4 over the seeds
            self.assertAlmostEqual(x[-1][1], 10.1)                                             # halved after round 128

    def test_gaps(self):
        x = p.gaps(self.all, 'sign_flip-20')
        self.assertTrue(all(abs(v - 12) < 1e-9 for v in x['ton-iot'][p.HS]))
        self.assertIsNone(x['cifar10'][p.HSM][0])                                              # collapsed

    def test_forest_uses_the_claim(self):
        self.assertTrue(p.forest([1, 1.1, 1, 1.1, 1], [2, 2.1, 2, 2.1, 2])[3])
        self.assertFalse(p.forest([1, 1.1, 1, 1.1, 1], [2, -2.1, 2, 2.1, 2])[3])


del Messages                                                                                   # its own tests run in its own file

if __name__ == '__main__':
    unittest.main()
