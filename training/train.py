"""
NetSentinel AI - Training Pipeline
====================================
"""

import argparse
import logging
import os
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

from models import LSTMDynamicsModel, TransformerDynamicsModel, MITREStageClassifier
from training.data_prep import preprocess_dataset

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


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


def train_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss = 0.0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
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
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            if isinstance(out, tuple):
                out = out[0]
            loss = criterion(out, y)
            total_loss += loss.item() * x.size(0)
    return total_loss / len(loader.dataset)


def train_model(model, train_loader, val_loader, epochs=50, lr=1e-3, device=None):
    if device is None:
        device = get_device()
    model = model.to(device)
    optimizer = optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()
    best_loss = float("inf")
    for epoch in range(epochs):
        train_loss = train_epoch(model, train_loader, optimizer, criterion, device)
        val_loss = validate(model, val_loader, criterion, device)
        if val_loss < best_loss:
            best_loss = val_loss
            torch.save(model.state_dict(), f"best_model_epoch_{epoch+1}.pt")
        logger.info(f"Epoch {epoch+1}/{epochs} - Train: {train_loss:.4f}, Val: {val_loss:.4f}")
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["lstm", "transformer", "mitre", "all"], default="all")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--data-dir", default="data/processed")
    args = parser.parse_args()
    device = get_device()
    logger.info(f"Using device: {device}")
    X_train, X_val, X_test, y_train, y_val, y_test = preprocess_dataset(args.data_dir, test_size=0.2, val_size=0.1)
    train_ds = TensorDataset(torch.FloatTensor(X_train), torch.FloatTensor(y_train))
    val_ds = TensorDataset(torch.FloatTensor(X_val), torch.FloatTensor(y_val))
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size)
    if args.model in ["lstm", "all"]:
        logger.info("Training LSTM dynamics model...")
        lstm = LSTMDynamicsModel(input_dim=X_train.shape[1])
        train_model(lstm, train_loader, val_loader, args.epochs, args.lr, device)
    if args.model in ["transformer", "all"]:
        logger.info("Training Transformer dynamics model...")
        transformer = TransformerDynamicsModel(input_dim=X_train.shape[1])
        train_model(transformer, train_loader, val_loader, args.epochs, args.lr, device)
    if args.model in ["mitre", "all"]:
        logger.info("Training MITRE stage classifier...")
        mitre = MITREStageClassifier(input_dim=X_train.shape[1], num_classes=6)
        train_model(mitre, train_loader, val_loader, args.epochs, args.lr, device)


if __name__ == "__main__":
    main()
