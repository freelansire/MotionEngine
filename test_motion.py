import unittest,json
from pathlib import Path
from render import type_frame, data_frame, ease
from motion_audit import audit
C=json.loads((Path(__file__).parent/'config.json').read_text())
class MotionTests(unittest.TestCase):
    def test_ease_endpoints(self): self.assertEqual((ease(-1),ease(2)),(0,1))
    def test_good_cta(self):
        _,m=type_frame(12,C['type']); x0,y0,x1,y1=m['critical_bounds'][0];self.assertTrue(x0>=64 and x1<=1216 and y0>=36 and y1<=684)
    def test_bad_cta(self): self.assertGreater(type_frame(12,C['type'],True)[1]['critical_bounds'][0][2],1280)
    def test_bad_interruption(self): self.assertFalse(type_frame(13.3,C['type'],True)[1]['end_card'])
    def test_data_determinism(self): self.assertEqual(data_frame(5,C['data'])[0].tobytes(),data_frame(5,C['data'])[0].tobytes())
if __name__=='__main__':unittest.main()
