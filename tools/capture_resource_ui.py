"""Screenshots of production widgets, always with isolated sample settings."""
import sys
import tempfile
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPoint, Qt
from PyQt5.QtGui import QPixmap,QPainter,QColor,QFont
from desktop_pet import DesktopPetWindow
from schedule import SettingsStore

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
app=QApplication([]);out=ROOT/'docs/resource-refresh'
with tempfile.TemporaryDirectory() as temporary:
    p=DesktopPetWindow(SettingsStore(Path(temporary)/'settings.json'))
    p._timer.stop();p._schedule_timer.stop();p._schedule.now=lambda:datetime(2026,10,19,15)
    p._store.data['animation_mode']='reduced';p.move(600,400);p.show();app.processEvents()
    canvas=QPixmap(1000,190);canvas.fill(QColor('#f5eee8'));painter=QPainter(canvas);painter.setFont(QFont('Arial',10))
    for i,kind in enumerate(('normal','late','sleep')):
        p._manual_sprite=kind;p._fade_started=0;p.update();app.processEvents()
        p._care_bubble.present('新帽子戴好啦，我陪着你。',p);app.processEvents()
        b=p._care_bubble;bounds=p.frameGeometry().united(b.frameGeometry())
        for w in (p,b):painter.drawPixmap(i*330+10+w.x()-bounds.x(),35+w.y()-bounds.y(),w.grab())
        painter.drawText(i*330+10,20,kind);b.hide()
    painter.end();canvas.save(str(out/'runtime-pet-and-bubble.png'))
    p._store.data['animation_mode']='body'
    p._show_settings();app.processEvents();p._settings_dialog.grab().save(str(out/'runtime-settings.png'));p._settings_dialog.close()
    menu=p._build_menu();menu.popup(QPoint(400,300));app.processEvents();menu.grab().save(str(out/'runtime-menu.png'));menu.close()
    p.close();app.processEvents()
print(out)
