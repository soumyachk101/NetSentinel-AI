"""Unified model manager for NetSentinel AI.

The :class:`ModelManager` provides a single interface for loading,
saving, and switching between LSTM, Transformer, and GNN dynamics
models. It handles device selection (CUDA / MPS / CPU) and provides
error-resilient model loading with sensible fallbacks.
"""

from __future__ import annotations

import logging
from enum import Enum
from pathlib import Path
from typing import Optional, Union

import torch
import torch.nn as nn

from services.world_model.lstm_model import LSTMDynamicsModel
from services.world_model.transformer_model import TemporalTransformerModel
from services.world_model.gnn_model import GNNDynamicsModel

logger = logging.getLogger(__name__)


class ModelType(str, Enum):
	"""Supported world model architectures."""

	LSTM = "lstm"
	TRANSFORMER = "transformer"
	GNN = "gnn"


class ModelManager:
	"""Load, save, and manage world dynamics models.

	Provides a unified interface across LSTM, Transformer, and GNN
	architectures. Handles device placement, checkpoint loading with
	error handling, and model instantiation from configuration
	dictionaries.

	Parameters
	----------
	device : str or torch.device, optional
		Device to place models on. Accepts ``"cuda"``, ``"mps"``,
		``"cpu"``, or a ``torch.device`` instance. ``None`` auto-detects
		the best available device. Defaults to ``None``.
	model_dir : str or Path, optional
		Directory for storing and loading model checkpoints.
		Defaults to ``"models"``.
	"""

	SUPPORTED_TYPES: set[str] = {m.value for m in ModelType}

	def __init__(
		self,
		device: Optional[Union[str, torch.device]] = None,
		model_dir: Union[str, Path] = "models",
	) -> None:
		self.model_dir = Path(model_dir)
		self.model_dir.mkdir(parents=True, exist_ok=True)
		self._device = self._resolve_device(device)

		self._models: dict[str, nn.Module] = {}
		self._active_model: Optional[str] = None

		logger.info(
			"ModelManager initialised on device=%s, model_dir=%s.",
			self._device, self.model_dir,
		)

	@staticmethod
	def _resolve_device(
		device: Optional[Union[str, torch.device]],
	) -> torch.device:
		"""Return the best available torch device."""
		if device is not None:
			return torch.device(device)

		if torch.cuda.is_available():
			return torch.device("cuda")
		if hasattr(torch, "backends") and hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
			return torch.device("mps")
		return torch.device("cpu")

	@property
	def device(self) -> torch.device:
		"""Current device used for model operations."""
		return self._device

	def create_model(
		self,
		model_type: Union[str, ModelType],
		state_dim: int = 32,
		**kwargs,
	) -> nn.Module:
		"""Instantiate a dynamics model of the requested type.

		Parameters
		----------
		model_type : str or ModelType
			One of ``"lstm"``, ``"transformer"``, or ``"gnn"``.
		state_dim : int
			Dimensionality of the state vector. Defaults to 32.
		**kwargs
			Additional keyword arguments forwarded to the model constructor.

		Returns
		-------
		nn.Module
			The instantiated model on the configured device.

		Raises
		------
		ValueError
			If ``model_type`` is not recognised.
		"""
		if isinstance(model_type, ModelType):
			model_type = model_type.value

		model_type = model_type.lower()
		if model_type not in self.SUPPORTED_TYPES:
			raise ValueError(
				f"Unsupported model type '{model_type}'. "
				f"Choose from: {sorted(self.SUPPORTED_TYPES)}."
			)

		if model_type == ModelType.LSTM.value:
			model = LSTMDynamicsModel(state_dim=state_dim, **kwargs)
		elif model_type == ModelType.TRANSFORMER.value:
			model = TemporalTransformerModel(state_dim=state_dim, **kwargs)
		elif model_type == ModelType.GNN.value:
			model = GNNDynamicsModel(node_dim=state_dim, **kwargs)
		else:
			raise ValueError(f"Unhandled model type: {model_type}")

		model = model.to(self._device)
		self._models[model_type] = model
		self._active_model = model_type
		logger.info("Created %s model on %s.", model_type, self._device)
		return model

	def save_model(
		self,
		model: nn.Module,
		model_type: Union[str, ModelType],
		version: str = "latest",
	) -> Path:
		"""Save a model checkpoint to ``model_dir``.

		Parameters
		----------
		model : nn.Module
			Model to save.
		model_type : str or ModelType
			Model type identifier used in the filename.
		version : str
			Version tag appended to the filename. Defaults to ``"latest"``.

		Returns
		-------
		Path
			Absolute path of the saved checkpoint.
		"""
		if isinstance(model_type, ModelType):
			model_type = model_type.value
		model_type = model_type.lower()

		file_path = self.model_dir / f"{model_type}_{version}.pt"
		state_dict = model.state_dict()
		torch.save(state_dict, str(file_path))
		logger.info("Model checkpoint saved to %s.", file_path)
		return file_path

	def load_model(
		self,
		model_type: Union[str, ModelType],
		state_dim: int = 32,
		version: str = "latest",
		**model_kwargs,
	) -> Optional[nn.Module]:
		"""Load a model from a checkpoint file.

		If the checkpoint file does not exist, logs a warning and returns
		``None`` rather than raising an exception.

		Parameters
		----------
		model_type : str or ModelType
			Model type identifier.
		state_dim : int
			State vector dimensionality.
		version : str
			Checkpoint version tag.
		**model_kwargs
			Additional model constructor arguments.

		Returns
		-------
		nn.Module or None
			Loaded model, or ``None`` if the checkpoint was not found.
		"""
		if isinstance(model_type, ModelType):
			model_type = model_type.value
		model_type = model_type.lower()

		checkpoint_path = self.model_dir / f"{model_type}_{version}.pt"
		if not checkpoint_path.exists():
			logger.warning("Checkpoint not found at %s — returning None.", checkpoint_path)
			return None

		try:
			model = self.create_model(
				model_type=model_type, state_dim=state_dim, **model_kwargs
			)
			state_dict = torch.load(str(checkpoint_path), map_location=self._device)
			model.load_state_dict(state_dict)
			model.eval()
			logger.info("Loaded %s model from %s.", model_type, checkpoint_path)
			self._models[model_type] = model
			self._active_model = model_type
			return model
		except Exception as exc:
			logger.error(
				"Failed to load %s model from %s: %s.",
				model_type, checkpoint_path, exc,
			)
			return None

	def get_model(self, model_type: Union[str, ModelType]) -> Optional[nn.Module]:
		"""Retrieve a previously created model.

		Parameters
		----------
		model_type : str or ModelType
			Model type identifier.

		Returns
		-------
		nn.Module or None
			The model instance, or ``None`` if it has not been created.
		"""
		if isinstance(model_type, ModelType):
			model_type = model_type.value
		return self._models.get(model_type.lower())

	def set_active_model(self, model_type: Union[str, ModelType]) -> None:
		"""Set the active model for inference operations.

		Parameters
		----------
		model_type : str or ModelType
			Model type identifier.

		Raises
		------
		ValueError
			If the model has not been created yet.
		"""
		if isinstance(model_type, ModelType):
			model_type = model_type.value
		model_type = model_type.lower()

		if model_type not in self._models:
			raise ValueError(
				f"Model '{model_type}' has not been created. "
				f"Call create_model() or load_model() first."
			)
		self._active_model = model_type
		logger.debug("Active model set to '%s'.", model_type)

	def get_active_model(self) -> Optional[nn.Module]:
		"""Return the currently active model, or ``None``."""
		if self._active_model is None:
			return None
		return self._models.get(self._active_model)

	def list_available_models(self) -> list[str]:
		"""Return the list of model type names that have checkpoints on disk.

		Returns
		-------
		list[str]
			Sorted list of model type identifiers with saved checkpoints.
		"""
		models = []
		for p in self.model_dir.glob("*.pt"):
			stem = p.stem
			model_name = stem.rsplit("_", 1)[0]
			if model_name not in models:
				models.append(model_name)
		return sorted(models)
