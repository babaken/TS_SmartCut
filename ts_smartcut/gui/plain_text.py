"""Show every label and message box text as plain text.

Qt guesses whether a QLabel's or QMessageBox's text is HTML (Qt::AutoText).
Station and programme names from the recording's SI, file names and ffmpeg's
messages go into many of them, and text that looked like HTML was drawn as
HTML (2026-12-07 security audit; display only, no scripts or network). The
app's own texts never use HTML, so every label and message box whose format
was left at AutoText is switched to plain text when it is shown. A widget that
wants HTML sets Qt.TextFormat.RichText itself (the About box).
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox

_SHOW = QEvent.Type.Show
_AUTO = Qt.TextFormat.AutoText
_PLAIN = Qt.TextFormat.PlainText


class _PlainTextFilter(QObject):
    def eventFilter(self, obj: QObject, event: QEvent) -> bool:  # noqa: N802 - Qt の名前
        if event.type() == _SHOW and isinstance(obj, (QLabel, QMessageBox)) and obj.textFormat() == _AUTO:
            obj.setTextFormat(_PLAIN)
        return False


_filter: Optional[_PlainTextFilter] = None


def install_plain_text_filter(app: Optional[QApplication] = None) -> None:
    """アプリ全体に一度だけ入れる(2 度目以降は何もしない)。"""
    global _filter
    app = app or QApplication.instance()
    if app is None or _filter is not None:
        return
    _filter = _PlainTextFilter(app)
    app.installEventFilter(_filter)
