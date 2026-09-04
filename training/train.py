"""
NetSentinel AI - Training Pipeline
====================================
"""

import argparse
import logging
import os
import pickle
import sys
from pathlib import Path
from typing import Optional

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent))

from services.world_model.lstm_model import LSTMDynamicsModel
from services.world_model.transformer_model import (
    TemporalTransformerModel as TransformerDynamicsModel,
)
from services.world_model.gnn_model import GNNDynamicsModel

try:
    from training.models import MITREStageClassifier
except ImportError:  # legacy fallback (do not edit models/world_models.py)
    from models.world_models import MITREStageClassifier

from training.data_prep import preprocess_dataset

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

MODEL_CHOICES = ["lstm", "transformer", "gnn", "mitre", "all"]


def set_seed(seed: int = 42):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def _is_gnn(model) -> bool:
    return isinstance(model, GNNDynamicsModel)


def _gnn_batch_to_data(x_seq: torch.Tensor, device: torch.device):
    """Build a minimal chain-graph PyG Data object for a tensor batch.

    x_seq: (batch, seq_len, node_dim) -> one graph with `batch` nodes
    using the last time step as node features.
    """
    from torch_geometric.data import Data

    x_seq = x_seq.to(device)
    node_x = x_seq[:, -1, :].contiguous()
    n = node_x.size(0)
    if n < 2:
        edge_index = torch.zeros((2, 0), dtype=torch.long, device=device)
    else:
        row = torch.arange(n - 1, device=device)
        col = torch.arange(1, n, device=device)
        edge_index = torch.stack(
            [torch.cat([row, col]), torch.cat([col, row])]
        ).contiguous()
    edge_attr = torch.ones(
        (edge_index.size(1), 8), dtype=torch.float, device=device
    )
    batch = torch.zeros(n, dtype=torch.long, device=device)
    return Data(x=node_x, edge_index=edge_index, edge_attr=edge_attr, batch=batch)


def train_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss = 0.0
    is_gnn = _is_gnn(model)
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        if is_gnn:
            data = _gnn_batch_to_data(x, device)
            out = model(data)
        else:
            out = model(x)
        if isinstance(out, tuple):
            out = out[0]
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * x.size(0)
    return total_loss / len(loader.dataset)


def validate(model, loader, criterion, device):
    model.eval()
    total_loss = 0.0
    is_gnn = _is_gnn(model)
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            if is_gnn:
                data = _gnn_batch_to_data(x, device)
                out = model(data)
            else:
                out = model(x)
            if isinstance(out, tuple):
                out = out[0]
            loss = criterion(out, y)
            total_loss += loss.item() * x.size(0)
    return total_loss / len(loader.dataset)


def train_model(model, train_loader, val_loader, epochs=50, lr=1e-3, device=None,
                save_path: Optional[str] = None, criterion=None):
    if device is None:
        device = get_device()
    model = model.to(device)
    if criterion is None:
        criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)
    best_loss = float("inf")
    best_epoch = 0
    for epoch in range(epochs):
        train_loss = train_epoch(model, train_loader, optimizer, criterion, device)
        val_loss = validate(model, val_loader, criterion, device)
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch + 1
            if save_path:
                Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                torch.save(model.state_dict(), save_path)
            else:
                torch.save(model.state_dict(), f"best_model_epoch_{epoch+1}.pt")
        logger.info(f"Epoch {epoch+1}/{epochs} - Train: {train_loss:.4f}, Val: {val_loss:.4f}")
    logger.info(f"Best val loss: {best_loss:.4f} at epoch {best_epoch}")
    return model, best_loss


