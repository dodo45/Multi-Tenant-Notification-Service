"""Base vendor interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional
import json


@dataclass
class SendResult:
    """Result of a send attempt."""

    success: bool
    error_message: Optional[str] = None


class BaseVendor(ABC):
    """Abstract base for notification vendors."""

    def __init__(self, config: dict | str | None):
        if isinstance(config, str):
            config = json.loads(config) if config else {}
        self.config = config or {}

    @abstractmethod
    def send_email(self, to: str, subject: str, body: str) -> SendResult:
        """Send email. Override in vendor."""
        raise NotImplementedError

    @abstractmethod
    def send_sms(self, to: str, body: str) -> SendResult:
        """Send SMS. Override in vendor."""
        raise NotImplementedError
