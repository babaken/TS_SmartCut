"""ラベルとメッセージボックスの文字を HTML として描かない (gui/plain_text.py)。

録画の局名・番組名・ファイル名・ffmpeg のメッセージに HTML のような文字があると、Qt が HTML と見なして
飾りとして描いた(2026-12-07 のセキュリティ診断)。"""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox

from ts_smartcut.gui.plain_text import install_plain_text_filter


@pytest.fixture(scope="module")
def app():
    application = QApplication.instance() or QApplication([])
    install_plain_text_filter(application)
    return application


def test_label_with_html_like_text_is_plain(app):
    label = QLabel("<b>GR-A</b>")
    label.show()
    app.processEvents()
    assert label.textFormat() == Qt.TextFormat.PlainText
    label.close()


def test_message_box_with_html_like_text_is_plain(app):
    box = QMessageBox(QMessageBox.Icon.Warning, "t", "<h1>name</h1>")
    box.show()
    app.processEvents()
    assert box.textFormat() == Qt.TextFormat.PlainText
    box.close()


def test_explicit_rich_text_is_kept(app):
    # バージョン情報のように HTML で書くものは RichText を明示する
    box = QMessageBox()
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText("<h3>x</h3>")
    box.show()
    app.processEvents()
    assert box.textFormat() == Qt.TextFormat.RichText
    box.close()


def test_install_twice_is_harmless(app):
    install_plain_text_filter(app)
    install_plain_text_filter(app)
