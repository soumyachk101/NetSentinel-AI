"""models/ package — checkpoint dir + deprecated arch shim.

``models/world_models.py`` is a deprecated re-export of
``services/world_model/`` (the single source of truth). These top-level
re-exports exist only so legacy ``from models import X`` imports keep
working; new code must import from ``services.world_model.*``.
"""

from models.world_models import (
    LSTMDynamicsModel,
    MITREStageClassifier,
    MITRE_STAGES,
    TransformerDynamicsModel,
)

__all__ = [
    "LSTMDynamicsModel",
    "TransformerDynamicsModel",
    "MITREStageClassifier",
    "MITRE_STAGES",
]
