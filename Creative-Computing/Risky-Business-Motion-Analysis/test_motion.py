"""Synthetic numerical checks; no movie or audio needed."""
import unittest
import numpy as np
from optical_flow_dance import match, flow, SCALE, SH, SW

class MotionTests(unittest.TestCase):
    def test_known_translation(self):
        rng=np.random.default_rng(46)
        old=rng.random((SH,SW),dtype=np.float32)
        # Shift right 3 and down 2 working pixels.
        cur=np.zeros_like(old)
        cur[2:,3:]=old[:-2,:-3]
        p,q=match(cur,old,96,60)
        np.testing.assert_array_equal(p,[93,58])
        self.assertGreater(q,.999)
        reverse,quality=match(old,cur,*p)
        np.testing.assert_array_equal(reverse,[96,60])
        self.assertGreater(quality,.999)
        velocity=(np.array([96,60])-p)*SCALE/.1
        np.testing.assert_allclose(velocity,[130.9375,85.33333333333333])
        features=flow(cur,old,np.array([.5,.5]))
        self.assertGreater(len(features),0)
        for a,b,c in features:
            np.testing.assert_array_equal(b-a,[3,2])

    def test_flat_patch_rejected(self):
        img=np.ones((SH,SW),dtype=np.float32)
        self.assertIsNone(match(img,img,96,60))
        self.assertEqual(flow(img,img,np.array([.5,.5])),[])

    def test_same_frame_no_motion(self):
        img=np.random.default_rng(46).random((SH,SW),dtype=np.float32)
        self.assertEqual(flow(img,img,np.array([.5,.5])),[])

if __name__=='__main__':
    unittest.main()
