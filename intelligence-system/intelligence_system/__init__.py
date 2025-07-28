"""
Chat Archive Intelligence Extraction & Agentic Integration System

A comprehensive system for extracting actionable intelligence from chat archives
and integrating it with agentic ecosystems.

Key Features:
- Multi-platform chat archive parsing (GPT, Gemini, Claude)
- Semantic analysis and concept extraction
- Real-time intelligence querying via REST API
- Agent integration with context augmentation
- Vector-based similarity search and dependency mapping

Author: Intelligence System Team
License: MIT
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Intelligence System Team"
__license__ = "MIT"

# Core imports for easy access
from .core.config import Config
from .core.exceptions import IntelligenceSystemError
from .extraction.engine import ExtractionEngine
from .api.client import IntelligenceClient

__all__ = [
    "Config",
    "IntelligenceSystemError", 
    "ExtractionEngine",
    "IntelligenceClient",
    "__version__",
    "__author__",
    "__license__"
]
