"""
codeXglitch - Lightweight, Offline Static Code Analysis Tool for Python.
"""

__version__ = "1.0.1"
__author__ = "CHANDU SR"

from .analyzer import CodeAnalyzer, Finding, scan_file, scan_code

__all__ = [
    "CodeAnalyzer",
    "Finding",
    "scan_file",
    "scan_code",
    "__version__",
]