def load_train_config(config_path: str) -> dict:
    """Load training YAML config with graceful fallback (no pyyaml OK).

    Supports both nested keys (model.type, training.epochs,
    training.batch_size, training.learning_rate, data.processed_dir /
    data.data_dir) and flat keys (model, epochs, batch_size, lr,
    data_dir).
    """
    values: dict = {}
    text = Path(config_path).read_text()
    try:
        import yaml  # type: ignore

        cfg = yaml.safe_load(text) or {}
        model = cfg.get("model", {})
        training = cfg.get("training", {})
        data = cfg.get("data", {})
        if isinstance(model, dict) and model.get("type"):
            values["model"] = str(model["type"])
        elif isinstance(model, str):
            values["model"] = model
        if isinstance(training, dict):
            if "epochs" in training:
                values["epochs"] = int(training["epochs"])
            if "batch_size" in training:
                values["batch_size"] = int(training["batch_size"])
            if "learning_rate" in training:
                values["lr"] = float(training["learning_rate"])
            if "lr" in training:
                values["lr"] = float(training["lr"])
        if isinstance(data, dict):
            if "processed_dir" in data:
                values["data_dir"] = str(data["processed_dir"])
            elif "data_dir" in data:
                values["data_dir"] = str(data["data_dir"])
        # Flat fallbacks.
        for key in ("epochs", "batch_size", "lr", "model", "data_dir"):
            if key not in values and key in cfg:
                values[key] = cfg[key]
        return values
    except ImportError:
        logger.warning("pyyaml not installed; using minimal config parser.")
    except Exception as exc:
        logger.warning("Failed to parse %s with yaml (%s); using fallback.", config_path, exc)

    # Minimal line-based fallback parser for `key: value` (+ 2-space nesting).
    section = ""
    nested: dict = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not raw.startswith((" ", "\t")) and line.strip().endswith(":"):
            section = line.strip()[:-1]
            nested.setdefault(section, {})
            continue
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip().strip("\"'")
        if raw.startswith((" ", "\t")) and section:
            nested.setdefault(section, {})[k] = v
        else:
            nested[k] = v

    def _sec(*names):
        for n in names:
            if n in nested:
                sec = nested[n]
                if isinstance(sec, dict):
                    return sec
        return {}

    model_sec = _sec("model")
    if isinstance(model_sec, dict) and model_sec.get("type"):
        values["model"] = str(model_sec["type"])
    training_sec = _sec("training")
    if training_sec.get("epochs"):
        values["epochs"] = int(training_sec["epochs"])
    if training_sec.get("batch_size"):
        values["batch_size"] = int(training_sec["batch_size"])
    if training_sec.get("learning_rate"):
        values["lr"] = float(training_sec["learning_rate"])
    elif training_sec.get("lr"):
        values["lr"] = float(training_sec["lr"])
    data_sec = _sec("data")
    if data_sec.get("processed_dir"):
        values["data_dir"] = str(data_sec["processed_dir"])
    elif data_sec.get("data_dir"):
        values["data_dir"] = str(data_sec["data_dir"])
    for key in ("epochs", "batch_size", "lr", "model", "data_dir"):
        if key not in values and key in nested and not isinstance(nested[key], dict):
            values[key] = nested[key]
    if "epochs" in values:
        values["epochs"] = int(values["epochs"])
    if "batch_size" in values:
        values["batch_size"] = int(values["batch_size"])
    if "lr" in values:
        values["lr"] = float(values["lr"])
    return values


def _unpack_split(split):
    """Handle DatasetSplit dataclass (or legacy 6/7-tuple)."""
    if isinstance(split, tuple):
        parts = list(split)
        X_train, X_val, X_test, y_train, y_val, y_test = parts[:6]
        scaler = parts[6] if len(parts) > 6 else None
        return X_train, X_val, X_test, y_train, y_val, y_test, scaler
    return (
        split.X_train,
        split.X_val,
        split.X_test,
        split.y_train,
        split.y_val,
        split.y_test,
        split.scaler,
    )


def _encode_labels(y_train, y_val, y_test):
    """Encode string labels to ints for CrossEntropy; pass through numeric."""
    y_train = np.asarray(y_train)
    if y_train.dtype.kind in ("O", "U", "S"):
        from sklearn.preprocessing import LabelEncoder

        le = LabelEncoder()
        y_train_enc = le.fit_transform(y_train.astype(str))
        y_val_enc = le.transform(np.asarray(y_val).astype(str))
        y_test_enc = le.transform(np.asarray(y_test).astype(str))
        return y_train_enc, y_val_enc, y_test_enc, len(le.classes_)
    return (
        np.asarray(y_train),
        np.asarray(y_val),
        np.asarray(y_test),
        int(len(np.unique(y_train))),
    )


def build_loaders(X_train, y_train, X_val, y_val, batch_size: int, kind: str):
    """Build DataLoaders; dynamics models get (seq, target) pairs."""
    if kind == "mitre":
        train_ds = TensorDataset(
            torch.FloatTensor(np.asarray(X_train)),
            torch.LongTensor(np.asarray(y_train)),
        )
        val_ds = TensorDataset(
            torch.FloatTensor(np.asarray(X_val)),
            torch.LongTensor(np.asarray(y_val)),
        )
    else:
        # Sequence input (n, 1, feat); reconstruction target (n, feat).
        train_ds = TensorDataset(
            torch.FloatTensor(np.asarray(X_train)).unsqueeze(1),
            torch.FloatTensor(np.asarray(X_train)),
        )
        val_ds = TensorDataset(
            torch.FloatTensor(np.asarray(X_val)).unsqueeze(1),
            torch.FloatTensor(np.asarray(X_val)),
        )
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size)
    return train_loader, val_loader


