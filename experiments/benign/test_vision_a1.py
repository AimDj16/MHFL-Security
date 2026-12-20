"""Offline tests. All images and targets are synthetic."""
import unittest
from unittest.mock import patch

import numpy as np
import torch
import vision_a1 as a1
from torch_device import arrays


def fixture(width=784, **kw):
    x = np.random.default_rng(1).random((40, width), dtype=np.float32)
    data = x, np.arange(40) % 10, x[:10].copy(), np.arange(10), "fixture"
    params = dict(source=2, target=4, master_seed=42, fraction=.5)
    with patch.object(a1, "load_images", return_value=data):
        return a1.TargetedLabelFlipClientAttackFactory(
            "cifar10" if width == 3072 else "fashion-mnist", ".", **(params | kw))


class VisionTests(unittest.TestCase):
    def test_optional_loaders(self):
        from importlib.util import find_spec
        if not find_spec("torchvision"):
            self.skipTest("Optional torchvision unavailable")
        for name, cls, n, shape in [("mnist","MNIST",60000,(28,28)), ("cifar10","CIFAR10",50000,(32,32,3))]:
            with patch("torchvision.datasets." + cls) as loader:
                loader.return_value.data = np.broadcast_to(np.uint8(255), (n, *shape))
                loader.return_value.targets = np.arange(n) % 10
                x, y, dev, labels, digest = a1.load_images(name, ".")
                loader.assert_called_once_with(root=".", train=True, download=False)
                self.assertEqual(x.shape, (n*9//10, np.prod(shape)))
                self.assertEqual(len(dev), n//10)
                self.assertEqual(len(digest), 64)
                self.assertEqual(x[0,0], 1)
                np.testing.assert_array_equal(np.bincount(labels), np.full(10, n//100))
                del x, dev

    def test_assignment(self):
        f = fixture()
        ids = np.arange(40)
        p = f(0, ids).plan
        self.assertEqual(p, f(0, ids[::-1]).plan)
        self.assertEqual(p.poisoned_positions_sha256, f(1, ids).plan.poisoned_positions_sha256)
        self.assertEqual((p.eligible_source_samples, p.poisoned_source_samples), (4, 2))
        self.assertEqual(p.realised_source_poison_fraction, .5)

    def test_empty_and_rounding(self):
        f = fixture()
        self.assertEqual(f(0, [1]).plan.realised_source_poison_fraction, 0)
        self.assertEqual(f(0, [2]).plan.poisoned_source_samples, 0)
        for beta, expected in [(0, 0), (1, 4)]:
            self.assertEqual(fixture(fraction=beta)(0, np.arange(40)).plan.poisoned_source_samples, expected)

    def test_invalid(self):
        for options in [dict(source=4), dict(target=10), dict(fraction=float("nan")), dict(fraction=-1)]:
            with self.assertRaises(ValueError):
                fixture(**options)
        f = fixture()
        for ids in [[-1], [40], [], [1, 1], [0.1]]:
            with self.assertRaises(ValueError):
                f(0, ids)
        with self.assertRaises(ValueError):
            a1.load_images("unknown", ".")

    def test_membership(self):
        f = fixture()
        view = f(0, [1, 2])
        with self.assertRaises(ValueError):
            view(f.model(42, "cpu"), [3])
        with self.assertRaises(ValueError):
            view(fixture().model(42, "cpu"), [1])

    def exercise(self, device):
        for width in (784, 3072):
            f = fixture(width)
            m = f.model(42, device)
            ids = np.arange(40)
            view = f(0, ids)
            shuffled = np.random.default_rng(11).permutation(ids)
            (x, y), changed = view(m, shuffled)
            self.assertEqual(changed, 2)
            self.assertEqual(y.device.type, device)
            np.testing.assert_array_equal(x.cpu().numpy(), f.x[shuffled])
            expected = f.y.copy()
            expected[list(view.plan.poisoned_positions)] = 4
            np.testing.assert_array_equal(y.cpu().numpy(), expected[shuffled])
            self.assertEqual(sum(view(m, batch)[1] for batch in np.array_split(shuffled, 5)), 2)
            local = m.fit(arrays(m.net(32)), x, y)
            self.assertTrue(np.isfinite(m.evaluate(arrays(local))))
            np.testing.assert_array_equal(f.y, ids % 10)
            np.testing.assert_array_equal(f.dev_labels, np.arange(10))

    def test_cpu(self):
        self.exercise("cpu")

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA hardware unavailable")
    def test_cuda(self):
        self.exercise("cuda")


if __name__ == "__main__":
    unittest.main()
