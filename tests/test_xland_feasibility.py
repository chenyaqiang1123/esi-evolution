import importlib.util
import unittest

# The core CI is intentionally dependency-free; actual native tests run
# within the dedicated pinned XLand job.
HAVE_NUMPY = importlib.util.find_spec("numpy") is not None

@unittest.skipUnless(HAVE_NUMPY, "optional XLand environment")
class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np
        from experiments.continuity import xland_feasibility as p
        self.p=p
        self.grid=np.tile(np.array([1,7],dtype=np.uint8),(7,7,1))
        self.grid[[0,-1],:]=(2,7)
        self.grid[:,[0,-1]]=(2,7)

    def test_static_navigation_is_bounded(self):
        p=self.p
        paths=p.paths_from(self.grid,(3,3,0))
        self.assertEqual(paths[(2,3,0)],(0,))
        self.assertNotIn((0,3,0),paths)
        self.assertEqual(len(paths),5*5*4)

    def test_primitive_escape_lanes_and_byte_free_actions(self):
        p=self.p; np=self.np
        self.grid[2,3]=(3,1)
        goal=np.array([1,3,1,0,0])
        rules=np.zeros((4,7),dtype=np.uint8)
        result=p.macros(self.grid,(3,3),0,(0,0),goal,rules)
        self.assertEqual(result[-6:],[(k,) for k in range(6)])
        self.assertLessEqual(len(result),p.MAX_CANDIDATES)
        self.assertEqual(len(result),len(set(result)))
        self.assertTrue(all(0<len(a)<=p.MAX_MACRO and all(0<=x<6 for x in a) for a in result))

    def test_directional_goal_proposes_native_forward(self):
        p=self.p;np=self.np
        self.grid[2,3]=(3,1)
        rules=np.zeros((4,7),dtype=np.uint8)
        goal=np.array([11,3,1,0,0])
        proposals=p.macros(self.grid,(3,2),0,(0,0),goal,rules)
        self.assertTrue(any(len(a)>1 and a[-1]==0 for a in proposals))

    @unittest.skipUnless(importlib.util.find_spec("xminigrid") is not None, "optional native simulator")
    def test_native_witness_replays_success(self):
        p=self.p;np=self.np
        # Native generated world, no monkeypatch of transition or reward.
        goal=np.array([1,3,1,0,0],dtype=np.int32)
        rules=np.zeros((4,7),dtype=np.uint8)
        tiles=np.zeros((10,2),dtype=np.uint8)
        tiles[0]=(3,1)
        reset,batch,scalar,params=p.native_solver()
        initial=reset(goal,rules,tiles,np.uint32(19461))
        plan,expanded,proposed=p.witness(initial,goal,rules,batch,scalar,params)
        self.assertIsNotNone(plan)
        self.assertLessEqual(len(plan),p.STEPS)
        self.assertLessEqual(expanded,p.MAX_EXPANSIONS)
        self.assertLessEqual(proposed,expanded*p.MAX_CANDIDATES)

if __name__=="__main__": unittest.main()
