"""Pre-worn hats must never receive the legacy hat overlay."""
import tempfile
import unittest
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap
from character_assets import CHARACTER_ASSETS, resource
from desktop_pet import DesktopPetWindow
from schedule import SettingsStore
APP=QApplication.instance() or QApplication([])
class CostumeTests(unittest.TestCase):
    def test_pre_worn_hats_and_faces_are_not_overpainted(self):
        with tempfile.TemporaryDirectory() as temporary:
            pet=DesktopPetWindow(SettingsStore(Path(temporary)/'settings.json'))
            try:
                self.assertFalse(hasattr(pet,'_costume'))
                for item in CHARACTER_ASSETS:
                    self.assertEqual(QPixmap(str(resource(item['id']))).toImage(),pet._pixmaps[item['id']].toImage(),item['id'])
            finally:pet.close()
    def test_repeated_static_render_reuses_pixmap(self):
        with tempfile.TemporaryDirectory() as temporary:
            pet=DesktopPetWindow(SettingsStore(Path(temporary)/'settings.json'))
            try:self.assertEqual(pet._current_pixmap().cacheKey(),pet._current_pixmap().cacheKey())
            finally:pet.close()
if __name__=='__main__':unittest.main()
