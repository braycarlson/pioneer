from __future__ import annotations

from gui.menu.base import FilterMenu


class CompositeMenu(FilterMenu):
    label = '&Composite'

    def build(self) -> None:
        actions = [('Segmentation', 'composite_segmentation')]
        self.add_actions(self, actions)
