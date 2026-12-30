"""Fault checks against the real frozen observation inventory, not invented reviews."""
import copy,csv,json,unittest
from pathlib import Path
from check_setting_correspondence import validate_reviews
ROOT=Path(__file__).resolve().parents[2]
NOTES=json.loads((ROOT/'project_plan/P2_locations/evidence/setting_correspondence_2026-12-30/review_observations.json').read_text())
with (ROOT/'project_plan/P1_sources/evidence/review_source_feasibility_2026-12-21/review_inspection_inventory.csv').open() as f:INVENTORY=list(csv.DictReader(f))
class Checks(unittest.TestCase):
    def test_original_observation_inventory_is_consistent(self):validate_reviews(NOTES,INVENTORY)
    def test_missing_source_is_not_silently_dropped(self):
        d=copy.deepcopy(NOTES);d['records'].pop()
        with self.assertRaises(ValueError):validate_reviews(d,INVENTORY)
    def test_rewritten_source_cannot_keep_old_identity(self):
        d=copy.deepcopy(NOTES);d['records'][0]['text_sha256']='0'*64
        with self.assertRaises(ValueError):validate_reviews(d,INVENTORY)
    def test_association_states_cannot_become_ABC_labels(self):
        d=copy.deepcopy(NOTES);d['records'][0]['association_assessment']='A'
        with self.assertRaises(ValueError):validate_reviews(d,INVENTORY)
    def test_assistant_context_cannot_promote_training_admission(self):
        d=copy.deepcopy(NOTES);d['records'][0]['admitted_to_training']=True
        with self.assertRaises(ValueError):validate_reviews(d,INVENTORY)
    def test_assistant_reading_cannot_promote_verified_identity(self):
        d=copy.deepcopy(NOTES);d['records'][0]['setting_identity_verified']=True
        with self.assertRaises(ValueError):validate_reviews(d,INVENTORY)
if __name__=='__main__':unittest.main()
