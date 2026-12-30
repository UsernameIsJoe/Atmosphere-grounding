"""Contract tests for leakage and incomparable/missing rating targets."""
import unittest
from prepare_p123 import Components,classify,route_vote,location_value

class Contracts(unittest.TestCase):
    def test_buffer_boundary_is_conservative(self):
        self.assertEqual(classify(500,500,500),'evaluation')
        self.assertEqual(classify(500.001,500,500),'guard')
        self.assertEqual(classify(1000,500,500),'guard')
        self.assertEqual(classify(1000.001,500,500),'train')
    def test_all_crossing_or_guard_edges_are_excluded(self):
        for a in ['train','evaluation','guard']:
            for b in ['train','evaluation','guard']:
                self.assertEqual(route_vote(a,b),a if a==b and a!='guard' else 'excluded')
    def test_overlap_transitively_binds_three_candidates(self):
        c=Components();c.join('site_a','site_b');c.join('site_c','site_b')
        self.assertEqual(c.groups(),[['site_a','site_b','site_c']])
    def test_missing_coordinate_does_not_become_a_zero_or_selected_mean(self):
        self.assertEqual(location_value({'a','b'},{'a':(25,'component')}),(None,'missing_coordinate_targets'))
    def test_unlinked_rating_components_cannot_be_averaged(self):
        self.assertEqual(location_value({'a','b'},{'a':(20,'one'),'b':(30,'two')}),(None,'incomparable_components'))
    def test_complete_shared_scale_can_be_averaged(self):
        self.assertEqual(location_value({'a','b'},{'a':(20,'one'),'b':(30,'one')}),(25,'observed'))
    def test_empty_location_stays_unknown(self):
        self.assertEqual(location_value(set(),{}),(None,'no_images'))

if __name__=='__main__':unittest.main()
