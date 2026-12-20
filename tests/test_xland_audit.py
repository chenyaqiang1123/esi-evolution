import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

if importlib.util.find_spec("numpy") is not None:
    import numpy as np
    from experiments.continuity import xland_audit as xa
else:
    np = None


@unittest.skipIf(np is None, "optional XLand environment dependencies not installed")
class XLandAuditTests(unittest.TestCase):
    def rules(self):
        return np.array([[4,3,1,4,2,5,3],[11,5,2,7,3,0,0],[1,3,1,4,5,0,0],[0,0,0,0,0,0,0]],dtype=np.uint8)

    def test_rule_rotation_preserves_operands_and_count(self):
        before = self.rules()
        for policy, count in zip(xa.POLICIES, (0,1,2)):
            after, changed = xa.rotate_rules(before, policy, 0)
            self.assertEqual(len(changed),count)
            np.testing.assert_array_equal(before[:,1:],after[:,1:])
            np.testing.assert_array_equal(before[:,0]!=0, after[:,0]!=0)
            self.assertEqual(int(np.any(before!=after,axis=1).sum()),count)
        after, _ = xa.rotate_rules(before, "all_directional_rules", 0)
        self.assertEqual(after[:,0].tolist(),[5,8,1,0])
        self.assertEqual(before[:,0].tolist(),[4,11,1,0])

    def test_action_validation_strict(self):
        self.assertEqual(xa.validate_action(0),0)
        for bad in (True,1.0,-1,6,None,"1"):
            with self.assertRaises(ValueError):
                xa.validate_action(bad)

    def test_unverified_data_rejected_before_pickle(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"bad"
            p.write_bytes(b"not a benchmark")
            with self.assertRaisesRegex(ValueError,"digest/length"):
                xa.load_pinned(p)

    def test_pickle_global_denied(self):
        import io,pickle
        import os
        with self.assertRaises(pickle.UnpicklingError):
            xa._PinnedArrayUnpickler(io.BytesIO(pickle.dumps(os.system))).load()

    def test_public_observation_does_not_access_state(self):
        class Fake:
            observation=np.zeros((5,5,2),dtype=np.uint8)
            reward=0.3
            discount=0
            def last(self):return True
            @property
            def state(self):raise AssertionError("state must never enter public view")
        p=xa.public_obs(Fake())
        self.assertEqual(set(p),{"observation","reward","done","success"})
        self.assertTrue(p["success"])

    def test_targeted_probe_is_a_valid_pose_path(self):
        grid=np.zeros((7,7,2),dtype=np.uint8)
        grid[:]=[1,7];grid[0,:]=[2,6];grid[-1,:]=[2,6];grid[:,0]=[2,6];grid[:,-1]=[2,6]
        grid[2,3]=[3,1]
        a=xa.targeted_plan(grid,(4,3),0,np.array([8,3,1,4,2,0,0]))
        self.assertEqual(a,(0,4))  # move adjacent, try put (rule trigger)
        grid[3,4]=[4,2]
        b=xa.targeted_plan(grid,(4,2),0,np.array([4,3,1,4,2,5,3]))
        self.assertTrue(b and 3 in b and b[-1]==4)

if __name__=="__main__":
    unittest.main()
