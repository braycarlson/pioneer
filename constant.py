from __future__ import annotations

import matplotlib as mpl

from pathlib import Path


def walk(file: Path) -> Path | None:
    assert file.is_absolute()

    for parent in [file, *file.parents]:
        if parent.is_dir():
            path = parent.joinpath('venv')

            if path.is_dir():
                return path.parent

    return None


current = Path.cwd()

CWD = walk(current) or current
ASSET = CWD.joinpath('assets')
FILTER = CWD.joinpath('filter')
GUI = CWD.joinpath('gui')
ACTION = GUI.joinpath('icon')

ICON = ASSET.joinpath('pioneer.png')

PREVIEW_CACHE_BUDGET = 256 * 1024 * 1024

PALETTE = mpl.colormaps['tab20']
length = PALETTE.N
black = (0, 0, 0)

COLOR = (
    black,
    *(PALETTE(i)[:3] for i in range(length)),
)
