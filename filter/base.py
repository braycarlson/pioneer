from __future__ import annotations

from abc import (
    ABC,
    abstractmethod
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np
    import numpy.typing as npt
    from typing_extensions import Any


class BaseFilter(ABC):
    def __init__(self, parameter: dict[str, Any]):
        assert isinstance(parameter, dict)

        self.is_visible = True
        self.parameter = parameter

    @abstractmethod
    def apply(self, image: npt.NDArray[np.uint8]) -> npt.NDArray:
        raise NotImplementedError
