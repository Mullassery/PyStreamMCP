"""Machine learning module for PyStreamMCP.

Advanced optimization using learned models:
- Relevance scoring
- Intent detection
- Query classification
- Auto prompt tagging
- Cost-quality tradeoffs
"""

from .tagging import (
    PromptAnalysis,
    PromptClassifier,
    PromptComplexity,
    PromptIntent,
    PromptTag,
)

__all__ = [
    "IntentDetector",
    "ModelTrainer",
    "PromptAnalysis",
    "PromptClassifier",
    "PromptComplexity",
    "PromptIntent",
    "PromptTag",
    "QueryClassifier",
    "RelevanceModel",
]
