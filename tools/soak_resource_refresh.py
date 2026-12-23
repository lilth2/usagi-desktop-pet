"""Real-time source GUI soak; isolated settings and no access to private data."""
import argparse
import json
import sys
import tempfile
import time
import traceback
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PyQt5.QtCore import Qt, QPoint, QPointF, QTimer, QEvent
from PyQt5.QtGui import QMouseEvent
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication
from character_assets import CHARACTER_ASSETS, MANIFEST
from desktop_pet import DesktopPetWindow
from schedule import SettingsStore


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--duration',type=int,default=915)
    parser.add_argument('--output',default='docs/resource-refresh/soak-result.json')
    args=parser.parse_args()
    output=ROOT/args.output;output.parent.mkdir(parents=True,exist_ok=True)
    app=QApplication([]);app.setQuitOnLastWindowClosed(False)
    temporary=tempfile.TemporaryDirectory()
    store=SettingsStore(Path(temporary.name)/'settings.json')
    # Real five-minute scheduler; only appearance/DND are disabled in the
    # isolated QA configuration so clock-time sleep does not suppress inspection.
    store.data.update(appearance_enabled=False,dnd_enabled=False,walking_enabled=False)
    pet=DesktopPetWindow(store);pet.move(600,400);pet.show()
    started=time.monotonic()
    result={'asset_version':MANIFEST['version'],'success':False,'periodic':[],
            'checks':{},'private_settings_accessed':False,'test_config':'isolated; appearance off; DND off; real 300-second interval'}
    advance=pet._advance_image
    def traced(reason):
        advance(reason)
        if reason=='periodic':
            record={'elapsed':round(time.monotonic()-started,2),'asset_id':pet._sprite_kind()}
            result['periodic'].append(record)
            QTimer.singleShot(250,lambda:record.update(greeting_visible=bool(pet._care_bubble.active)))
    pet._advance_image=traced
    def persist():
        result['elapsed_seconds']=round(time.monotonic()-started,2)
        output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def interactions():
        try:
            clock=(pet._schedule.next_due,pet._schedule.text_step)
            seen=[]
            for _ in CHARACTER_ASSETS:
                QTest.mouseDClick(pet,Qt.LeftButton,pos=QPoint(60,60))
                QTest.mouseRelease(pet,Qt.LeftButton,pos=QPoint(60,60))
                seen.append(pet._sprite_kind())
            assert set(seen)==set(pet._pixmaps)
            assert clock==(pet._schedule.next_due,pet._schedule.text_step)
            result['checks']['double_click_complete_round']=True
            before=(pet._sprite_kind(),pet._schedule.next_due,pet._schedule.text_step)
            QTest.mouseDClick(pet._care_bubble.label,Qt.LeftButton,pos=QPoint(5,5))
            QTest.mouseClick(pet._care_bubble.close_button,Qt.LeftButton)
            assert before==(pet._sprite_kind(),pet._schedule.next_due,pet._schedule.text_step)
            result['checks']['bubble_events_do_not_switch_or_reset']=True
            initial=pet._sprite_kind();local=QPoint(60,60);global_pos=pet.mapToGlobal(local)
            QTest.mousePress(pet,Qt.LeftButton,pos=local)
            app.sendEvent(pet,QMouseEvent(QEvent.MouseMove,QPointF(local),QPointF(global_pos+QPoint(-40,-20)),Qt.NoButton,Qt.LeftButton,Qt.NoModifier))
            QTest.mouseRelease(pet,Qt.LeftButton,pos=local)
            assert pet._sprite_kind()==initial
            result['checks']['drag_no_switch']=True
            pet._queue_message('回归检查提醒：请休息一下。')
            assert pet._care_bubble.isVisible()
            old=pet._care_bubble.pos();pet.move(pet.pos()+QPoint(20,15));app.processEvents()
            assert pet._care_bubble.pos()-old==QPoint(20,15)
            result['checks']['bubble_follows']=True
            result['checks']['reminder_queue']=True
            pet._care_bubble.close_button.click()
            persist()
        except Exception:
            result['error']=traceback.format_exc();finish()
    def finish():
        timer.stop()
        result['success']=not result.get('error') and len(result['periodic'])>=3 and time.monotonic()-started>=900
        result['checks']['three_real_five_minute_cycles']=len(result['periodic'])>=3
        result['checks']['greeting_bubble_active_at_cycle']=all(r.get('greeting_visible') for r in result['periodic'])
        result['success']=result['success'] and result['checks']['greeting_bubble_active_at_cycle']
        persist();pet.close();temporary.cleanup();app.exit(0 if result['success'] else 1)
    timer=QTimer();timer.timeout.connect(persist);timer.start(10000)
    QTimer.singleShot(15000,interactions)
    QTimer.singleShot(args.duration*1000,finish)
    print('Source soak started; real-time duration:',args.duration,flush=True)
    return app.exec_()


if __name__=='__main__':
    sys.exit(main())