def main():
    parser = argparse.ArgumentParser(description="Train NetSentinel world models.")
    parser.add_argument("--config", default=None, help="Path to YAML train config.")
    parser.add_argument("--model", choices=MODEL_CHOICES, default="all")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--data-dir", default="data/processed")
    parser.add_argument("--output-dir", default="models")
    args = parser.parse_args()

    # --config overrides defaults (explicit CLI flags win when non-default).
    defaults = {"model": "all", "epochs": 50, "batch_size": 32,
                "lr": 1e-3, "data_dir": "data/processed"}
    if args.config:
        cfg_values = load_train_config(args.config)
        for key in ("model", "epochs", "batch_size", "lr", "data_dir"):
            if key in cfg_values and getattr(args, key) == defaults[key]:
                setattr(args, key, cfg_values[key])
                logger.info("Config %s: %s=%s", args.config, key, cfg_values[key])

    set_seed()
    device = get_device()
    logger.info(f"Using device: {device}")
    split = preprocess_dataset(args.data_dir, test_size=0.2, val_size=0.1)
    X_train, X_val, X_test, y_train, y_val, y_test, scaler = _unpack_split(split)
    n_features = np.asarray(X_train).shape[1]
    logger.info(
        "Data: train=%d val=%d test=%d features=%d",
        len(X_train), len(X_val), len(X_test), n_features,
    )
    y_train_enc, y_val_enc, _y_test_enc, num_classes = _encode_labels(
        y_train, y_val, y_test
    )
    num_classes = max(int(num_classes), 2)

    os.makedirs(args.output_dir, exist_ok=True)
    selected = MODEL_CHOICES[:-1] if args.model == "all" else [args.model]

    if "lstm" in selected:
        logger.info("Training LSTM dynamics model...")
        try:
            lstm = LSTMDynamicsModel(state_dim=n_features)
        except TypeError:
            lstm = LSTMDynamicsModel(input_dim=n_features)
        train_loader, val_loader = build_loaders(
            X_train, y_train_enc, X_val, y_val_enc, args.batch_size, "lstm"
        )
        train_model(
            lstm, train_loader, val_loader, args.epochs, args.lr, device,
            save_path=str(Path(args.output_dir) / "lstm_dynamics.pt"),
            criterion=nn.MSELoss(),
        )
    if "transformer" in selected:
        logger.info("Training Transformer dynamics model...")
        try:
            transformer = TransformerDynamicsModel(state_dim=n_features)
        except TypeError:
            transformer = TransformerDynamicsModel(input_dim=n_features)
        train_loader, val_loader = build_loaders(
            X_train, y_train_enc, X_val, y_val_enc, args.batch_size, "transformer"
        )
        train_model(
            transformer, train_loader, val_loader, args.epochs, args.lr, device,
            save_path=str(Path(args.output_dir) / "transformer_dynamics.pt"),
            criterion=nn.MSELoss(),
        )
    if "gnn" in selected:
        logger.info("Training GNN dynamics model...")
        try:
            gnn = GNNDynamicsModel(node_dim=n_features)
        except TypeError:
            gnn = GNNDynamicsModel(input_dim=n_features)
        train_loader, val_loader = build_loaders(
            X_train, y_train_enc, X_val, y_val_enc, args.batch_size, "gnn"
        )
        # PyG GAT ops lack MPS support -> train GNN on CPU.
        gnn_device = torch.device("cpu")
        if device.type != "cpu":
            logger.info("GNN training pinned to CPU (no MPS support in PyG).")
        train_model(
            gnn, train_loader, val_loader, args.epochs, args.lr, gnn_device,
            save_path=str(Path(args.output_dir) / "gnn_dynamics.pt"),
            criterion=nn.MSELoss(),
        )
    if "mitre" in selected:
        logger.info("Training MITRE stage classifier...")
        try:
            mitre = MITREStageClassifier(input_dim=n_features, num_classes=num_classes)
        except TypeError:
            mitre = MITREStageClassifier(state_dim=n_features, num_classes=num_classes)
        train_loader, val_loader = build_loaders(
            X_train, y_train_enc, X_val, y_val_enc, args.batch_size, "mitre"
        )
        train_model(
            mitre, train_loader, val_loader, args.epochs, args.lr, device,
            save_path=str(Path(args.output_dir) / "mitre_dynamics.pt"),
            criterion=nn.CrossEntropyLoss(),
        )

    if scaler is not None:
        scaler_path = Path(args.output_dir) / "scaler.pkl"
        with open(scaler_path, "wb") as f:
            pickle.dump(scaler, f)
        logger.info("Saved scaler to %s.", scaler_path)


if __name__ == "__main__":
    main()
