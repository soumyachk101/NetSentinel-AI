"""Sklearn baseline for FR-6 comparison against world models.

Trains a LogisticRegression classifier on the same preprocessed split
used by the deep models and reports accuracy / F1 / precision / recall /
FPR / ROC-AUC to JSON.
"""

import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent.parent))

from training.data_prep import preprocess_dataset

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def _unpack_split(split):
    if isinstance(split, tuple):
        parts = list(split)
        return parts[0], parts[2], parts[3], parts[5]
    return split.X_train, split.X_test, split.y_train, split.y_test


def _compute_metrics(y_true, y_pred, y_score=None):
    """Local metrics (mirrors training.evaluate.compute_metrics, no torch)."""
    from sklearn.metrics import (
        accuracy_score,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
        roc_auc_score,
    )

    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    cm = confusion_matrix(y_true, y_pred)
    try:
        if cm.shape == (2, 2):
            tn, fp, _fn, _tp = cm.ravel()
            fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        elif cm.size > 0:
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

    roc_auc = None
    try:
        scores = y_score if y_score is not None else y_pred
        scores = np.asarray(scores)
        n_classes = len(np.unique(y_true))
        if scores.ndim == 2 and scores.shape[1] == 2:
            roc_auc = float(roc_auc_score(y_true, scores[:, 1]))
        elif scores.ndim == 2 and n_classes > 2:
            roc_auc = float(
                roc_auc_score(y_true, scores, multi_class="ovr", average="weighted")
            )
        elif n_classes > 2:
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


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Train sklearn LogisticRegression baseline (FR-6)."
    )
    parser.add_argument("--data-dir", default="data/processed")
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--max-iter", type=int, default=1000)
    args = parser.parse_args(argv)

    from sklearn.linear_model import LogisticRegression

    split = preprocess_dataset(args.data_dir)
    X_train, X_test, y_train, y_test = _unpack_split(split)

    clf = LogisticRegression(max_iter=args.max_iter)
    clf.fit(np.asarray(X_train), np.asarray(y_train))
    y_pred = clf.predict(np.asarray(X_test))
    try:
        y_score = clf.predict_proba(np.asarray(X_test))
        if y_score.shape[1] == 2:
            y_score_arg: object = y_score
        else:
            y_score_arg = y_score
    except Exception:
        y_score_arg = None

    metrics = _compute_metrics(np.asarray(y_test), y_pred, y_score=y_score_arg)
    metrics["model"] = "logistic_regression"
    metrics["data_dir"] = args.data_dir
    metrics["n_train"] = int(len(X_train))
    metrics["n_test"] = int(len(X_test))

    logger.info("Baseline Performance:")
    for key, value in metrics.items():
        if key == "confusion_matrix":
            continue
        if value is None:
            logger.info(f" {key}: n/a")
        elif isinstance(value, float):
            logger.info(f" {key}: {value:.4f}")
        else:
            logger.info(f" {key}: {value}")
    print(json.dumps(metrics, indent=2))
    if args.output_json:
        out_path = Path(args.output_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(metrics, indent=2))
        logger.info("Wrote baseline metrics to %s.", out_path)
    return metrics


if __name__ == "__main__":
    main()
