from __future__ import annotations

from pathlib import Path

import matplotlib as mpl


def walk(file: Path) -> Path | None:
    for parent in [file, *file.parents]:
        if parent.is_dir():
            path = parent.joinpath('venv')

            if path.exists() and path.is_dir():
                return path.parent

    return None


current = Path.cwd()

CWD = walk(current) or current
ASSET = CWD.joinpath('asset')
FILTER = CWD.joinpath('filter')
GUI = CWD.joinpath('gui')
ACTION = GUI.joinpath('icon')

ICON = ASSET.joinpath('pioneer.png')

PREVIEW_CACHE_BUDGET = 256 * 1024 * 1024

PALETTE = mpl.colormaps['tab20']
length = PALETTE.N

color = [
    PALETTE(i)[:3]
    for i in range(length)
]

black = (0, 0, 0)
color.insert(0, black)

COLOR = dict(enumerate(color))
