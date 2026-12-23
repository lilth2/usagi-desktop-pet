"""Render production hat placement at desktop size and enlarged for inspection."""
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont
from costume import SantaCostume, HATS
from theme import ASSETS

app = QApplication.instance() or QApplication([])
costume = SantaCostume()
output = QPixmap(1000, 680)
output.fill(QColor('#f5eee8'))
painter = QPainter(output)
painter.setRenderHint(QPainter.SmoothPixmapTransform)
painter.setFont(QFont('Arial', 10))
for index, kind in enumerate(HATS):
    col, row = index % 4, index // 4
    pixmap = costume.decorate(QPixmap(str(ASSETS / (kind + '.png'))), kind)
    painter.drawText(col * 250 + 10, row * 340 + 18, kind)
    painter.drawPixmap(col * 250, row * 340 + 15, 200, 200, pixmap)
    painter.drawPixmap(col * 250 + 70, row * 340 + 220, 110, 110, pixmap)
painter.end()
target = Path(__file__).resolve().parents[1] / 'docs/christmas/worn-on-crown-preview.png'
output.save(str(target))
print(target)
