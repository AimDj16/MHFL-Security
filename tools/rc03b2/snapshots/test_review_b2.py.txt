import unittest
import numpy as np
from review_b2 import check


class Review(unittest.TestCase):
    def test_unknown(self):
        def array(order,width):
            return np.column_stack([np.zeros((5,16)),np.eye(width)[order]])
        old = array([1,0,2,3,0],4)
        new = array([0,1,1,1,1],2)
        args = (dict(clients=[0],kd=[1],validation=[2],development=[3,4]),
                dict(vocabularies={"x":["b","a","c"]},encoded_offsets={"x":{"start":16}}),
                dict(categorical_order=["x"],vocabularies={"x":["a"]}))
        self.assertEqual(check(old,new,*args)["affected_rows"]["development"],1)
        new[1,-2:] = [1,0]
        with self.assertRaises(ValueError):
            check(old,new,*args)
