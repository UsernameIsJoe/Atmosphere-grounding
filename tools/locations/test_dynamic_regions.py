"""Numerical/geometry fault controls, not synthetic reviews or semantic gold."""
import copy,json,unittest
from pathlib import Path
import numpy as np
from shapely.geometry import LineString
from dynamic_regions import region,hellinger,validate_features
BASE=json.loads((Path(__file__).resolve().parents[2]/'configs/locations/dynamic_prototype_v1.json').read_text())
class Controls(unittest.TestCase):
    def cfg(self,**kw):return dict(BASE,**kw)
    def test_expansion_beyond_initial_radius_stays_bounded(self):
        xy=np.array([[20,0],[160,0],[310,0],[470,0],[610,0]]);x=np.tile([1.,0.],(5,1));r=region([0,0],xy,x,list('abcde'),self.cfg(initial_radius_m=100))
        self.assertEqual(r['member_ids'],list('abcd'));self.assertIn('d',r['added_ids']);self.assertNotIn('e',r['member_ids'])
    def test_prototype_anchor_blocks_gradual_descriptor_drift(self):
        angles=np.linspace(0,1.4,6);x=np.array([[np.cos(a)**2,np.sin(a)**2] for a in angles]);xy=np.array([[10+i*75,0] for i in range(6)]);cfg=self.cfg(initial_radius_m=20,adjacency_m=80,descriptor_distance_limit=.22)
        old=region([0,0],xy,x,list('abcdef'),cfg,mode='local_edge');new=region([0,0],xy,x,list('abcdef'),cfg)
        self.assertEqual(len(old['member_ids']),6);self.assertLess(len(new['member_ids']),6)
    def test_singletons_cannot_expand_across_unobserved_spatial_gap(self):
        r=region([0,0],[[10,0],[400,0]],[[1,0],[1,0]],['a','b'],self.cfg(initial_radius_m=20,adjacency_m=100));self.assertEqual(r['member_ids'],['a'])
    def test_real_barrier_interface_blocks_a_graph_edge(self):
        xy=np.array([[10,0],[90,0],[170,0]]);x=np.tile([1.,0.],(3,1));cfg=self.cfg(initial_radius_m=20,adjacency_m=100)
        free=region([0,0],xy,x,list('abc'),cfg);blocked=region([0,0],xy,x,list('abc'),cfg,[LineString([(50,-100),(50,100)])]);self.assertEqual(len(free['member_ids']),3);self.assertEqual(blocked['member_ids'],['a'])
    def test_diameter_limit_applies_to_both_initial_and_added_members(self):
        xy=np.array([[0,0],[-180,0],[180,0]]);x=np.tile([1.,0.],(3,1));r=region([0,0],xy,x,list('abc'),self.cfg(maximum_diameter_m=250));chosen=[xy[list('abc').index(i)] for i in r['member_ids']]
        self.assertLessEqual(max(np.linalg.norm(a-b) for a in chosen for b in chosen),250)
    def test_input_order_does_not_select_different_members(self):
        xy=np.array([[10,0],[100,0],[300,0]]);x=np.array([[1.,0.],[.9,.1],[.8,.2]]);ids=list('abc');a=region([0,0],xy,x,ids,BASE);order=[2,0,1];b=region([0,0],xy[order],x[order],[ids[i] for i in order],BASE);self.assertEqual(a,b)
    def test_invalid_or_missing_features_are_not_zero_imputed(self):
        for bad in [[[0.,0.]],[[np.nan,1]],[[1.,-1]],[[.2,.2]]]:
            with self.assertRaises(ValueError):validate_features(bad)
    def test_no_initial_evidence_stays_pending(self):
        r=region([0,0],[[300,0]],[[1.,0.]],['a'],self.cfg(initial_radius_m=100));self.assertEqual(r['stop'],'no_initial_observed_coordinate');self.assertEqual(r['member_ids'],[])
    def test_coordinate_and_iteration_caps_are_enforced(self):
        xy=np.array([[10+i*20,0] for i in range(10)]);x=np.tile([1.,0.],(10,1));r=region([0,0],xy,x,[str(i) for i in range(10)],self.cfg(maximum_coordinates=3,maximum_iterations=1));self.assertLessEqual(len(r['member_ids']),3);self.assertLessEqual(r['iterations'],1)
    def test_two_distinct_core_patterns_can_both_survive(self):
        x=np.array([[1.,0.],[1.,0.],[0.,1.],[0.,1.]]);xy=np.array([[10,0],[80,0],[140,0],[200,0]]);r=region([0,0],xy,x,list('abcd'),self.cfg(descriptor_distance_limit=.1));self.assertEqual(r['member_ids'],list('abcd'))
    def test_descriptor_rejection_remains_in_auditable_fringe(self):
        r=region([0,0],[[10,0],[170,0]],[[1.,0.],[0.,1.]],['a','b'],self.cfg(initial_radius_m=20,descriptor_distance_limit=.1))
        self.assertEqual(r['member_ids'],['a']);self.assertEqual(r['fringe'][0]['node_id'],'b');self.assertEqual(r['fringe'][0]['reason'],'descriptor_disagreement_not_identity_proof');self.assertTrue(r['fringe'][0]['source_retained'])
    def test_rejected_core_and_true_expansion_are_distinguished(self):
        xy=np.array([[10,0],[160,0],[310,0]]);x=np.tile([1.,0.],(3,1));r=region([0,0],xy,x,list('abc'),self.cfg(initial_radius_m=200));self.assertEqual(r['added_ids'],['c']);self.assertEqual(r['pruned_ids'],[])
    def test_empty_or_invalid_configuration_fails(self):
        with self.assertRaises(ValueError):region([0,0],[[0,0]],[[1.,0.]],['a'],self.cfg(maximum_iterations=0))
    def test_hellinger_is_symmetric_and_bounded(self):
        a=np.array([.2,.8]);b=np.array([.6,.4]);self.assertAlmostEqual(hellinger(a,b),hellinger(b,a));self.assertTrue(0<=hellinger(a,b)<=1)
if __name__=='__main__':unittest.main()
