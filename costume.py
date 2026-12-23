"""Non-destructive Santa-hat layer; hat brim rests on the forehead without covering facial features."""
from collections import OrderedDict
from PyQt5.QtCore import Qt,QRectF
from PyQt5.QtGui import QPixmap,QPainter
from theme import ASSETS

# Crown attachment on the registered 320px canvas. The source brim already
# slopes clockwise; angle 0 retains that rightward tilt. Lying awake needs
# a separate crown anchor and width; sleep is head-left.
HATS={
    'normal':(153,148,132,0),
    'office':(151,154,125,0),
    'desktop':(159,158,128,0),
    'happy':(160,135,127,0),
    'late':(166,174,122,0),
    'late_scene':(159,151,129,0),
    'sleep':(151,198,126,0),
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
        painter.drawPixmap(0,0,base)
        painter.save();painter.translate(x,y);painter.rotate(angle)
        painter.drawPixmap(QRectF(-width*.43,-height*.82,width,height),self.hat,QRectF(self.hat.rect()))
        painter.restore()
        painter.end()
        self.cache[key]=result
        while len(self.cache)>48:self.cache.popitem(last=False)
        return result
