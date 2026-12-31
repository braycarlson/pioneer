from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing_extensions import Any


@dataclass
class FilterItem:
    identifier: str
    library: str
    name: str
    parameter: dict[str, Any] = field(default_factory=dict)
    signal: str = ''
    is_visible: bool = True

    @property
    def display(self) -> str:
        return self.name.title()

    @classmethod
    def from_data(cls, data: Mapping[str, Any]) -> FilterItem:
        assert len(data['identifier']) > 0

        parameter = data.get('parameter')

        if not isinstance(parameter, dict):
            parameter = {}

        return cls(
            identifier=str(data['identifier']),
            library=str(data['library']),
            name=str(data['name']).lower(),
            parameter=dict(parameter),
            signal=str(data['signal'])
        )

    def to_data(self) -> dict[str, Any]:
        return {
            'identifier': self.identifier,
            'library': self.library,
            'name': self.name,
            'parameter': self.parameter,
            'signal': self.signal
        }
