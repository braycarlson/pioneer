from __future__ import annotations

import bootstrap
import cv2
import os
import resource
import sys

from constant import GUI
from gui.window import Window
from PyQt6.QtWidgets import QApplication


def configure() -> None:
    cv2.setNumThreads(bootstrap.THREADS)

    page = os.sysconf('SC_PAGE_SIZE')
    pages = os.sysconf('SC_PHYS_PAGES')
    physical = page * pages
    limit = min(8 * 1024 ** 3, max(2 * 1024 ** 3, physical // 2))
    _, hard = resource.getrlimit(resource.RLIMIT_AS)

    if hard != resource.RLIM_INFINITY:
        limit = min(limit, hard)

    try:
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (OSError, ValueError) as error:
        print(f'Could not set memory limit: {error}', file=sys.stderr)


def main() -> None:
    configure()

    app = QApplication(sys.argv)

    window = Window()
    window.showMaximized()
    window.setFocus()

    stylesheet = GUI.joinpath('stylesheet.qss')

    with open(stylesheet, 'r') as handle:
        stylesheet = handle.read()

    app.setStyle('fusion')
    app.setStyleSheet(stylesheet)

    handle = app.exec()
    sys.exit(handle)


if __name__ == '__main__':
    main()
