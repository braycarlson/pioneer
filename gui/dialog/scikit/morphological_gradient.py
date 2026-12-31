from __future__ import annotations

from gui.dialog.scikit.dialog import ScikitDialog
from gui.dialog.widget import IterationWidget
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Any


class ScikitMorphologicalGradient(ScikitDialog):
    filter_name = 'morphological_gradient'
    title = 'Morphological Gradient'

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
            'signal': 'scikit_morphological_gradient'
        }
