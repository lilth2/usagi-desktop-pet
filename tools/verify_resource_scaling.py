"""Native Qt edge checks under the process DPI factor; never changes OS settings."""
import json
import os
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QRegion
from desktop_pet import DesktopPetWindow
from schedule import SettingsStore
from character_assets import CHARACTER_ASSETS

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
app=QApplication([])
factor=os.environ.get('QT_SCALE_FACTOR','system')
with tempfile.TemporaryDirectory() as temporary:
    p=DesktopPetWindow(SettingsStore(Path(temporary)/'settings.json'))
    p._timer.stop();p._schedule_timer.stop();p._store.data['animation_mode']='reduced'
    p.show();app.processEvents();area=p.screen().availableGeometry()
    positions=[area.topLeft(),QPoint(area.right()-p.width()+1,area.top()),
               QPoint(area.left(),area.bottom()-p.height()+1),
               QPoint(area.right()-p.width()+1,area.bottom()-p.height()+1)]
    checks=0
    for item in CHARACTER_ASSETS:
        p._manual_sprite=item['id'];p._fade_started=0
        for position in positions:
            p.move(position);p._care_bubble.present('长文本与屏幕边缘验证。'*60,p)
            app.processEvents()
            b=p._care_bubble
            assert area.contains(b.frameGeometry()),(factor,item['id'],b.frameGeometry())
            # QWidget.grab is physical-pixel sized at high DPI. Convert the
            # alpha region to logical coordinates before intersection checks.
            pix=p.grab();mask=QRegion(pix.mask()).boundingRect()
            dpr=pix.devicePixelRatio();logical=QRegion(int(mask.x()/dpr),int(mask.y()/dpr),int(mask.width()/dpr),int(mask.height()/dpr)).translated(p.pos())
            assert logical.intersected(b.mask().translated(b.pos())).isEmpty(),(factor,item['id'])
            assert b.scroll.verticalScrollBar().maximum()>0
            before=(p._sprite_kind(),p._schedule.next_due)
            b.close_button.click();assert before==(p._sprite_kind(),p._schedule.next_due)
            checks+=1
    p._show_settings();app.processEvents()
    assert p._settings_dialog.isVisible()
    result={'factor':factor,'success':True,'edge_cases':checks,
            'device_pixel_ratio':p.devicePixelRatioF(),'logical_dpi':p.screen().logicalDotsPerInch(),
            'multi_monitor_hardware_tested':False,'system_scaling_changed':False}
    p.close();app.processEvents()
out=ROOT/'docs/resource-refresh'/('scaling-'+factor+'.json')
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result))
