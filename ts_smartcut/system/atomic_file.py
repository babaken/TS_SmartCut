"""Write a small text file so that a failure never leaves it half written.

Project files and the JSON settings files were overwritten in place: a failure
in the middle (disk full, the PC going down) lost both the new and the old
contents (2026-12-08 review). The text goes to a temporary file next to the
target first and replaces the target only when it is complete.
"""

from __future__ import annotations

import os
import time
import uuid
from pathlib import Path
from typing import Union

# Windows では、ウイルス対策ソフトなどが置き換える先を一瞬開いていると os.replace が失敗する。少し待ってやり直す
_REPLACE_ATTEMPTS = 5
_REPLACE_WAIT_SECONDS = 0.05


def write_text_atomic(path: Union[str, Path], text: str) -> None:
    """text を path に UTF-8 で書く(改行は Path.write_text と同じく OS の形)。書き終えてから置き換えるので、
    途中で失敗しても path は前の中身のまま。失敗した時は OSError を送出し、一時ファイルは消す。"""
    path = Path(path)
    tmp_path = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with open(tmp_path, "x", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        for attempt in range(_REPLACE_ATTEMPTS):
            try:
                os.replace(tmp_path, path)
                return
            except PermissionError:
                if os.name != "nt" or attempt == _REPLACE_ATTEMPTS - 1:
                    raise
                time.sleep(_REPLACE_WAIT_SECONDS)
    except BaseException:
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise
