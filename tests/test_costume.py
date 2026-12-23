import unittest
import json
import numpy as np
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap,QImage
from costume import SantaCostume,HATS
from theme import ASSETS

APP=QApplication.instance() or QApplication([])

def pixels(pixmap):
    image=pixmap.toImage().convertToFormat(QImage.Format_RGBA8888)
    return np.frombuffer(image.bits().asstring(image.byteCount()),np.uint8).reshape(image.height(),image.width(),4)

class CostumeTests(unittest.TestCase):
    def test_hat_wears_on_crown_and_preserves_face_and_lower_body(self):
        costume=SantaCostume();self.assertFalse(costume.hat.isNull())
        for kind in HATS:
            raw=QPixmap(str(ASSETS/(kind+'.png')));result=costume.decorate(raw,kind)
            self.assertEqual(raw.size(),result.size())
            original=pixels(raw);decorated=pixels(result)
            cx,cy,rx,ry=json.loads((ASSETS.parent/'animation_sources'/kind/'rig.json').read_text())['face']
            y,x=np.ogrid[:320,:320]
            face=((x-cx)/rx)**2+((y-cy)/ry)**2<=1
            self.assertTrue(np.array_equal(original[face],decorated[face]),kind)
            lower=np.broadcast_to(y>cy+ry,original.shape[:2])
            self.assertTrue(np.array_equal(original[lower],decorated[lower]),kind)
            crown=np.any(original!=decorated,axis=2)&(original[:,:,3]==255)&(y<cy-ry)
            self.assertGreater(np.count_nonzero(crown),50,kind)
            self.assertGreater(np.count_nonzero(decorated[:,:,3])-np.count_nonzero(original[:,:,3]),50,kind)
    def test_repeated_static_render_reuses_pixmap(self):
        costume=SantaCostume();raw=QPixmap(str(ASSETS/'happy.png'))
        self.assertEqual(costume.decorate(raw,'happy').cacheKey(),costume.decorate(raw,'happy').cacheKey())

if __name__=='__main__':unittest.main()
