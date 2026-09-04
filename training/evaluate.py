"""Model evaluation utilities."""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import torch
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.metrics import roc_auc_score

sys.path.append(str(Path(__file__).resolve().parent.parent))

logger = logging.getLogger(__name__)


def evaluate_model(model, test_loader, device=None):
    """Evaluate model on test data."""
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if isinstance(device, str):
        device = torch.device(device)
    model = model.to(device)
    model.eval()
    all_preds = []
    all_labels = []
    all_scores = []

    with torch.no_grad():
        for x, y in test_loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            if isinstance(out, tuple):
                out = out[0]
            if out.dim() > 1 and out.shape[-1] > 1:
                # Multi-class logits -> predicted class + softmax scores.
                probs = torch.softmax(out, dim=1)
                preds = torch.argmax(out, dim=1)
                all_scores.extend(probs.cpu().numpy())
            else:
                # Binary logit / single output.
                logits = out.reshape(-1)
                probs = torch.sigmoid(logits)
                preds = (probs > 0.5).long()
                all_scores.extend(probs.cpu().numpy())
            all_preds.extend(preds.cpu().numpy().reshape(-1).tolist())
            y_flat = y.reshape(-1).cpu().numpy()
            all_labels.extend(y_flat.tolist())

    y_true = np.array(all_labels)
    y_pred = np.array(all_preds)
    try:
        y_score = np.array(all_scores)
    except Exception:
        y_score = None
    return compute_metrics(y_true, y_pred, y_score=y_score)


