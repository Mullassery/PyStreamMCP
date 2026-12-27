"""Optimization module for PyStreamMCP.

Advanced query optimization techniques:
- Query decomposition
- Parallel execution planning
- Cost-quality tradeoffs
- Streaming context windows
- Multi-agent context sharing
"""

from .advanced import (
    CostOptimizationEngine,
    MultiAgentContextSharing,
    StreamingContextWindow,
)
from .decomposition import DecompositionPlan, QueryDecomposer, QueryType

__all__ = [
    "CostOptimizationEngine",
    "DecompositionPlan",
    "MultiAgentContextSharing",
    "QueryDecomposer",
    "QueryType",
    "StreamingContextWindow",
]
