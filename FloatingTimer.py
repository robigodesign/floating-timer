
import sys
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor, QPainter
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel,
    QHBoxLayout
)


class TimerOverlay(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(100, 50)

        self.elapsed = 0.0
        self.running = False
        self.last_tick = None

        self.drag_position = None
        self.press_position = None
        self.dragged = False

        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.update_timer)

        self.click_timer = QTimer(self)
        self.click_timer.setSingleShot(True)
        self.click_timer.setInterval(QApplication.doubleClickInterval())
        self.click_timer.timeout.connect(self.handle_single_click)

        font = QFont("Arial", 19, QFont.Weight.Bold)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.digits = QLabel("00:00")
        self.digits.setFont(font)
        self.digits.setStyleSheet(
            "color: #E6E6FA; background: transparent;"
        )
        self.digits.setFixedHeight(50)

        self.colon = QLabel(":")
        self.colon.setFont(font)
        self.colon.setStyleSheet(
            "color: #E6E6FA; background: transparent;"
        )
        self.colon.setFixedHeight(50)

        layout.addWidget(self.digits)
        layout.addWidget(self.colon)

        # Animate only final colon
        self.colon_opacity = 1.0
        self.blink_direction = -1

        self.blink = QTimer(self)
        self.blink.setInterval(50)
        self.blink.timeout.connect(self.animate_colon)

        self.move(500, 300)
        self.show()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 77))
        painter.drawRoundedRect(self.rect(), 30, 30)

    def animate_colon(self):
        self.colon_opacity += self.blink_direction * 0.06

        if self.colon_opacity <= 0.7:
            self.colon_opacity = 0.7
            self.blink_direction = 1
        elif self.colon_opacity >= 1.0:
            self.colon_opacity = 1.0
            self.blink_direction = -1

        alpha = int(self.colon_opacity * 255)
        self.colon.setStyleSheet(
            f"color: rgba(230, 230, 250, {alpha}); background: transparent;"
        )
    def update_timer(self):
        if self.running:
            now = time.monotonic()
            self.elapsed += now - self.last_tick
            self.last_tick = now
            self.refresh_display()

    def refresh_display(self):
        total_minutes = int(self.elapsed // 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60
        self.digits.setText(f"{hours:02d}:{minutes:02d}")

    def toggle_timer(self):
        if self.running:
            self.update_timer()
            self.running = False
            self.timer.stop()
            self.blink.stop()
            self.colon_opacity = 1.0
            self.blink_direction = -1
            self.colon.setStyleSheet(
                "color: #E6E6FA; background: transparent;"
            )
        else:
            self.running = True
            self.last_tick = time.monotonic()
            self.timer.start()
            self.blink.start()

    def reset_timer(self):
        self.running = False
        self.timer.stop()
        self.blink.stop()
        self.click_timer.stop()
        self.elapsed = 0.0
        self.last_tick = None
        self.colon_opacity = 1.0
        self.blink_direction = -1
        self.colon.setStyleSheet(
            "color: #E6E6FA; background: transparent;"
        )
        self.refresh_display()

    def handle_single_click(self):
        self.toggle_timer()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )
            self.press_position = event.globalPosition().toPoint()
            self.dragged = False

        elif event.button() == Qt.MouseButton.RightButton:
            self.reset_timer()

    def mouseMoveEvent(self, event):
        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self.drag_position is not None
        ):
            current = event.globalPosition().toPoint()

            if (
                current - self.press_position
            ).manhattanLength() > QApplication.startDragDistance():
                self.dragged = True
                self.click_timer.stop()

            if self.dragged:
                self.move(current - self.drag_position)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.dragged:
                self.click_timer.start()

            self.drag_position = None
            self.press_position = None
            self.dragged = False

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.click_timer.stop()
            QApplication.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TimerOverlay()
    sys.exit(app.exec())
