"""
RTDS Automation System

RTDSによる複数ケース系統解析の完全自動化システム
"""

__version__ = "1.0.0"
__author__ = "RTDS Automation Team"

from .draft_editor import DraftEditor
from .runtime_controller import RTDSRuntimeController
from .main import RTDSAutomationSystem

__all__ = [
    "DraftEditor",
    "RTDSRuntimeController",
    "RTDSAutomationSystem",
]
