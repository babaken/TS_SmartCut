"""書き終えてから置き換える保存 (system/atomic_file.py)。

project ファイルや settings.json を上書きで保存していて、途中で失敗すると前の中身も失われた
(2026-12-08 のレビュー)。"""

import os

import pytest

from ts_smartcut.core.project_manager import ProjectManager
from ts_smartcut.core.settings_manager import SettingsManager
from ts_smartcut.errors import ProjectError
from ts_smartcut.models import AppSettings
from ts_smartcut.system import atomic_file
from ts_smartcut.system.atomic_file import write_text_atomic

from tests.test_project_manager import _sample_project


def test_writes_the_text(tmp_path):
    path = tmp_path / "a.json"
    write_text_atomic(path, "first\n")
    write_text_atomic(path, "second\n")
    assert path.read_text(encoding="utf-8") == "second\n"
    assert os.listdir(tmp_path) == ["a.json"]  # 一時ファイルは残らない


def test_a_failed_write_keeps_the_old_contents(tmp_path, monkeypatch):
    path = tmp_path / "a.json"
    path.write_text("old", encoding="utf-8")

    def fail(*_args):
        raise OSError("disk full")

    monkeypatch.setattr(atomic_file.os, "fsync", fail)
    with pytest.raises(OSError):
        write_text_atomic(path, "new")
    assert path.read_text(encoding="utf-8") == "old"
    assert os.listdir(tmp_path) == ["a.json"]


def test_a_failed_replace_keeps_the_old_contents(tmp_path, monkeypatch):
    path = tmp_path / "a.json"
    path.write_text("old", encoding="utf-8")

    def fail(*_args):
        raise OSError("cannot replace")

    monkeypatch.setattr(atomic_file.os, "replace", fail)
    with pytest.raises(OSError):
        write_text_atomic(path, "new")
    assert path.read_text(encoding="utf-8") == "old"
    assert os.listdir(tmp_path) == ["a.json"]


def test_project_and_settings_keep_the_old_file_when_saving_fails(tmp_path, monkeypatch):
    project_path = tmp_path / "p.json"
    ProjectManager.save_project(_sample_project(), project_path)
    settings_path = tmp_path / "settings.json"
    SettingsManager.save(AppSettings(), settings_path)
    before = (project_path.read_bytes(), settings_path.read_bytes())

    def fail(*_args):
        raise OSError("disk full")

    monkeypatch.setattr(atomic_file.os, "fsync", fail)
    with pytest.raises(ProjectError):
        ProjectManager.save_project(_sample_project(), project_path)
    with pytest.raises(OSError):
        SettingsManager.save(AppSettings(), settings_path)
    assert (project_path.read_bytes(), settings_path.read_bytes()) == before
    assert sorted(os.listdir(tmp_path)) == ["p.json", "settings.json"]
