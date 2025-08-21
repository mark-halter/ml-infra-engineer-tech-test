from __future__ import annotations
from typing import Dict, Any
from .base import AlertSink
import json
import sys

class PrintAlert(AlertSink):
    def send(self, payload: Dict[str, Any]) -> None:
        sys.stdout.write(json.dumps(payload) + "\n")
        sys.stdout.flush()
