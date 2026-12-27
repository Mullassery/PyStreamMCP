"""
PyStreamMCP - Intelligence layer for AI agents

Query optimization, context discovery, and cost reduction for LLM applications.
Reduces token usage by 60-75% while maintaining quality.

Includes StatGuardian integration for data quality validation.
"""

__version__ = "3.3.5"

from .agent import Agent, QueryResult
from .context import Context, ContextType, ContextWindow
from .discovery import (
    DataSource,
    DiscoveredSource,
    Discovery,
    SourceRegistry,
    SourceType,
)
from .query import Query, QueryConstraints, QueryIntent

# Optimization imports
try:
    from .optimization import (
        CostMetrics,
        OptimizationStrategy,
        OptimizationTechnique,
        StrategyType,
    )
except (ImportError, AttributeError):
    # Fallback: Phase 3+ uses new optimization module structure
    try:
        from .optimization import OptimizationTechnique, StrategyType

        OptimizationStrategy = None
        CostMetrics = None
    except (ImportError, AttributeError):
        OptimizationStrategy = None
        StrategyType = None
        OptimizationTechnique = None
        CostMetrics = None
# Sprint 1: Framework Integration & Server
from .adapters import (
    AdapterConfig,
    AdapterRegistry,
    AgentFrameworkAdapter,
    FrameworkType,
)
from .adapters import QueryResult as AdapterQueryResult  # noqa: F401
from .quality import (
    QualityCheck,
    QualityStatus,
    QualityValidator,
    ValidationGate,
    ValidationResult,
)

# Optional: MCP and API servers (require additional dependencies)
try:
    from .mcp_server import PyStreamMCPServer
except ImportError:
    PyStreamMCPServer = None

try:
    from .api import PyStreamMCPAPI, create_app
except ImportError:
    PyStreamMCPAPI = None
    create_app = None

# MCP 2.0 Support (v0.3+) — Multi-project orchestration & federation
from ._mcp_connector import Orchestrator
from .experimental import ExperimentalIntegrationError
from .federation import (
    FederatedQueryEngine,
    FederatedResult,
    FederationUnavailable,
    execute_federated,
)

__all__ = [  # noqa: PLE0604 - every entry is a string
    # Core
    "Agent",
    "QueryResult",
    "Query",
    "QueryIntent",
    "QueryConstraints",
    "Context",
    "ContextType",
    "ContextWindow",
    "Discovery",
    "DiscoveredSource",
    "SourceType",
    "SourceRegistry",
    "DataSource",
    # Legacy optimization (optional, phase 1-2)
    *((["OptimizationStrategy"]) if OptimizationStrategy else []),
    *((["StrategyType"]) if StrategyType else []),
    *((["OptimizationTechnique"]) if OptimizationTechnique else []),
    *((["CostMetrics"]) if CostMetrics else []),
    # Quality Validation (StatGuardian integration)
    "QualityValidator",
    "ValidationGate",
    "ValidationResult",
    "QualityStatus",
    "QualityCheck",
    # Sprint 1: Adapters & Servers
    "AgentFrameworkAdapter",
    "AdapterConfig",
    "AdapterRegistry",
    "FrameworkType",
    *((["PyStreamMCPServer"]) if PyStreamMCPServer else []),
    *((["PyStreamMCPAPI"]) if PyStreamMCPAPI else []),
    *((["create_app"]) if create_app else []),
    # MCP 2.0 (v0.3+)
    "Orchestrator",
    "FederatedQueryEngine",
    "FederatedResult",
    "FederationUnavailable",
    "execute_federated",
    "ExperimentalIntegrationError",
]
