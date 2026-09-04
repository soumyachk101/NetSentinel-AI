"""DEPRECATED compatibility shim — do not add new code here.

Single source of truth for world-model architectures is
``services/world_model/`` (``lstm_model.py``, ``transformer_model.py``,
``gnn_model.py``, ``model.py``). This module only re-exports the legacy
names (``LSTMDynamicsModel``, ``TransformerDynamicsModel``,
``MITREStageClassifier``, ``MITRE_STAGES``) so old imports keep working:

    from models.world_models import LSTMDynamicsModel  # legacy, deprecated
    from services.world_model.lstm_model import LSTMDynamicsModel  # canonical

The old constructor kwarg ``input_dim`` is accepted as an alias of
``state_dim``. Importing this module emits a ``DeprecationWarning``.
"""

from __future__ import annotations

import warnings

import torch
import torch.nn as nn

warnings.warn(
    "models.world_models is deprecated; import from services.world_model instead "
    "(e.g. services.world_model.lstm_model.LSTMDynamicsModel).",
    DeprecationWarning,
    stacklevel=2,
)

from services.world_model.lstm_model import LSTMDynamicsModel as _LSTMDynamicsModel
from services.world_model.transformer_model import (
    TemporalTransformerModel as _TemporalTransformerModel,
)


class LSTMDynamicsModel(_LSTMDynamicsModel):
    """Legacy alias accepting ``input_dim`` for ``state_dim``."""

    def __init__(self, input_dim: int = 32, **kwargs) -> None:
        kwargs.setdefault("state_dim", input_dim)
        super().__init__(**kwargs)


class TransformerDynamicsModel(_TemporalTransformerModel):
    """Legacy alias with old lightweight defaults, accepting ``input_dim``."""

    def __init__(
        self,
        input_dim: int = 32,
        d_model: int = 128,
        nhead: int = 4,
        **kwargs,
    ) -> None:
        kwargs.setdefault("state_dim", input_dim)
        super().__init__(d_model=d_model, nhead=nhead, **kwargs)


class MITREStageClassifier(nn.Module):
    """6-way MITRE ATT&CK stage classifier (legacy simple MLP).

    Canonical implementations live in ``services/prediction/mitre_mapper.py``
    (rule-based mapper) and ``training/models.py`` (layer-norm variant).
    Kept here only for backward compatibility with existing checkpoints.
    """

    def __init__(self, input_dim: int = 32, num_classes: int = 6):
        super().__init__()
        self.fc1 = nn.Linear(input_dim, 128)
        self.fc2 = nn.Linear(128, 64)
        self.fc3 = nn.Linear(64, num_classes)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.relu(self.fc2(x))
        return self.fc3(x)


MITRE_STAGES = ["normal", "reconnaissance", "initial_access", "lateral_movement", "command_and_control", "exfiltration"]

__all__ = [
    "LSTMDynamicsModel",
    "TransformerDynamicsModel",
    "MITREStageClassifier",
    "MITRE_STAGES",
]
