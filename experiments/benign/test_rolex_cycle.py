"""Check the original image dispatch over every phase with a fixed synthetic parent."""
import unittest

import torch
from night_maps import dispatch, p, f


class Cycle(unittest.TestCase):
    @torch.no_grad()
    def test_full_width(self):
        x = torch.randn(4,3,32,32,generator=torch.Generator().manual_seed(42))
        net = p.network(42,'cpu').eval()
        state = p.parameters(net)
        expected = net(x)
        for phase in range(64):
            view,_ = dispatch({16:state},[4,8,16],'FedRolex',phase)
            f.restore(net,view[16],1)
            torch.testing.assert_close(net(x),expected,atol=2e-4,rtol=2e-4)
