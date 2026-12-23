"""Non-destructive Santa-hat layer; original character pixels remain on top."""
from collections import OrderedDict
from PyQt5.QtCore import Qt,QRectF
from PyQt5.QtGui import QPixmap,QPainter
from theme import ASSETS

# Crown attachment, size and tilt on the existing 320px registered canvas.
HATS={
    'normal':(160,130,112,-12),
    'office':(160,137,108,-12),
    'desktop':(160,145,108,-12),
    'happy':(160,122,112,-12),
    'late':(143,161,104,20),
    'late_scene':(160,133,110,-12),
    'sleep':(166,184,100,-20),
}


class SantaCostume:
    def __init__(self):
        self.hat=QPixmap(str(ASSETS/'santa-hat.png'))
        self.cache=OrderedDict()

    def decorate(self,base,kind):
        if self.hat.isNull() or kind not in HATS:return base
        key=(base.cacheKey(),kind)
        if key in self.cache:
            self.cache.move_to_end(key);return self.cache[key]
        result=QPixmap(base.size());result.fill(Qt.transparent)
        painter=QPainter(result);painter.setRenderHint(QPainter.SmoothPixmapTransform)
        x,y,width,angle=HATS[kind]
        height=width*self.hat.height()/self.hat.width()
        painter.save();painter.translate(x,y);painter.rotate(angle)
        painter.drawPixmap(QRectF(-width*.43,-height*.82,width,height),self.hat,QRectF(self.hat.rect()))
        painter.restore()
        # Ears, expressions, hands and original props are never painted over.
        painter.drawPixmap(0,0,base);painter.end()
        self.cache[key]=result
        while len(self.cache)>48:self.cache.popitem(last=False)
        return result
