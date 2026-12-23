"""Optional packaged-app check; isolated config, never touches user settings."""
import json
import os
import faulthandler
import platform
import sys
import tempfile
import traceback
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import Qt, QPointF, QTimer
from PyQt5.QtGui import QMouseEvent,QRegion


def run(app):
    from desktop_pet import DesktopPetWindow
    from schedule import SettingsStore
    from care import idle_seconds
    from character_assets import CHARACTER_ASSETS, MANIFEST, ASSETS
    import hashlib
    output=Path(sys.argv[sys.argv.index('--package-check')+1]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    diagnostic=output.with_suffix('.progress.log').open('w',encoding='utf-8',buffering=1)
    faulthandler.enable(file=diagnostic)
    faulthandler.dump_traceback_later(45,repeat=True,file=diagnostic)
    def checkpoint(name):
        diagnostic.write(name+'\n');diagnostic.flush()
        try:
            os.write(2,('package-check: '+name+'\n').encode())
        except OSError:
            # Windowed Windows builds have no attached stderr handle.
            pass
    checkpoint('construct pet')
    temporary=tempfile.TemporaryDirectory()
    pet=DesktopPetWindow(SettingsStore(Path(temporary.name)/'settings.json'))
    pet._timer.stop();pet._schedule_timer.stop()
    pet._schedule.now=lambda:datetime(2026,10,19,15)
    pet._manual_sprite='normal'
    app.setQuitOnLastWindowClosed(False)
    checkpoint("show pet")
    pet.show()
    checkpoint("enter event loop")
    result={'platform':platform.platform(),'architecture':platform.machine(),'success':False}
    def check():
        try:
            checkpoint('assets')
            assert set(pet._pixmaps)=={a['id'] for a in CHARACTER_ASSETS}
            assert all(not p.isNull() for p in pet._pixmaps.values())
            for pixmap in pet._pixmaps.values():
                image=pixmap.toImage()
                assert image.hasAlphaChannel() and image.pixelColor(0,0).alpha()==0
            checkpoint('schedule')
            pet._refresh_schedule()
            deadline=pet._schedule.next_due
            step=pet._schedule.text_step
            checkpoint('double clicks')
            seen=[]
            for _ in CHARACTER_ASSETS:
                event=QMouseEvent(QMouseEvent.MouseButtonDblClick,QPointF(60,60),Qt.LeftButton,Qt.LeftButton,Qt.NoModifier)
                app.sendEvent(pet,event)
                seen.append(pet._sprite_kind())
                assert not pet._body_frame().isNull()
            assert set(seen)==set(pet._pixmaps)
            assert pet._care_bubble.active and pet._care_bubble.isVisible()
            assert pet._care_bubble.width()<=168
            checkpoint('bubble close')
            before=(pet._sprite_kind(),pet._schedule.next_due,pet._schedule.text_step)
            pet._care_bubble.close_button.click()
            assert before==(pet._sprite_kind(),pet._schedule.next_due,pet._schedule.text_step)
            assert deadline==pet._schedule.next_due and step==pet._schedule.text_step
            checkpoint('render and pat')
            pet._store.data['animation_mode']='reduced'
            pet._fade_started=0
            before_pat=pet.grab().toImage()
            pet._finish_single_click(pet._click_token)
            assert pet._care_bubble.text()=='收到你的摸摸啦。'
            assert pet._pat_started is not None
            assert pet.grab().toImage()!=before_pat
            character=QRegion(pet.grab().mask()).translated(pet.pos())
            speech=pet._care_bubble.mask().translated(pet._care_bubble.pos())
            assert character.intersected(speech).isEmpty()
            assert deadline==pet._schedule.next_due and step==pet._schedule.text_step
            checkpoint('settings')
            pet._show_settings()
            assert pet._settings_dialog.isVisible()
            pet._settings_dialog.close()
            checkpoint('idle API')
            idle=idle_seconds()
            if sys.platform in ('win32','darwin'):
                assert idle is not None and idle>=0,'OS idle-time API unavailable'
            checkpoint('checks complete')
            result.update(success=True,images=seen,independent_clock=True,pat_response=True,
                          bubble_does_not_cover_pet=True,new_assets_only=True,
                          asset_version=MANIFEST['version'],
                          manifest_sha256=hashlib.sha256((ASSETS/'manifest.json').read_bytes()).hexdigest(),
                          close_keeps_art=True,settings_open=True,idle_api_available=idle is not None,
                          bubble_size=[pet._care_bubble.width(),pet._care_bubble.height()])
        except Exception:
            result['error']=traceback.format_exc()
        finally:
            output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
            checkpoint("cleanup")
            faulthandler.cancel_dump_traceback_later()
            pet.close();temporary.cleanup()
            app.exit(0 if result['success'] else 1)
    QTimer.singleShot(1200,check)
    return app.exec_()
