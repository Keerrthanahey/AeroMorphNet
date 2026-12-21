"""Pytest plugin that preloads PyTorch before the test session starts.

On Windows, importing torch *after* pytest has started (capture/signal handling
in place) can fail with ``OSError: [WinError 1114]`` even though torch imports
fine in a plain interpreter. Loading it early, via ``-p torch_preload`` in
pytest.ini, avoids that. When the virtualenv lives inside OneDrive, native DLLs
may also be cloud-only placeholders; reading them first forces hydration.

The plugin is a no-op on non-Windows platforms and when torch is unavailable.
"""

from __future__ import annotations

import glob
import os
import sys
from pathlib import Path


def _hydrate(paths: list[str]) -> None:
    for pattern in paths:
        for f in glob.glob(pattern, recursive=True):
            if Path(f).is_file():
                try:
                    with open(f, "rb") as fh:
                        fh.read()
                except OSError:
                    pass


def _preload() -> None:
    if os.name != "nt":
        return
    site = Path(sys.executable).resolve().parents[1] / "Lib" / "site-packages"
    _hydrate(
        [
            str(site / "torch" / "lib" / "**" / "*"),
            str(site / "torch" / "**" / "*.dll"),
        ]
    )
    try:
        import torch  # noqa: F401
    except Exception:
        pass


_preload()
