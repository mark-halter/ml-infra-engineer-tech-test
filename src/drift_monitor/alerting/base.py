from __future__ import annotations
import abc
from typing import Dict, Any

class AlertSink(abc.ABC):
    @abc.abstractmethod
    def send(self, payload: Dict[str, Any]) -> None:
        ...
