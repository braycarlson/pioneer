from __future__ import annotations

from gui.dialog.scikit.dialog import ScikitDialog
from gui.dialog.widget import IterationWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class ScikitBlackHat(ScikitDialog):
    filter_name = 'black_hat'
    title = 'Black Hat'

    def build(self) -> None:
        callback = [self.push]
        self.iteration_widget = IterationWidget(callback)

        self.content_layout.addWidget(self.iteration_widget)

    def send(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': {
                'iterations': self.iteration_widget.slider.value(),
            },
            'signal': 'scikit_black_hat'
        }