def compute_metrics(y_true, y_pred, y_score=None) -> Dict:
    """Compute classification metrics.

    Includes accuracy, weighted F1/precision/recall, false positive
    rate (FPR) derived from the confusion matrix, and ROC-AUC
    (best-effort; ``None`` when it cannot be computed, e.g. single
    class present or multiclass hard-label input).
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    cm = confusion_matrix(y_true, y_pred)

    # --- False positive rate from confusion matrix ---
    try:
        if cm.shape == (2, 2):
            tn, fp, fn, tp = cm.ravel()
            fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        elif cm.size > 0:
            # Macro-averaged one-vs-rest FPR for multiclass.
            total = float(cm.sum())
            fprs = []
            for i in range(cm.shape[0]):
                tp = float(cm[i, i])
                fn = float(cm[i, :].sum() - tp)
                fp = float(cm[:, i].sum() - tp)
                tn = total - tp - fn - fp
                denom = fp + tn
                fprs.append(float(fp / denom) if denom > 0 else 0.0)
            fpr = float(np.mean(fprs)) if fprs else 0.0
        else:
            fpr = 0.0
    except Exception:
        fpr = 0.0

    # --- ROC-AUC (best effort) ---
    roc_auc: Optional[float] = None
    try:
        scores = y_score if y_score is not None else y_pred
        scores = np.asarray(scores)
        n_classes = len(np.unique(y_true))
        if scores.ndim == 2 and scores.shape[1] == 2:
            # Binary probas (n, 2) -> use positive-class column.
            scores_1d = scores[:, 1]
            roc_auc = float(roc_auc_score(y_true, scores_1d))
        elif scores.ndim == 2 and n_classes > 2:
            roc_auc = float(
                roc_auc_score(y_true, scores, multi_class="ovr", average="weighted")
            )
        elif n_classes > 2:
            # Multiclass with hard 1-D predictions cannot be scored
            # directly; try OVR anyway, fall back to None.
            roc_auc = float(
                roc_auc_score(y_true, scores, multi_class="ovr", average="weighted")
            )
        else:
            roc_auc = float(roc_auc_score(y_true, scores))
    except Exception:
        roc_auc = None

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "precision": float(
            precision_score(y_true, y_pred, average="weighted", zero_division=0)
        ),
        "recall": float(
            recall_score(y_true, y_pred, average="weighted", zero_division=0)
        ),
        "fpr": float(fpr),
        "roc_auc": roc_auc,
        "confusion_matrix": cm.tolist(),
    }


def print_metrics(metrics: Dict):
    """Print metrics in a formatted way."""
    logger.info("Model Performance:")
    for key, value in metrics.items():
        if key == "confusion_matrix":
            continue
        if value is None:
            logger.info(f" {key}: n/a")
        elif isinstance(value, float):
            logger.info(f" {key}: {value:.4f}")
        else:
            logger.info(f" {key}: {value}")


def _infer_model_type(model_path: str) -> str:
    name = Path(model_path).stem.lower()
    if "transformer" in name:
        return "transformer"
    if "gnn" in name:
        return "gnn"
    if "mitre" in name or "classifier" in name:
        return "mitre"
    return "lstm"


def _load_split(data_dir: str):
    """Load test split via training.data_prep.preprocess_dataset.

    Falls back to a small synthetic split when the dataset is missing
    so the CLI never crashes on machines without data.
    """
    from training.data_prep import preprocess_dataset

    try:
        split = preprocess_dataset(data_dir)
    except FileNotFoundError as exc:
        logger.warning(
            "Dataset not found (%s). Using synthetic fallback data for evaluation.",
            exc,
        )
        rng = np.random.RandomState(42)
        n, d = 200, 8
        X = rng.randn(n, d)
        y = (X[:, 0] + 0.5 * rng.randn(n) > 0).astype(int)
        n_test = 40
        from training.data_prep import DatasetSplit
        from sklearn.preprocessing import StandardScaler

        scaler = StandardScaler().fit(X[:-n_test])
        split = DatasetSplit(
            X_train=scaler.transform(X[:-n_test]),
            X_val=scaler.transform(X[-n_test:]),
            X_test=scaler.transform(X[-n_test:]),
            y_train=y[:-n_test],
            y_val=y[-n_test:],
            y_test=y[-n_test:],
            scaler=scaler,
        )
    if isinstance(split, tuple):
        parts = list(split)
        while len(parts) < 7:
            parts.append(None)
        X_train, X_val, X_test, y_train, y_val, y_test, _scaler = parts[:7]
    else:
        X_train, X_val, X_test = split.X_train, split.X_val, split.X_test
        y_train, y_val, y_test = split.y_train, split.y_val, split.y_test
    return X_train, X_val, X_test, y_train, y_val, y_test


def _encode_labels(y_train, y_test):
    """Encode string labels to ints; pass through numeric labels."""
    y_train = np.asarray(y_train)
    y_test = np.asarray(y_test)
    if y_train.dtype.kind in ("O", "U", "S") or y_test.dtype.kind in (
        "O",
        "U",
        "S",
    ):
        from sklearn.preprocessing import LabelEncoder

        le = LabelEncoder()
        y_train_enc = le.fit_transform(y_train.astype(str))
        try:
            y_test_enc = le.transform(y_test.astype(str))
        except ValueError:
            # Unseen labels in test -> map unknowns to most frequent train class.
            known = set(le.classes_.tolist())
            fallback = str(y_train[0])
            mapped = [str(v) if str(v) in known else fallback for v in y_test]
            y_test_enc = le.transform(mapped)
        return y_train_enc, y_test_enc, {str(c): int(i) for i, c in enumerate(le.classes_)}
    return y_train, y_test, None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evaluate a trained world model.")
    parser.add_argument("--model-path", default="models/lstm_dynamics.pt")
    parser.add_argument("--data-dir", default="data/processed")
    parser.add_argument("--output-json", default=None)
    parser.add_argument(
        "--model-type",
        default=None,
        choices=["lstm", "transformer", "gnn", "mitre"],
        help="Model architecture. Defaults to auto-detect from --model-path.",
    )
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )

    model_type = args.model_type or _infer_model_type(args.model_path)
    X_train, _X_val, X_test, y_train, _y_val, y_test = _load_split(args.data_dir)
    _y_train_enc, y_test_enc, label_map = _encode_labels(y_train, y_test)
    n_features = np.asarray(X_test).shape[1]
    num_classes = int(len(np.unique(np.asarray(y_test_enc))))

    metrics: Dict
    if model_type == "mitre":
        from torch.utils.data import DataLoader, TensorDataset

        try:
            from training.models import MITREStageClassifier
        except ImportError:  # legacy fallback (do not edit that file)
            from models.world_models import MITREStageClassifier

        try:
            model = MITREStageClassifier(
                state_dim=n_features, num_classes=max(num_classes, 2)
            )
        except TypeError:
            model = MITREStageClassifier(
                input_dim=n_features, num_classes=max(num_classes, 2)
            )
        if Path(args.model_path).exists():
            try:
                state = torch.load(args.model_path, map_location="cpu")
                model.load_state_dict(state, strict=False)
                logger.info("Loaded classifier weights from %s.", args.model_path)
            except Exception as exc:
                logger.warning(
                    "Could not load weights from %s (%s); using init weights.",
                    args.model_path,
                    exc,
                )
        else:
            logger.warning(
                "Model file %s not found; evaluating with random init weights.",
                args.model_path,
            )
        test_ds = TensorDataset(
            torch.FloatTensor(np.asarray(X_test)),
            torch.LongTensor(np.asarray(y_test_enc)),
        )
        test_loader = DataLoader(test_ds, batch_size=args.batch_size)
        metrics = evaluate_model(model, test_loader)
    else:
        # Dynamics models (lstm/transformer/gnn) are regressors: evaluate
        # next-state reconstruction error and derive anomaly-detection
        # classification metrics by thresholding the error.
        from services.world_model.model import ModelManager

        manager = ModelManager()
        try:
            model = manager.create_model(model_type, state_dim=n_features)
        except Exception as exc:
            logger.warning(
                "Could not create %s model (%s); falling back to lstm.",
                model_type,
                exc,
            )
            model_type = "lstm"
            model = manager.create_model(model_type, state_dim=n_features)
        if Path(args.model_path).exists():
            try:
                state = torch.load(args.model_path, map_location="cpu")
                model.load_state_dict(state, strict=False)
                logger.info("Loaded dynamics weights from %s.", args.model_path)
            except Exception as exc:
                logger.warning(
                    "Could not load weights from %s (%s); using init weights.",
                    args.model_path,
                    exc,
                )
        else:
            logger.warning(
                "Model file %s not found; evaluating with random init weights.",
                args.model_path,
            )
        model.eval()
        if model_type == "gnn":
            logger.warning(
                "GNN expects graph input; running smoke inference instead of "
                "tabular evaluation."
            )
            metrics = {
                "accuracy": 0.0,
                "f1": 0.0,
                "precision": 0.0,
                "recall": 0.0,
                "fpr": 0.0,
                "roc_auc": None,
                "confusion_matrix": [],
                "note": "gnn tabular evaluation not applicable; smoke test only",
                "model_type": model_type,
            }
        else:
            X_seq = torch.FloatTensor(np.asarray(X_test)).unsqueeze(1)
            try:
                infer_device = next(model.parameters()).device
            except StopIteration:
                infer_device = torch.device("cpu")
            with torch.no_grad():
                preds = []
                for i in range(0, len(X_seq), args.batch_size):
                    batch = X_seq[i : i + args.batch_size].to(infer_device)
                    out = model(batch)
                    if isinstance(out, tuple):
                        out = out[0]
                    preds.append(out.cpu().numpy())
            preds = np.concatenate(preds, axis=0)
            targets = np.asarray(X_test)
            errors = ((preds - targets) ** 2).mean(axis=1)
            threshold = float(np.median(errors))
            y_pred_bin = (errors > threshold).astype(int)
            # Binarize ground truth for anomaly framing.
            y_true_raw = np.asarray(y_test_enc)
            if len(np.unique(y_true_raw)) > 2:
                y_true_bin = (y_true_raw != 0).astype(int)
            else:
                y_true_bin = y_true_raw.astype(int)
            metrics = compute_metrics(y_true_bin, y_pred_bin, y_score=errors)
            metrics["mse_mean"] = float(errors.mean())
            metrics["threshold"] = threshold
            metrics["model_type"] = model_type

    metrics["model_path"] = args.model_path
    metrics["data_dir"] = args.data_dir
    if label_map is not None:
        metrics["label_map"] = label_map

    print_metrics(metrics)
    print(json.dumps(metrics, indent=2))
    if args.output_json:
        out_path = Path(args.output_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(metrics, indent=2))
        logger.info("Wrote metrics to %s.", out_path)
    return metrics


if __name__ == "__main__":
    sys.exit(main() or 0)
